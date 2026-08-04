"""
Tests for the Phase 6 background processing pipeline
(app.workers.tasks.process_meeting_task), run synchronously (no real Redis
broker / worker, and no real ffmpeg/S3/Whisper/Gemini calls -- each AI step
is monkeypatched with a fake so this test exercises *orchestration*, not
the AI services themselves (those have their own tests).
"""

import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.action_item_service import ExtractedActionItem
from app.ai.decision_service import ExtractedDecision
from app.ai.embedding_service import EmbeddedChunk
from app.ai.gemini_client import AIGenerationError
from app.ai.summary_service import MeetingSummary
from app.ai.transcription_service import TranscriptResult
from app.database.base import Base
from app.models.action_item import ActionItem
from app.models.decision import Decision
from app.models.embedding import Embedding
from app.models.meeting import Meeting, MeetingFileType, MeetingStatus
from app.models.transcript import Transcript
from app.models.user import User


@pytest.fixture()
def task_db(monkeypatch):
    """
    process_meeting_task opens its own session via app.database.session's
    SessionLocal (it isn't a FastAPI dependency), so we point that at an
    isolated in-memory SQLite engine for the duration of the test.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    import app.models  # noqa: F401

    Base.metadata.create_all(engine)

    monkeypatch.setattr("app.database.session.SessionLocal", TestSessionLocal)
    monkeypatch.setattr("app.workers.tasks.SessionLocal", TestSessionLocal)

    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


def _make_meeting(db) -> Meeting:
    user = User(name="Test User", email=f"task-test-{uuid.uuid4()}@example.com", password_hash="hashed")
    db.add(user)
    db.commit()
    db.refresh(user)

    meeting = Meeting(
        user_id=user.id,
        title="Test meeting",
        file_type=MeetingFileType.AUDIO,
        file_key="users/x/meetings/y/audio.mp3",
        original_filename="audio.mp3",
        status=MeetingStatus.UPLOADED,
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting


def _patch_happy_path_ai_steps(monkeypatch):
    monkeypatch.setattr("app.workers.tasks.extract_audio", lambda **kwargs: "/tmp/fake.wav")
    monkeypatch.setattr(
        "app.workers.tasks.transcribe_meeting",
        lambda **kwargs: TranscriptResult(
            full_text="We decided to launch on Friday. Sarah will send pricing.",
            language="en",
            segments=[{"start": 0.0, "end": 3.2, "speaker": None, "text": "We decided to launch on Friday."}],
            duration_seconds=180,
        ),
    )
    monkeypatch.setattr(
        "app.workers.tasks.generate_summary",
        lambda **kwargs: MeetingSummary(
            overview="Team decided on a launch date and pricing follow-up.",
            main_topics=["Launch date", "Pricing"],
            discussion_points=["Launch timing", "Customer pricing feedback"],
            conclusions=["Launching Friday"],
            key_takeaways=["Ship Friday", "Sarah owns pricing doc"],
        ),
    )
    monkeypatch.setattr(
        "app.workers.tasks.extract_action_items",
        lambda **kwargs: [
            ExtractedActionItem(
                task="Send updated pricing document",
                assignee="Sarah",
                deadline="Friday",
                context="Customer requested revised pricing.",
                confidence=0.9,
            )
        ],
    )
    monkeypatch.setattr(
        "app.workers.tasks.extract_decisions",
        lambda **kwargs: [
            ExtractedDecision(
                decision="Launch the product on Friday.",
                context="Team aligned on timing.",
                supporting_discussion="Discussed readiness and blockers.",
                timestamp_seconds=42.0,
            )
        ],
    )
    monkeypatch.setattr(
        "app.workers.tasks.embed_transcript",
        lambda **kwargs: [
            EmbeddedChunk(
                chunk_index=0,
                chunk_text="We decided to launch on Friday.",
                faiss_id=1,
                start_char=0,
                end_char=32,
                timestamp_seconds=0.0,
            )
        ],
    )


def test_process_meeting_completes_successfully_when_all_ai_steps_succeed(task_db, monkeypatch):
    from app.workers.tasks import process_meeting_task

    meeting = _make_meeting(task_db)
    _patch_happy_path_ai_steps(monkeypatch)

    process_meeting_task.run(str(meeting.id))

    task_db.expire_all()
    refreshed = task_db.get(Meeting, meeting.id)
    assert refreshed.status == MeetingStatus.COMPLETED
    assert refreshed.failure_reason is None
    assert refreshed.duration_seconds == 180

    transcript = task_db.query(Transcript).filter_by(meeting_id=meeting.id).one()
    assert "launch on Friday" in transcript.full_text
    assert transcript.summary_overview.startswith("Team decided")
    assert transcript.summary_main_topics == ["Launch date", "Pricing"]

    action_items = task_db.query(ActionItem).filter_by(meeting_id=meeting.id).all()
    assert len(action_items) == 1
    assert action_items[0].assignee == "Sarah"
    assert action_items[0].deadline == "Friday"

    decisions = task_db.query(Decision).filter_by(meeting_id=meeting.id).all()
    assert len(decisions) == 1
    assert decisions[0].decision == "Launch the product on Friday."

    embeddings = task_db.query(Embedding).filter_by(meeting_id=meeting.id).all()
    assert len(embeddings) == 1
    assert embeddings[0].faiss_id == 1


def test_process_meeting_marks_failed_on_known_pipeline_error(task_db, monkeypatch):
    """
    A known, categorized failure (e.g. Gemini rate-limited or model still
    a stub) must resolve the meeting to FAILED with a clear reason --
    never leave it stuck in PROCESSING and never crash the worker
    (Rules.md -> AI Failure Handling / Reliability).
    """
    from app.workers.tasks import process_meeting_task

    meeting = _make_meeting(task_db)
    monkeypatch.setattr(
        "app.workers.tasks.extract_audio",
        lambda **kwargs: (_ for _ in ()).throw(AIGenerationError("Gemini rate limit exceeded.")),
    )

    process_meeting_task.run(str(meeting.id))

    task_db.expire_all()
    refreshed = task_db.get(Meeting, meeting.id)
    assert refreshed.status == MeetingStatus.FAILED
    assert refreshed.failure_reason == "Gemini rate limit exceeded."


def test_process_meeting_marks_failed_when_embedding_step_not_yet_implemented(task_db, monkeypatch):
    """Phase 9 (embeddings) is still a real stub -- confirm it fails cleanly too."""
    from app.workers.tasks import process_meeting_task

    meeting = _make_meeting(task_db)
    _patch_happy_path_ai_steps(monkeypatch)
    # Override just the embedding step to simulate it still being a stub.
    monkeypatch.setattr(
        "app.workers.tasks.embed_transcript",
        lambda **kwargs: (_ for _ in ()).throw(
            NotImplementedError("Embedding generation (Sentence Transformers + FAISS) is implemented in Phase 9.")
        ),
    )

    process_meeting_task.run(str(meeting.id))

    task_db.expire_all()
    refreshed = task_db.get(Meeting, meeting.id)
    assert refreshed.status == MeetingStatus.FAILED
    assert "Phase 9" in refreshed.failure_reason


def test_process_meeting_handles_missing_meeting_gracefully(task_db):
    from app.workers.tasks import process_meeting_task

    # Should not raise, even though this id doesn't exist.
    process_meeting_task.run(str(uuid.uuid4()))


def test_process_meeting_sets_processing_status_before_running_pipeline(task_db, monkeypatch):
    """
    Verifies the UPLOADED -> PROCESSING transition happens (and is
    committed) before the AI pipeline runs.
    """
    from app.workers.tasks import process_meeting_task

    meeting = _make_meeting(task_db)
    seen_status_at_pipeline_start = {}

    def _fake_extract_audio(*, file_key, file_type):
        row = task_db.get(Meeting, meeting.id)
        task_db.refresh(row)
        seen_status_at_pipeline_start["status"] = row.status
        raise NotImplementedError("stubbed for this test")

    monkeypatch.setattr("app.workers.tasks.extract_audio", _fake_extract_audio)

    process_meeting_task.run(str(meeting.id))

    assert seen_status_at_pipeline_start["status"] == MeetingStatus.PROCESSING
