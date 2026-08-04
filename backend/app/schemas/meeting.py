from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.meeting import MeetingFileType, MeetingStatus


class MeetingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    file_type: MeetingFileType
    original_filename: str
    duration_seconds: int | None
    status: MeetingStatus
    failure_reason: str | None
    created_at: datetime
    updated_at: datetime


class MeetingListResponse(BaseModel):
    meetings: list[MeetingOut]
    total: int


class MeetingDownloadUrlResponse(BaseModel):
    url: str
    expires_in_seconds: int
