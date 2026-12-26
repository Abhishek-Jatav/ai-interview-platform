"""
Thin seam between the API layer and Celery so `meeting_service` doesn't
import Celery task internals directly, and so tests can monkeypatch
queuing without needing a real Redis broker running.
"""

from __future__ import annotations

import uuid

from app.core.logging import get_logger

logger = get_logger(__name__)


def enqueue_meeting_processing(meeting_id: uuid.UUID) -> None:
    from app.workers.tasks import process_meeting_task

    try:
        process_meeting_task.delay(str(meeting_id))
    except Exception:
        # Don't fail the upload request just because the broker is
        # temporarily unreachable. Mark the meeting as failed so the
        # user knows, and never leave this silent.
        logger.exception("Failed to queue processing for meeting %s", meeting_id)
        _mark_failed(meeting_id)


def _mark_failed(meeting_id: uuid.UUID) -> None:
    """Show the user a failure instead of leaving the meeting queued forever."""
    from app.database.session import SessionLocal
    from app.models.meeting import Meeting, MeetingStatus

    with SessionLocal() as db:
        meeting = db.get(Meeting, meeting_id)
        if meeting is not None:
            meeting.status = MeetingStatus.FAILED
            meeting.failure_reason = "Could not start processing. Check that Redis is running, then upload again."
            db.commit()