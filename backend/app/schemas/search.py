from __future__ import annotations

import uuid

from pydantic import BaseModel


class SearchResultItem(BaseModel):
    meeting_id: uuid.UUID
    chunk_text: str
    similarity_score: float
    timestamp_seconds: float | None


class SearchResponse(BaseModel):
    query: str
    answer: str | None = None
    results: list[SearchResultItem]