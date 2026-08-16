from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class AnalyticsResponse(BaseModel):
    total_meetings: int
    uploaded_meetings: int
    processing_meetings: int
    completed_meetings: int
    failed_meetings: int
    total_duration_seconds: int
    search_count: int
    member_since: datetime
    most_recent_meeting_at: datetime | None
