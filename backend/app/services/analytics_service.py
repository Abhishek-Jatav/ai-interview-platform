from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.analytics_repository import AnalyticsRepository
from app.schemas.analytics import AnalyticsResponse


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
        self.analytics = AnalyticsRepository(db)

    def get_analytics_for_user(self, user: User) -> AnalyticsResponse:
        meeting_stats = self.analytics.get_meeting_stats(user.id)
        search_count = self.analytics.get_search_count(user.id)

        return AnalyticsResponse(
            total_meetings=meeting_stats.total,
            uploaded_meetings=meeting_stats.uploaded,
            processing_meetings=meeting_stats.processing,
            completed_meetings=meeting_stats.completed,
            failed_meetings=meeting_stats.failed,
            total_duration_seconds=meeting_stats.total_duration_seconds,
            search_count=search_count,
            member_since=user.created_at,
            most_recent_meeting_at=meeting_stats.most_recent_meeting_at,
        )
