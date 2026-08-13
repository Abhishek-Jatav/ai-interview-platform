"""
Tests for Phase 9 (Embeddings & Search).

`_chunk_text` and `FaissIndexManager` are tested for real (no network
needed). The Sentence Transformers model itself is mocked -- downloading
real weights needs network access this sandbox doesn't have, but the
surrounding chunking / FAISS / ownership-filtering logic is exactly what
Rules.md's Vector Search Rules are actually about, and that's fully
testable without the real model.
"""

from __future__ import annotations

import uuid

import numpy as np
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.embedding_service import _chunk_text, embed_transcript
from app.ai.faiss_index import FaissIndexManager
from app.ai.search_service import search_meetings
from app.database.base import Base
from app.models.embedding import Embedding
from app.models.meeting import Meeting, MeetingFileType, MeetingStatus
from app.models.user import User

# --- _chunk_text (pure logic, no mocking needed) ---


def test_chunk_text_handles_empty_string():
    assert _chunk_text("") == []
    assert _chunk_text("   ") == []


def test_chunk_text_returns_single_chunk_for_short_text():
    text = "This is a short transcript. It has two sentences."
    chunks = _chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0][0] == text


def test_chunk_text_splits_long_text_with_overlap():
    sentence = "This is one sentence in a long meeting transcript. "
    text = sentence * 60  # comfortably over the 800-char chunk size
    chunks = _chunk_text(text)

    assert len(chunks) > 1
    for chunk_text, start, end in chunks:
        assert text[start:end].strip() == chunk_text
    # Consecutive chunks should overlap, not skip content.
    for i in range(len(chunks) - 1):
        assert chunks[i + 1][1] < chunks[i][2]


# --- FaissIndexManager (real, on a temp path -- no network) ---


def test_faiss_manager_allocates_sequential_ids_and_persists(tmp_path):
    index_path = str(tmp_path / "index.faiss")
    mgr = FaissIndexManager(index_path, dimension=4)

    ids = mgr.allocate_ids(3)
    assert ids == [1, 2, 3]

    more_ids = mgr.allocate_ids(2)
    assert more_ids == [4, 5]

    vectors = np.random.rand(3, 4).astype("float32")
    mgr.add_vectors(ids, vectors.copy())

    # A fresh manager pointed at the same path should see the persisted counter.
    mgr2 = FaissIndexManager(index_path, dimension=4)
    next_ids = mgr2.allocate_ids(1)
    assert next_ids == [6]


def test_faiss_manager_search_within_ids_excludes_other_ids(tmp_path):
    index_path = str(tmp_path / "index.faiss")
    mgr = FaissIndexManager(index_path, dimension=4)

    ids = mgr.allocate_ids(3)
    vectors = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]], dtype="float32")
    mgr.add_vectors(ids, vectors.copy())

    query = np.array([[1, 0, 0, 0]], dtype="float32")

    # Unrestricted: id 1 (closest match) should come back.
    hits_all = mgr.search_within_ids(query.copy(), allowed_ids=ids, top_k=3)
    assert hits_all[0][0] == ids[0]

    # Restricted to exclude id 1: it must never appear, even though it's
    # the true nearest neighbor (Rules.md -> Vector Search Rules).
    hits_restricted = mgr.search_within_ids(query.copy(), allowed_ids=[ids[1], ids[2]], top_k=3)
    returned_ids = {hit[0] for hit in hits_restricted}
    assert ids[0] not in returned_ids
    assert returned_ids == {ids[1], ids[2]}


def test_faiss_manager_without_remote_sync_is_a_pure_noop_for_refresh(tmp_path):
    """Local-only usage (no storage configured) must behave exactly as before."""
    mgr = FaissIndexManager(str(tmp_path / "index.faiss"), dimension=4)
    ids = mgr.allocate_ids(1)
    mgr.add_vectors(ids, np.array([[1, 0, 0, 0]], dtype="float32"))

    mgr.refresh_from_remote()  # must not raise, must not touch anything

    hits = mgr.search_within_ids(np.array([[1, 0, 0, 0]], dtype="float32"), allowed_ids=ids, top_k=1)
    assert hits[0][0] == ids[0]


def test_faiss_manager_syncs_writes_to_remote_storage(tmp_path):
    """
    Simulates the Render deployment scenario: a 'worker' instance writes
    vectors and syncs to S3, then a separate 'web' instance (different
    local disk) refreshes from remote and can see them.
    """
    from tests.fakes import FakeS3Storage

    fake_storage = FakeS3Storage()

    worker_mgr = FaissIndexManager(
        str(tmp_path / "worker" / "index.faiss"),
        dimension=4,
        storage=fake_storage,
        remote_prefix="faiss-index",
    )
    ids = worker_mgr.allocate_ids(2)
    worker_mgr.add_vectors(ids, np.array([[1, 0, 0, 0], [0, 1, 0, 0]], dtype="float32"))

    # A second manager pointed at a *different* local path, sharing only
    # the fake remote storage -- standing in for the web service's
    # separate filesystem on Render.
    web_mgr = FaissIndexManager(
        str(tmp_path / "web" / "index.faiss"),
        dimension=4,
        storage=fake_storage,
        remote_prefix="faiss-index",
    )
    web_mgr.refresh_from_remote()

    hits = web_mgr.search_within_ids(np.array([[1, 0, 0, 0]], dtype="float32"), allowed_ids=ids, top_k=2)
    assert hits[0][0] == ids[0]


def test_faiss_manager_remote_sync_failure_does_not_crash_writes(tmp_path):
    """A broken S3 sync must not break the underlying embedding write."""

    class BrokenStorage:
        def download_to_path(self, key, local_path):
            raise RuntimeError("simulated S3 outage")

        def upload_fileobj(self, fileobj, key, content_type=None):
            raise RuntimeError("simulated S3 outage")

    mgr = FaissIndexManager(
        str(tmp_path / "index.faiss"),
        dimension=4,
        storage=BrokenStorage(),
        remote_prefix="faiss-index",
    )
    ids = mgr.allocate_ids(1)

    # Should not raise despite the broken storage backend.
    mgr.add_vectors(ids, np.array([[1, 0, 0, 0]], dtype="float32"))

    hits = mgr.search_within_ids(np.array([[1, 0, 0, 0]], dtype="float32"), allowed_ids=ids, top_k=1)
    assert hits[0][0] == ids[0]


# --- embed_transcript (mocked model, real FaissIndexManager) ---


class _FakeEmbeddingModel:
    def encode(self, texts, convert_to_numpy=True, normalize_embeddings=False):
        # Deterministic per-text "embedding": just a hash-derived vector.
        rng = np.random.default_rng(abs(hash(tuple(texts))) % (2**32))
        return rng.random((len(texts), 8)).astype("float32")


def test_embed_transcript_returns_metadata_for_each_chunk(monkeypatch, tmp_path):
    monkeypatch.setattr("app.ai.embedding_service._get_embedding_model", lambda: _FakeEmbeddingModel())
    monkeypatch.setattr("app.ai.embedding_service.get_faiss_manager", lambda dimension: FaissIndexManager(str(tmp_path / "idx.faiss"), dimension))

    result = embed_transcript(meeting_id="m1", transcript_text="Sentence one. Sentence two. Sentence three.")

    assert len(result) == 1
    assert result[0].faiss_id >= 1
    assert "Sentence one" in result[0].chunk_text


def test_embed_transcript_returns_empty_list_for_empty_transcript(monkeypatch, tmp_path):
    monkeypatch.setattr("app.ai.embedding_service._get_embedding_model", lambda: _FakeEmbeddingModel())
    monkeypatch.setattr("app.ai.embedding_service.get_faiss_manager", lambda dimension: FaissIndexManager(str(tmp_path / "idx.faiss"), dimension))

    assert embed_transcript(meeting_id="m1", transcript_text="   ") == []


# --- search_meetings (ownership-restricted search, end to end) ---


@pytest.fixture()
def search_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    import app.models  # noqa: F401

    Base.metadata.create_all(engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


def _make_user_with_meeting_and_embedding(db, faiss_id: int, chunk_text: str, email: str) -> uuid.UUID:
    user = User(name="Test", email=email, password_hash="x")
    db.add(user)
    db.commit()
    db.refresh(user)

    meeting = Meeting(
        user_id=user.id,
        title="M",
        file_type=MeetingFileType.AUDIO,
        file_key="k",
        original_filename="f.mp3",
        status=MeetingStatus.COMPLETED,
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)

    db.add(Embedding(meeting_id=meeting.id, faiss_id=faiss_id, chunk_index=0, chunk_text=chunk_text))
    db.commit()

    return user.id


def test_search_meetings_never_returns_another_users_embeddings(search_db, monkeypatch, tmp_path):
    index_path = str(tmp_path / "search_idx.faiss")
    mgr = FaissIndexManager(index_path, dimension=4)

    # User A's chunk is the closest match to the query; user B's is a decoy.
    vectors = np.array([[1, 0, 0, 0], [0.9, 0.1, 0, 0]], dtype="float32")
    ids = mgr.allocate_ids(2)
    mgr.add_vectors(ids, vectors.copy())

    user_a = _make_user_with_meeting_and_embedding(search_db, ids[0], "User A's private chunk", "a@example.com")
    user_b = _make_user_with_meeting_and_embedding(search_db, ids[1], "User B's private chunk", "b@example.com")

    monkeypatch.setattr("app.ai.embedding_service._get_embedding_model", lambda: _FakeEmbeddingModel())
    monkeypatch.setattr("app.ai.embedding_service.get_faiss_manager", lambda dimension: mgr)
    monkeypatch.setattr(
        "app.ai.search_service.embedding_service._get_embedding_model",
        lambda: type("M", (), {"encode": lambda self, texts, **kw: np.array([[1, 0, 0, 0]], dtype="float32")})(),
    )
    monkeypatch.setattr("app.ai.search_service.get_faiss_manager", lambda dimension: mgr)

    results_a = search_meetings(db=search_db, user_id=user_a, query_text="anything", top_k=5)
    assert len(results_a) == 1
    assert results_a[0].chunk_text == "User A's private chunk"

    results_b = search_meetings(db=search_db, user_id=user_b, query_text="anything", top_k=5)
    assert len(results_b) == 1
    assert results_b[0].chunk_text == "User B's private chunk"


def test_search_meetings_returns_empty_when_user_has_no_embeddings(search_db, monkeypatch):
    user = User(name="Empty", email="empty@example.com", password_hash="x")
    search_db.add(user)
    search_db.commit()
    search_db.refresh(user)

    results = search_meetings(db=search_db, user_id=user.id, query_text="anything", top_k=5)
    assert results == []
