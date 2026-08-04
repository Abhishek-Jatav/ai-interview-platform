"""
The single background job that takes a meeting from UPLOADED all the way to
COMPLETED (or FAILED with a reason), per PRD.md -> Meeting Processing flow:

    Upload -> Store file -> Create Meeting -> Queue background job
        -> Extract audio -> Transcription -> AI analysis
        -> Generate embeddings -> Store vector data -> Mark complete

Phase 6 wires this orchestration end-to-end with real status transitions
and error handling. The individual AI steps (app/ai/*) are implemented
progressively in Phases 7-9; until then they raise NotImplementedError,
which this task converts into a FAILED status + failure_reason instead of
crashing the worker (Rules.md -> AI Failure Handling / Reliability).
"""

from __future__ import annotations

import uuid

from app.ai.audio_extraction_service import extract_audio
from app.ai.embedding_service import embed_transcript
from app.ai.action_item_service import extract_action_items
from app.ai.decision_service import extract_decisions
from app.ai.summary_service import generate_summary
from app.ai.transcription_service import transcribe_meeting
from app.core.logging import get_logger
from app.database.session import SessionLocal
from app.models.action_item import ActionItem
from app.models.decision import Decision
from app.models.embedding import Embedding
from app.models.meeting import Meeting, MeetingStatus
from app.models.transcript import Transcript
from app.workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(bind=True, name="process_meeting", max_retries=0)
def process_meeting_task(self, meeting_id: str) -> None:
    db = SessionLocal()
    try:
        meeting_uuid = uuid.UUID(meeting_id)
        meeting = db.get(Meeting, meeting_uuid)
        if meeting is None:
            logger.error("process_meeting_task: meeting %s not found, skipping", meeting_id)
            return

        meeting.status = MeetingStatus.PROCESSING
        meeting.failure_reason = None
        db.commit()

        try:
            local_audio_path = extract_audio(file_key=meeting.file_key, file_type=meeting.file_type.value)
            transcript_result = transcribe_meeting(local_audio_path=local_audio_path)

            transcript = Transcript(
                meeting_id=meeting.id,
                full_text=transcript_result.full_text,
                language=transcript_result.language,
                segments=transcript_result.segments,
            )
            db.add(transcript)

            if transcript_result.duration_seconds is not None:
                meeting.duration_seconds = transcript_result.duration_seconds

            summary = generate_summary(transcript_text=transcript_result.full_text)
            # `summary` is stored as part of the meeting/transcript payload
            # once Phase 8 defines its persistence shape; not wired yet.
            del summary

            for item in extract_action_items(transcript_text=transcript_result.full_text):
                db.add(
                    ActionItem(
                        meeting_id=meeting.id,
                        task=item.task,
                        assignee=item.assignee,
                        deadline=item.deadline,
                        context=item.context,
                        confidence=item.confidence,
                    )
                )

            for decision in extract_decisions(transcript_text=transcript_result.full_text):
                db.add(
                    Decision(
                        meeting_id=meeting.id,
                        decision=decision.decision,
                        context=decision.context,
                        supporting_discussion=decision.supporting_discussion,
                        timestamp_seconds=decision.timestamp_seconds,
                    )
                )

            for chunk in embed_transcript(meeting_id=str(meeting.id), transcript_text=transcript_result.full_text):
                db.add(
                    Embedding(
                        meeting_id=meeting.id,
                        faiss_id=chunk.faiss_id,
                        chunk_index=chunk.chunk_index,
                        chunk_text=chunk.chunk_text,
                        start_char=chunk.start_char,
                        end_char=chunk.end_char,
                        timestamp_seconds=chunk.timestamp_seconds,
                    )
                )

            meeting.status = MeetingStatus.COMPLETED
            db.commit()
            logger.info("Meeting %s processing completed", meeting.id)

        except NotImplementedError as exc:
            db.rollback()
            meeting = db.get(Meeting, meeting_uuid)
            meeting.status = MeetingStatus.FAILED
            meeting.failure_reason = str(exc)
            db.commit()
            logger.warning("Meeting %s processing incomplete: %s", meeting_id, exc)

        except Exception as exc:  # noqa: BLE001 - must never crash the worker
            db.rollback()
            meeting = db.get(Meeting, meeting_uuid)
            meeting.status = MeetingStatus.FAILED
            meeting.failure_reason = "Processing failed unexpectedly. Please try re-uploading."
            db.commit()
            logger.exception("Meeting %s processing failed: %s", meeting_id, exc)

    finally:
        db.close()
