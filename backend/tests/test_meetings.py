"""Tests for /api/v1/meetings/* -- Phase 5 (Meeting Backend)."""

import io


def upload_file(client, headers, filename="standup.mp3", content=b"fake audio bytes", title=None):
    data = {"title": title} if title else {}
    files = {"file": (filename, io.BytesIO(content), "audio/mpeg")}
    return client.post("/api/v1/meetings", headers=headers, data=data, files=files)


def test_upload_meeting_requires_auth(client):
    files = {"file": ("standup.mp3", io.BytesIO(b"data"), "audio/mpeg")}
    r = client.post("/api/v1/meetings", files=files)
    assert r.status_code == 401


def test_upload_meeting_success(client, auth_headers):
    headers = auth_headers()
    r = upload_file(client, headers, title="Monday Standup")
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Monday Standup"
    assert body["file_type"] == "AUDIO"
    assert body["status"] == "UPLOADED"
    assert body["original_filename"] == "standup.mp3"


def test_upload_meeting_defaults_title_to_filename(client, auth_headers):
    headers = auth_headers()
    r = upload_file(client, headers, filename="q3_review.wav")
    assert r.status_code == 201
    assert r.json()["title"] == "q3_review.wav"


def test_upload_meeting_classifies_video(client, auth_headers):
    headers = auth_headers()
    files = {"file": ("call.mp4", io.BytesIO(b"fake video bytes"), "video/mp4")}
    r = client.post("/api/v1/meetings", headers=headers, files=files)
    assert r.status_code == 201
    assert r.json()["file_type"] == "VIDEO"


def test_upload_meeting_rejects_unsupported_extension(client, auth_headers):
    headers = auth_headers()
    files = {"file": ("notes.txt", io.BytesIO(b"just text"), "text/plain")}
    r = client.post("/api/v1/meetings", headers=headers, files=files)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"


def test_upload_meeting_rejects_empty_file(client, auth_headers):
    headers = auth_headers()
    files = {"file": ("empty.mp3", io.BytesIO(b""), "audio/mpeg")}
    r = client.post("/api/v1/meetings", headers=headers, files=files)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "EMPTY_FILE"


def test_upload_stores_object_in_storage_backend(client, auth_headers):
    headers = auth_headers()
    r = upload_file(client, headers, content=b"distinct-bytes-12345")
    assert r.status_code == 201
    assert any(b"distinct-bytes-12345" in v for v in client.fake_storage.objects.values())


def test_list_meetings_only_returns_own_meetings(client, auth_headers):
    headers_a = auth_headers(email="a@example.com")
    headers_b = auth_headers(email="b@example.com")

    upload_file(client, headers_a, filename="a1.mp3")
    upload_file(client, headers_a, filename="a2.mp3")
    upload_file(client, headers_b, filename="b1.mp3")

    r = client.get("/api/v1/meetings", headers=headers_a)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 2
    assert {m["original_filename"] for m in body["meetings"]} == {"a1.mp3", "a2.mp3"}


def test_get_meeting_by_owner_succeeds(client, auth_headers):
    headers = auth_headers()
    meeting_id = upload_file(client, headers).json()["id"]

    r = client.get(f"/api/v1/meetings/{meeting_id}", headers=headers)
    assert r.status_code == 200
    assert r.json()["id"] == meeting_id


def test_get_meeting_by_non_owner_is_forbidden(client, auth_headers):
    headers_a = auth_headers(email="owner@example.com")
    headers_b = auth_headers(email="intruder@example.com")
    meeting_id = upload_file(client, headers_a).json()["id"]

    r = client.get(f"/api/v1/meetings/{meeting_id}", headers=headers_b)
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "MEETING_FORBIDDEN"


def test_get_nonexistent_meeting_is_404(client, auth_headers):
    headers = auth_headers()
    r = client.get("/api/v1/meetings/00000000-0000-0000-0000-000000000000", headers=headers)
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "MEETING_NOT_FOUND"


def test_download_url_for_owner(client, auth_headers):
    headers = auth_headers()
    meeting_id = upload_file(client, headers).json()["id"]

    r = client.get(f"/api/v1/meetings/{meeting_id}/download-url", headers=headers)
    assert r.status_code == 200
    assert r.json()["url"].startswith("https://fake-s3.test/")


def test_delete_meeting_removes_it_and_its_storage_object(client, auth_headers):
    headers = auth_headers()
    meeting_id = upload_file(client, headers).json()["id"]

    r = client.delete(f"/api/v1/meetings/{meeting_id}", headers=headers)
    assert r.status_code == 204

    r2 = client.get(f"/api/v1/meetings/{meeting_id}", headers=headers)
    assert r2.status_code == 404
    assert len(client.fake_storage.deleted_keys) == 1


def test_delete_meeting_by_non_owner_is_forbidden(client, auth_headers):
    headers_a = auth_headers(email="owner2@example.com")
    headers_b = auth_headers(email="intruder2@example.com")
    meeting_id = upload_file(client, headers_a).json()["id"]

    r = client.delete(f"/api/v1/meetings/{meeting_id}", headers=headers_b)
    assert r.status_code == 403
