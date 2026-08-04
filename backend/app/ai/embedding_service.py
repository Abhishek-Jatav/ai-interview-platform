"""
Transcript chunking + embedding via Sentence Transformers, indexed in FAISS.

Rules.md -> Vector Search Rules: embeddings must be generated consistently
with the same model; search results must respect user ownership.
Implemented in Phase 9 (Embeddings & Search).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EmbeddedChunk:
    chunk_index: int
    chunk_text: str
    faiss_id: int
    start_char: int | None
    end_char: int | None
    timestamp_seconds: float | None


def embed_transcript(*, meeting_id: str, transcript_text: str) -> list[EmbeddedChunk]:
    raise NotImplementedError("Embedding generation (Sentence Transformers + FAISS) is implemented in Phase 9.")
