"""
Transcript chunking + embedding via Sentence Transformers, indexed in
FAISS (Phase 9 -- Embeddings & Search).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

from app.ai.faiss_index import get_faiss_manager
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Chunk size in characters -- small enough for good retrieval granularity,
# large enough that a chunk usually captures a coherent thought.
_CHUNK_SIZE = 800
_CHUNK_OVERLAP = 150


@dataclass
class EmbeddedChunk:
    chunk_index: int
    chunk_text: str
    faiss_id: int
    start_char: int | None
    end_char: int | None
    timestamp_seconds: float | None


@lru_cache
def _get_embedding_model():
    # Imported lazily -- sentence-transformers pulls in torch, which is
    # heavy and unnecessary for requests that never touch embeddings.
    from sentence_transformers import SentenceTransformer

    logger.info("Loading embedding model %s", settings.embedding_model_name)
    return SentenceTransformer(settings.embedding_model_name)


def _chunk_text(text: str) -> list[tuple[str, int, int]]:
    """
    Splits `text` into overlapping character-window chunks, breaking on
    sentence boundaries where possible so chunks read naturally.
    Returns (chunk_text, start_char, end_char) tuples.
    """
    text = text.strip()
    if not text:
        return []

    sentence_ends = [m.end() for m in re.finditer(r"[.!?]\s+", text)]
    boundaries = sorted(set([0, *sentence_ends, len(text)]))

    chunks: list[tuple[str, int, int]] = []
    start = 0
    while start < len(text):
        candidate_end = min(start + _CHUNK_SIZE, len(text))
        best_boundary = candidate_end
        for boundary in boundaries:
            if start < boundary <= candidate_end:
                best_boundary = boundary
        end = best_boundary if best_boundary > start else candidate_end

        chunk_text = text[start:end].strip()
        if chunk_text:
            chunks.append((chunk_text, start, end))

        if end >= len(text):
            break
        start = max(end - _CHUNK_OVERLAP, start + 1)

    return chunks


def embed_transcript(*, meeting_id: str, transcript_text: str) -> list[EmbeddedChunk]:
    """
    Chunks the transcript, embeds each chunk with Sentence Transformers,
    and stores the vectors in the shared FAISS index. Returns the metadata
    rows the caller should persist to Postgres (app/models/embedding.py).
    """
    chunks = _chunk_text(transcript_text)
    if not chunks:
        return []

    model = _get_embedding_model()
    chunk_texts = [c[0] for c in chunks]
    vectors = model.encode(chunk_texts, convert_to_numpy=True, normalize_embeddings=False).astype("float32")

    manager = get_faiss_manager(dimension=vectors.shape[1])
    faiss_ids = manager.allocate_ids(len(chunks))
    manager.add_vectors(faiss_ids, vectors.copy())

    results: list[EmbeddedChunk] = []
    for index, ((chunk_text, start_char, end_char), faiss_id) in enumerate(zip(chunks, faiss_ids, strict=True)):
        results.append(
            EmbeddedChunk(
                chunk_index=index,
                chunk_text=chunk_text,
                faiss_id=faiss_id,
                start_char=start_char,
                end_char=end_char,
                # Character-offset -> timestamp mapping needs the Whisper
                # segments, which is a nice-to-have refinement, not part of
                # the Phase 9 MVP contract.
                timestamp_seconds=None,
            )
        )

    logger.info("Embedded %d chunks for meeting %s", len(results), meeting_id)
    return results
