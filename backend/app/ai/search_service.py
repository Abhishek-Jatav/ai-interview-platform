"""
Semantic search over a user's meetings via FAISS (Phase 9).

Rules.md -> Vector Search Rules: a user must never receive semantic-search
results from another user's meetings. `search_meetings` takes a SQLAlchemy
session so it can compute the caller's own embedding ids up front and pass
them to FaissIndexManager.search_within_ids -- restricting the search
itself, not just filtering its output.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai import embedding_service
from app.ai.faiss_index import get_faiss_manager
from app.core.logging import get_logger
from app.models.embedding import Embedding
from app.models.meeting import Meeting

logger = get_logger(__name__)


@dataclass
class SearchHit:
    meeting_id: uuid.UUID
    chunk_text: str
    similarity_score: float
    timestamp_seconds: float | None


def _get_user_embedding_ids(db: Session, user_id: uuid.UUID) -> dict[int, Embedding]:
    stmt = (
        select(Embedding)
        .join(Meeting, Embedding.meeting_id == Meeting.id)
        .where(Meeting.user_id == user_id)
    )
    rows = db.execute(stmt).scalars().all()
    return {row.faiss_id: row for row in rows}


def search_meetings(*, db: Session, user_id: uuid.UUID, query_text: str, top_k: int = 10) -> list[SearchHit]:
    embeddings_by_faiss_id = _get_user_embedding_ids(db, user_id)
    if not embeddings_by_faiss_id:
        return []

    model = embedding_service._get_embedding_model()
    query_vector = model.encode([query_text], convert_to_numpy=True, normalize_embeddings=False).astype("float32")

    manager = get_faiss_manager(dimension=query_vector.shape[1])
    manager.refresh_from_remote()  # no-op unless FAISS_S3_SYNC_PREFIX is configured
    hits = manager.search_within_ids(
        query_vector,
        allowed_ids=list(embeddings_by_faiss_id.keys()),
        top_k=top_k,
    )

    results: list[SearchHit] = []
    for faiss_id, score in hits:
        embedding_row = embeddings_by_faiss_id.get(faiss_id)
        if embedding_row is None:
            continue  # shouldn't happen, but never trust an index we don't own
        results.append(
            SearchHit(
                meeting_id=embedding_row.meeting_id,
                chunk_text=embedding_row.chunk_text,
                similarity_score=score,
                timestamp_seconds=embedding_row.timestamp_seconds,
            )
        )

    return results
