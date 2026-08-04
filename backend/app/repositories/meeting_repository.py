from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.meeting import Meeting, MeetingFileType, MeetingStatus


class MeetingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        *,
        user_id: uuid.UUID,
        title: str,
        file_type: MeetingFileType,
        file_key: str,
        original_filename: str,
    ) -> Meeting:
        meeting = Meeting(
            user_id=user_id,
            title=title,
            file_type=file_type,
            file_key=file_key,
            original_filename=original_filename,
            status=MeetingStatus.UPLOADED,
        )
        self.db.add(meeting)
        self.db.commit()
        self.db.refresh(meeting)
        return meeting

    def get_by_id(self, meeting_id: uuid.UUID) -> Meeting | None:
        return self.db.get(Meeting, meeting_id)

    def list_for_user(self, user_id: uuid.UUID, *, limit: int = 50, offset: int = 0) -> tuple[list[Meeting], int]:
        base_stmt = select(Meeting).where(Meeting.user_id == user_id)

        total = self.db.execute(
            select(func.count()).select_from(base_stmt.subquery())
        ).scalar_one()

        stmt = base_stmt.order_by(Meeting.created_at.desc()).limit(limit).offset(offset)
        meetings = list(self.db.execute(stmt).scalars().all())
        return meetings, total

    def delete(self, meeting: Meeting) -> None:
        self.db.delete(meeting)
        self.db.commit()

    def update_status(self, meeting: Meeting, status: MeetingStatus, failure_reason: str | None = None) -> Meeting:
        meeting.status = status
        meeting.failure_reason = failure_reason
        self.db.commit()
        self.db.refresh(meeting)
        return meeting
