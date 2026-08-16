from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.meeting import Meeting, MeetingStatus
from app.models.search_history import SearchHistory


@dataclass
class MeetingStats:
    total: int
    uploaded: int
    processing: int
    completed: int
    failed: int
    total_duration_seconds: int
    most_recent_meeting_at: datetime | None


class AnalyticsRepository:
    """
    PRD.md -> Analytics Dashboard: "Analytics should initially use
    PostgreSQL/SQL queries" -- these are single aggregate queries (COUNT/
    SUM/CASE), not "load every row and count in Python" (Rules.md ->
    Database Rules: no raw queries scattered in route files, and this
    stays efficient regardless of how many meetings a user accumulates).
    """

    def __init__(self, db: Session):
        self.db = db

    def get_meeting_stats(self, user_id: uuid.UUID) -> MeetingStats:
        def count_where(status: MeetingStatus):
            return func.coalesce(func.sum(case((Meeting.status == status, 1), else_=0)), 0)

        stmt = select(
            func.count(Meeting.id),
            count_where(MeetingStatus.UPLOADED),
            count_where(MeetingStatus.PROCESSING),
            count_where(MeetingStatus.COMPLETED),
            count_where(MeetingStatus.FAILED),
            func.coalesce(func.sum(Meeting.duration_seconds), 0),
            func.max(Meeting.created_at),
        ).where(Meeting.user_id == user_id)

        row = self.db.execute(stmt).one()
        return MeetingStats(
            total=row[0],
            uploaded=row[1],
            processing=row[2],
            completed=row[3],
            failed=row[4],
            total_duration_seconds=row[5],
            most_recent_meeting_at=row[6],
        )

    def get_search_count(self, user_id: uuid.UUID) -> int:
        stmt = select(func.count(SearchHistory.id)).where(SearchHistory.user_id == user_id)
        return self.db.execute(stmt).scalar_one()
