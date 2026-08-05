"""
On-disk FAISS index manager.

Rules.md -> Vector Search Rules: embeddings must be generated consistently
with the same model, and a user must never receive results from another
user's meetings. This module stores everyone's vectors in one flat index
(simple, fine at MVP scale -- Rules.md -> Avoid premature complexity) but
supports *restricted* search via an explicit id allow-list, so cross-user
leakage isn't just "unlikely", it's structurally excluded from the search
itself rather than merely filtered afterward.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path

import numpy as np

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

_lock = threading.Lock()


class FaissIndexManager:
    def __init__(self, index_path: str, dimension: int):
        self.index_path = Path(index_path)
        self.meta_path = self.index_path.with_suffix(self.index_path.suffix + ".meta.json")
        self.dimension = dimension
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self._index = self._load_or_create_index()
        self._next_id = self._load_next_id()

    def _load_or_create_index(self):
        import faiss

        if self.index_path.exists():
            logger.info("Loading existing FAISS index from %s", self.index_path)
            return faiss.read_index(str(self.index_path))

        logger.info("Creating new FAISS index at %s (dim=%s)", self.index_path, self.dimension)
        base_index = faiss.IndexFlatIP(self.dimension)  # cosine similarity via normalized vectors
        return faiss.IndexIDMap2(base_index)

    def _load_next_id(self) -> int:
        if self.meta_path.exists():
            try:
                return json.loads(self.meta_path.read_text()).get("next_id", 1)
            except (json.JSONDecodeError, OSError):
                logger.warning("Could not read FAISS meta file %s, resetting counter", self.meta_path)
        return 1

    def _save_next_id(self) -> None:
        self.meta_path.write_text(json.dumps({"next_id": self._next_id}))

    def allocate_ids(self, count: int) -> list[int]:
        with _lock:
            ids = list(range(self._next_id, self._next_id + count))
            self._next_id += count
            self._save_next_id()
            return ids

    def add_vectors(self, ids: list[int], vectors: np.ndarray) -> None:
        import faiss

        with _lock:
            faiss.normalize_L2(vectors)
            self._index.add_with_ids(vectors, np.array(ids, dtype="int64"))
            faiss.write_index(self._index, str(self.index_path))

    def search_within_ids(self, query_vector: np.ndarray, allowed_ids: list[int], top_k: int) -> list[tuple[int, float]]:
        """
        Searches only among `allowed_ids` (e.g. embeddings belonging to one
        user's meetings), returning (faiss_id, similarity_score) pairs.
        """
        import faiss

        if not allowed_ids:
            return []

        with _lock:
            faiss.normalize_L2(query_vector)
            selector = faiss.IDSelectorBatch(np.array(allowed_ids, dtype="int64"))
            params = faiss.SearchParameters(sel=selector)
            k = min(top_k, len(allowed_ids))
            scores, ids = self._index.search(query_vector, k, params=params)

        results = [(int(i), float(s)) for i, s in zip(ids[0], scores[0], strict=True) if i != -1]
        return results


_manager_singleton: FaissIndexManager | None = None


def get_faiss_manager(dimension: int) -> FaissIndexManager:
    global _manager_singleton
    if _manager_singleton is None:
        _manager_singleton = FaissIndexManager(settings.faiss_index_path, dimension)
    return _manager_singleton
