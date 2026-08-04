"""
Semantic search over a user's meetings via FAISS.

Rules.md -> Vector Search Rules: a user must never receive semantic-search
results from another user's meetings. Implemented in Phase 9.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass


@dataclass
class SearchHit:
    meeting_id: uuid.UUID
    chunk_text: str
    similarity_score: float
    timestamp_seconds: float | None


def search_meetings(*, user_id: uuid.UUID, query_text: str, top_k: int = 10) -> list[SearchHit]:
    raise NotImplementedError("Semantic search (FAISS) is implemented in Phase 9.")
