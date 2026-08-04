"""
Thin wrapper around boto3 S3 client.

Rules.md -> S3 Rules: meeting files belong in S3, never in Postgres, and
credentials are never exposed to the frontend. This module is the *only*
place in the app that should import boto3 directly.
"""

from __future__ import annotations

import uuid
from datetime import timedelta

import boto3
from botocore.client import Config as BotoConfig

from app.core.config import get_settings

settings = get_settings()


class S3Storage:
    def __init__(self) -> None:
        self._client = boto3.client(
            "s3",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id or None,
            aws_secret_access_key=settings.aws_secret_access_key or None,
            config=BotoConfig(signature_version="s3v4"),
        )
        self._bucket = settings.aws_s3_bucket_name

    def build_object_key(self, user_id: uuid.UUID, meeting_id: uuid.UUID, original_filename: str) -> str:
        """
        Generate a safe, unguessable storage key. Never trust or reuse the
        client-supplied filename directly (Rules.md -> File Upload Rules).
        """
        suffix = "".join(ch for ch in original_filename if ch.isalnum() or ch in ".-_")[-100:]
        return f"users/{user_id}/meetings/{meeting_id}/{suffix or 'upload.bin'}"

    def upload_fileobj(self, fileobj, object_key: str, content_type: str | None = None) -> None:
        extra_args = {"ContentType": content_type} if content_type else {}
        self._client.upload_fileobj(fileobj, self._bucket, object_key, ExtraArgs=extra_args)

    def download_to_path(self, object_key: str, local_path: str) -> None:
        self._client.download_file(self._bucket, object_key, local_path)

    def generate_presigned_download_url(self, object_key: str, expires_in_seconds: int = 3600) -> str:
        return self._client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": object_key},
            ExpiresIn=expires_in_seconds,
        )

    def delete_object(self, object_key: str) -> None:
        self._client.delete_object(Bucket=self._bucket, Key=object_key)


_storage_singleton: S3Storage | None = None


def get_s3_storage() -> S3Storage:
    global _storage_singleton
    if _storage_singleton is None:
        _storage_singleton = S3Storage()
    return _storage_singleton
