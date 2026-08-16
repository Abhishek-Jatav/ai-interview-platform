"""Tests for GET /api/v1/analytics -- backend SQL-aggregated stats (PRD.md -> Analytics Dashboard)."""

import io

from app.models.meeting import MeetingStatus

_MP3_HEADER = b"ID3\x03\x00\x00\x00\x00\x00\x00"


def register_and_login(client, email="analytics@example.com", password="password123"):
    client.post("/api/v1/auth/register", json={"name": "Analytics Test", "email": email, "password": password})
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def upload(client, headers, filename="clip.mp3"):
    files = {"file": (filename, io.BytesIO(_MP3_HEADER + b"audio bytes"), "audio/mpeg")}
    r = client.post("/api/v1/meetings", headers=headers, files=files)
    assert r.status_code == 201
    return r.json()["id"]


def test_analytics_requires_auth(client):
    r = client.get("/api/v1/analytics")
    assert r.status_code == 401


def test_analytics_for_new_user_is_all_zeros(client, auth_headers):
    headers = auth_headers()
    r = client.get("/api/v1/analytics", headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total_meetings"] == 0
    assert body["uploaded_meetings"] == 0
    assert body["processing_meetings"] == 0
    assert body["completed_meetings"] == 0
    assert body["failed_meetings"] == 0
    assert body["total_duration_seconds"] == 0
    assert body["search_count"] == 0
    assert body["most_recent_meeting_at"] is None
    assert body["member_since"]


def test_analytics_counts_meetings_by_status(client, auth_headers, db_session):
    headers = auth_headers()
    meeting_ids = [upload(client, headers, filename=f"m{i}.mp3") for i in range(4)]

    # Freshly uploaded meetings start as UPLOADED; move a few to other
    # statuses directly via the DB to exercise every bucket, since the
    # AI pipeline itself is exercised in test_meeting_processing_task.py.
    import uuid

    from app.models.meeting import Meeting

    statuses = [MeetingStatus.PROCESSING, MeetingStatus.COMPLETED, MeetingStatus.FAILED, MeetingStatus.UPLOADED]
    for meeting_id, status in zip(meeting_ids, statuses, strict=True):
        meeting = db_session.get(Meeting, uuid.UUID(meeting_id))
        meeting.status = status
        if status == MeetingStatus.COMPLETED:
            meeting.duration_seconds = 125
    db_session.commit()

    r = client.get("/api/v1/analytics", headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total_meetings"] == 4
    assert body["uploaded_meetings"] == 1
    assert body["processing_meetings"] == 1
    assert body["completed_meetings"] == 1
    assert body["failed_meetings"] == 1
    assert body["total_duration_seconds"] == 125
    assert body["most_recent_meeting_at"] is not None


def test_analytics_counts_search_history(client, auth_headers):
    headers = auth_headers()
    client.get("/api/v1/search", headers=headers, params={"q": "pricing decisions"})
    client.get("/api/v1/search", headers=headers, params={"q": "action items"})

    r = client.get("/api/v1/analytics", headers=headers)
    assert r.status_code == 200
    assert r.json()["search_count"] == 2


def test_analytics_never_counts_another_users_meetings(client, auth_headers):
    """Rules.md -> user data isolation: analytics must be scoped per-user like everything else."""
    headers_a = auth_headers(email="analytics-a@example.com")
    headers_b = auth_headers(email="analytics-b@example.com")

    upload(client, headers_a)
    upload(client, headers_a)
    upload(client, headers_b)

    body_a = client.get("/api/v1/analytics", headers=headers_a).json()
    body_b = client.get("/api/v1/analytics", headers=headers_b).json()

    assert body_a["total_meetings"] == 2
    assert body_b["total_meetings"] == 1
