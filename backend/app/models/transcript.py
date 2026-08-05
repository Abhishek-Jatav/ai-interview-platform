from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting

class Transcript(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "transcripts"

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # one transcript per meeting
        index=True,
    )

    full_text: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str | None] = mapped_column(String(16), nullable=True)

    # List of {start, end, speaker, text} segments from Faster-Whisper.
    # Kept as JSON rather than a separate table for MVP simplicity — can be
    # normalized later if segment-level querying becomes a real requirement.
    segments: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # AI-generated summary (Phase 8 -- Gemini). Stored alongside the
    # transcript since it's 1:1 with the meeting and always produced right
    # after transcription (PRD.md -> AI Meeting Summary).
    summary_overview: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_main_topics: Mapped[list | None] = mapped_column(JSON, nullable=True)
    summary_discussion_points: Mapped[list | None] = mapped_column(JSON, nullable=True)
    summary_conclusions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    summary_key_takeaways: Mapped[list | None] = mapped_column(JSON, nullable=True)

    meeting: Mapped[Meeting] = relationship(back_populates="transcript")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Transcript id={self.id} meeting_id={self.meeting_id}>"
