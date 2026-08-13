"""In-memory fake of S3Storage's interface, used only in tests."""

from __future__ import annotations

import uuid


class FakeS3Storage:
    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}
        self.deleted_keys: list[str] = []

    def build_object_key(self, user_id: uuid.UUID, meeting_id: uuid.UUID, original_filename: str) -> str:
        suffix = "".join(ch for ch in original_filename if ch.isalnum() or ch in ".-_")[-100:]
        return f"users/{user_id}/meetings/{meeting_id}/{suffix or 'upload.bin'}"

    def upload_fileobj(self, fileobj, object_key: str, content_type: str | None = None) -> None:
        fileobj.seek(0)
        self.objects[object_key] = fileobj.read()

    def download_to_path(self, object_key: str, local_path: str) -> None:
        if object_key not in self.objects:
            raise FileNotFoundError(f"No such fake object: {object_key}")
        with open(local_path, "wb") as f:
            f.write(self.objects[object_key])

    def generate_presigned_download_url(self, object_key: str, expires_in_seconds: int = 3600) -> str:
        return f"https://fake-s3.test/{object_key}?expires_in={expires_in_seconds}"

    def delete_object(self, object_key: str) -> None:
        self.deleted_keys.append(object_key)
        self.objects.pop(object_key, None)
