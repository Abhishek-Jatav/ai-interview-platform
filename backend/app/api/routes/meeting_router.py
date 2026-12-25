from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.meeting import (
    MeetingDetailOut,
    MeetingDownloadUrlResponse,
    MeetingListResponse,
    MeetingOut,
)
from app.services.meeting_service import MeetingService

router = APIRouter(prefix="/meetings", tags=["meetings"])


@router.post("", response_model=MeetingOut, status_code=status.HTTP_201_CREATED)
def upload_meeting(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingOut:
    meeting = MeetingService(db).upload_meeting(
        user_id=current_user.id,
        title=title,
        file=file,
    )
    return meeting


@router.get("", response_model=MeetingListResponse)
def list_meetings(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingListResponse:
    meetings, total = MeetingService(db).list_meetings(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )
    return MeetingListResponse(meetings=meetings, total=total)


@router.get("/{meeting_id}", response_model=MeetingOut)
def get_meeting(
    meeting_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingOut:
    return MeetingService(db).get_owned_meeting(
        user_id=current_user.id,
        meeting_id=meeting_id,
    )


@router.get("/{meeting_id}/detail", response_model=MeetingDetailOut)
def get_meeting_detail(
    meeting_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingDetailOut:
    """
    Full meeting detail per PRD.md -> Meeting Details:
    transcript, summary, action items, and decisions
    alongside the meeting metadata.
    """
    meeting = MeetingService(db).get_owned_meeting(
        user_id=current_user.id,
        meeting_id=meeting_id,
    )
    return meeting


@router.get(
    "/{meeting_id}/download-url",
    response_model=MeetingDownloadUrlResponse,
)
def get_meeting_download_url(
    meeting_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingDownloadUrlResponse:
    url = MeetingService(db).get_download_url(
        user_id=current_user.id,
        meeting_id=meeting_id,
    )
    return MeetingDownloadUrlResponse(
        url=url,
        expires_in_seconds=3600,
    )


@router.delete(
    "/{meeting_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    response_model=None,
)
def delete_meeting(
    meeting_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    MeetingService(db).delete_meeting(
        user_id=current_user.id,
        meeting_id=meeting_id,
    )
    return None