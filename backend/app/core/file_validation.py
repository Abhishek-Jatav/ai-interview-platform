"""
Upload validation helpers (Rules.md -> File Upload Rules / S3 Rules).

Never trust the client-supplied filename or a declared content-type alone;
this module checks extension + actual size against configured limits.
"""

from __future__ import annotations

import os

from fastapi import UploadFile

from app.core.config import get_settings
from app.core.exceptions import ValidationAppError
from app.models.meeting import MeetingFileType

settings = get_settings()

_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
_VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv", ".avi"}


def _extension_of(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()


def validate_and_classify_upload(file: UploadFile) -> MeetingFileType:
    """
    Validates extension + size for an incoming meeting upload and returns
    whether it's AUDIO or VIDEO. Raises ValidationAppError on any failure.
    """
    if not file.filename:
        raise ValidationAppError("Uploaded file is missing a filename.", code="MISSING_FILENAME")

    extension = _extension_of(file.filename)
    allowed = set(settings.allowed_upload_extensions_list)
    if extension not in allowed:
        raise ValidationAppError(
            f"File type '{extension}' is not supported.",
            code="UNSUPPORTED_FILE_TYPE",
        )

    # file.file is a SpooledTemporaryFile; safe to seek without loading
    # everything into memory at once.
    file.file.seek(0, os.SEEK_END)
    size_bytes = file.file.tell()
    file.file.seek(0)

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise ValidationAppError(
            f"File exceeds the {settings.max_upload_size_mb}MB upload limit.",
            code="FILE_TOO_LARGE",
        )
    if size_bytes == 0:
        raise ValidationAppError("Uploaded file is empty.", code="EMPTY_FILE")

    if extension in _AUDIO_EXTENSIONS:
        return MeetingFileType.AUDIO
    if extension in _VIDEO_EXTENSIONS:
        return MeetingFileType.VIDEO

    # Extension passed the configured allow-list but isn't in either of our
    # audio/video buckets -- treat as a config mismatch, not a silent guess.
    raise ValidationAppError(
        f"File type '{extension}' is allowed but not classified as audio or video.",
        code="UNCLASSIFIED_FILE_TYPE",
    )
