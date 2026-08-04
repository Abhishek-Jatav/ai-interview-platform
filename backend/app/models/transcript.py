from __future__ import annotations

import uuid

from sqlalchemy import JSON, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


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
    # Kept as JSONB rather than a separate table for MVP simplicity — can be
    # normalized later if segment-level querying becomes a real requirement.
    segments: Mapped[list | None] = mapped_column(JSON, nullable=True)

    meeting: Mapped["Meeting"] = relationship(back_populates="transcript")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Transcript id={self.id} meeting_id={self.meeting_id}>"
