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
        # temporarily unreachable -- the meeting stays UPLOADED and can be
        # retried/re-queued by an operator. Never leave this silent though.
        logger.exception("Failed to queue processing for meeting %s", meeting_id)
