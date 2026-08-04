from __future__ import annotations

import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.file_validation import validate_and_classify_upload
from app.core.logging import get_logger
from app.models.meeting import Meeting
from app.repositories.meeting_repository import MeetingRepository
from app.storage.s3_storage import S3Storage, get_s3_storage
from app.workers.queue import enqueue_meeting_processing

logger = get_logger(__name__)


class MeetingService:
    def __init__(self, db: Session, storage: S3Storage | None = None):
        self.db = db
        self.meetings = MeetingRepository(db)
        self.storage = storage or get_s3_storage()

    def upload_meeting(self, *, user_id: uuid.UUID, title: str | None, file: UploadFile) -> Meeting:
        file_type = validate_and_classify_upload(file)

        # A stable id we control up front, so the S3 key doesn't depend on
        # a DB-generated id we don't have yet.
        provisional_id = uuid.uuid4()
        object_key = self.storage.build_object_key(user_id, provisional_id, file.filename or "upload")

        self.storage.upload_fileobj(file.file, object_key, content_type=file.content_type)

        meeting = self.meetings.create(
            user_id=user_id,
            title=title or file.filename or "Untitled meeting",
            file_type=file_type,
            file_key=object_key,
            original_filename=file.filename or "upload",
        )

        # Phase 6 (Background Processing): queue the async pipeline that
        # extracts audio, transcribes, runs AI analysis, and embeds. The
        # individual AI steps are still stubs until Phases 7-9 land, but
        # the queue -> worker -> status-transition plumbing is real.
        enqueue_meeting_processing(meeting.id)
        logger.info("Meeting %s uploaded for user %s and queued for processing", meeting.id, user_id)

        return meeting

    def list_meetings(self, *, user_id: uuid.UUID, limit: int = 50, offset: int = 0) -> tuple[list[Meeting], int]:
        return self.meetings.list_for_user(user_id, limit=limit, offset=offset)

    def get_owned_meeting(self, *, user_id: uuid.UUID, meeting_id: uuid.UUID) -> Meeting:
        """
        Fetch a meeting and enforce ownership in one place, so no route can
        forget the check (Rules.md -> Backend Security: a user must never
        access another user's meeting by changing the id in the URL).
        """
        meeting = self.meetings.get_by_id(meeting_id)
        if meeting is None:
            raise NotFoundError("Meeting not found.", code="MEETING_NOT_FOUND")
        if meeting.user_id != user_id:
            raise ForbiddenError("You do not have access to this meeting.", code="MEETING_FORBIDDEN")
        return meeting

    def get_download_url(self, *, user_id: uuid.UUID, meeting_id: uuid.UUID) -> str:
        meeting = self.get_owned_meeting(user_id=user_id, meeting_id=meeting_id)
        return self.storage.generate_presigned_download_url(meeting.file_key)

    def delete_meeting(self, *, user_id: uuid.UUID, meeting_id: uuid.UUID) -> None:
        meeting = self.get_owned_meeting(user_id=user_id, meeting_id=meeting_id)
        self.storage.delete_object(meeting.file_key)
        self.meetings.delete(meeting)
