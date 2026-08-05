from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Float, ForeignKey, Index, Integer, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.meeting import Meeting

class Embedding(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Metadata row for one embedded transcript chunk.

    The actual float vector lives in the FAISS index on disk (see
    app/ai/embedding_service.py / app/ai/search_service.py), not in
    Postgres. `faiss_id` is the integer id used in FAISS's IndexIDMap so a
    search hit can be joined back to this row (and from there, to the
    owning user/meeting for access control -- see Rules.md -> Vector
    Search Rules).
    """

    __tablename__ = "embeddings"
    __table_args__ = (
        Index("ix_embeddings_meeting_id_chunk_index", "meeting_id", "chunk_index"),
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    faiss_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)

    start_char: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_char: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timestamp_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)

    meeting: Mapped[Meeting] = relationship(back_populates="embeddings")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Embedding id={self.id} meeting_id={self.meeting_id} faiss_id={self.faiss_id}>"
