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


class TranscriptSegmentOut(BaseModel):
    start: float
    end: float
    speaker: str | None
    text: str


class TranscriptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    full_text: str
    language: str | None
    segments: list[TranscriptSegmentOut] | None
    summary_overview: str | None
    summary_main_topics: list[str] | None
    summary_discussion_points: list[str] | None
    summary_conclusions: list[str] | None
    summary_key_takeaways: list[str] | None


class ActionItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task: str
    assignee: str | None
    deadline: str | None
    context: str | None
    confidence: float | None


class DecisionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    decision: str
    context: str | None
    supporting_discussion: str | None
    timestamp_seconds: float | None


class MeetingDetailOut(MeetingOut):
    transcript: TranscriptOut | None
    action_items: list[ActionItemOut]
    decisions: list[DecisionOut]
