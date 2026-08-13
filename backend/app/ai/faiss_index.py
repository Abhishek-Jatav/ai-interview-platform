"""
On-disk FAISS index manager.

Rules.md -> Vector Search Rules: embeddings must be generated consistently
with the same model, and a user must never receive results from another
user's meetings. This module stores everyone's vectors in one flat index
(simple, fine at MVP scale -- Rules.md -> Avoid premature complexity) but
supports *restricted* search via an explicit id allow-list, so cross-user
leakage isn't just "unlikely", it's structurally excluded from the search
itself rather than merely filtered afterward.

Optional S3 sync: when deployed as separate web + worker services (e.g.
Render, where each service has its own filesystem and there's no shared
disk between them), a local-only index would mean the worker's embeddings
are invisible to the web service's search endpoint. If `storage` and
`remote_prefix` are provided, writes are pushed to S3 after every
`add_vectors()` call, and `refresh_from_remote()` pulls the latest index
down before searching. Local dev / Docker Compose (single shared volume)
and tests don't need this and get it disabled by default.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from app.core.config import get_settings
from app.core.logging import get_logger

if TYPE_CHECKING:
    from app.storage.s3_storage import S3Storage

logger = get_logger(__name__)
settings = get_settings()

_lock = threading.Lock()


class FaissIndexManager:
    def __init__(
        self,
        index_path: str,
        dimension: int,
        storage: S3Storage | None = None,
        remote_prefix: str | None = None,
    ):
        self.index_path = Path(index_path)
        self.meta_path = self.index_path.with_suffix(self.index_path.suffix + ".meta.json")
        self.dimension = dimension
        self.storage = storage
        self.remote_prefix = remote_prefix
        self.index_path.parent.mkdir(parents=True, exist_ok=True)

        if self.storage and self.remote_prefix:
            self._download_from_remote_if_available()

        self._index = self._load_or_create_index()
        self._next_id = self._load_next_id()

    # --- Remote sync (only active when storage + remote_prefix are set) ---

    def _remote_index_key(self) -> str:
        return f"{self.remote_prefix}/index.faiss"

    def _remote_meta_key(self) -> str:
        return f"{self.remote_prefix}/index.faiss.meta.json"

    def _download_from_remote_if_available(self) -> None:
        assert self.storage is not None
        try:
            self.storage.download_to_path(self._remote_index_key(), str(self.index_path))
            self.storage.download_to_path(self._remote_meta_key(), str(self.meta_path))
            logger.info("Loaded FAISS index from remote storage (%s)", self.remote_prefix)
        except Exception:
            logger.info(
                "No remote FAISS index found yet at %s (expected on first run) or download failed; "
                "starting from local state.",
                self.remote_prefix,
            )

    def _upload_to_remote(self) -> None:
        if not (self.storage and self.remote_prefix):
            return
        try:
            with open(self.index_path, "rb") as f:
                self.storage.upload_fileobj(f, self._remote_index_key())
            with open(self.meta_path, "rb") as f:
                self.storage.upload_fileobj(f, self._remote_meta_key())
        except Exception:
            # Don't fail the embedding pipeline just because the sync
            # upload failed -- the local write already succeeded, and the
            # next successful sync will catch up. Log loudly so it's not
            # silently stale forever, though.
            logger.exception("Failed to sync FAISS index to remote storage at %s", self.remote_prefix)

    def refresh_from_remote(self) -> None:
        """
        Call before searching so this instance sees writes made by other
        instances/services (e.g. the worker, if this is the web service).
        No-op when remote sync isn't configured.
        """
        if not (self.storage and self.remote_prefix):
            return
        self._download_from_remote_if_available()
        self._index = self._load_or_create_index()
        self._next_id = self._load_next_id()

    # --- Local index ---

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
            self._upload_to_remote()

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
        storage = None
        remote_prefix = settings.faiss_s3_sync_prefix or None
        if remote_prefix:
            from app.storage.s3_storage import get_s3_storage

            storage = get_s3_storage()
        _manager_singleton = FaissIndexManager(
            settings.faiss_index_path,
            dimension,
            storage=storage,
            remote_prefix=remote_prefix,
        )
    return _manager_singleton
