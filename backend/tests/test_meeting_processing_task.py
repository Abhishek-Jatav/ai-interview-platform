"""
Tests for the Phase 6 background processing pipeline
(app.workers.tasks.process_meeting_task), run synchronously (no real Redis
broker / worker needed -- we call the task function directly).
"""

import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models.meeting import Meeting, MeetingFileType, MeetingStatus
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
    user = User(name="Test User", email="task-test@example.com", password_hash="hashed")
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


def test_process_meeting_marks_failed_when_ai_steps_not_yet_implemented(task_db):
    """
    Phase 7-9 AI steps are still stubs (NotImplementedError). Phase 6's
    contract is that the task must still resolve the meeting to a terminal
    FAILED status with a clear reason -- never leave it stuck in
    PROCESSING and never crash the worker.
    """
    from app.workers.tasks import process_meeting_task

    meeting = _make_meeting(task_db)

    process_meeting_task.run(str(meeting.id))

    task_db.expire_all()
    refreshed = task_db.get(Meeting, meeting.id)
    assert refreshed.status == MeetingStatus.FAILED
    assert "Phase 7" in refreshed.failure_reason


def test_process_meeting_handles_missing_meeting_gracefully(task_db):
    from app.workers.tasks import process_meeting_task

    # Should not raise, even though this id doesn't exist.
    process_meeting_task.run(str(uuid.uuid4()))


def test_process_meeting_sets_processing_status_before_running_pipeline(task_db, monkeypatch):
    """
    Verifies the UPLOADED -> PROCESSING transition happens (and is
    committed) before the (currently-stubbed) AI pipeline runs.
    """
    from app.workers.tasks import process_meeting_task

    meeting = _make_meeting(task_db)
    seen_status_at_pipeline_start = {}

    def _fake_extract_audio(*, file_key, file_type):
        # Read status via a fresh query on the same test engine.
        row = task_db.get(Meeting, meeting.id)
        task_db.refresh(row)
        seen_status_at_pipeline_start["status"] = row.status
        raise NotImplementedError("stubbed for this test")

    monkeypatch.setattr("app.workers.tasks.extract_audio", _fake_extract_audio)

    process_meeting_task.run(str(meeting.id))

    assert seen_status_at_pipeline_start["status"] == MeetingStatus.PROCESSING
