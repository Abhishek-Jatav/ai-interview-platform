"""
Shared pytest fixtures.

Tests run against an isolated in-memory-per-test SQLite database so they
never touch the real Neon Postgres instance. Production still targets
Postgres exclusively (see PRD.md / Architecture.md) -- SQLite is only used
here because our models use portable SQLAlchemy types (Uuid, JSON).
"""

import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-tests-only")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.session import get_db
from app.main import app


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    import app.models  # noqa: F401  (register all models on Base.metadata)

    Base.metadata.create_all(engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture()
def client(db_session, monkeypatch):
    from tests.fakes import FakeS3Storage

    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    fake_storage = FakeS3Storage()
    monkeypatch.setattr("app.services.meeting_service.get_s3_storage", lambda: fake_storage)

    queued_meeting_ids: list[str] = []
    monkeypatch.setattr(
        "app.services.meeting_service.enqueue_meeting_processing",
        lambda meeting_id: queued_meeting_ids.append(str(meeting_id)),
    )

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        test_client.fake_storage = fake_storage  # type: ignore[attr-defined]
        test_client.queued_meeting_ids = queued_meeting_ids  # type: ignore[attr-defined]
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client):
    """Registers + logs in a fresh user, returns Authorization headers for it."""

    def _make(email: str = "test@example.com", password: str = "password123", name: str = "Test User"):
        client.post("/api/v1/auth/register", json={"name": name, "email": email, "password": password})
        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        token = r.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _make
