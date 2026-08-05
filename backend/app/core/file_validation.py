"""
Upload validation helpers (Rules.md -> File Upload Rules / S3 Rules).

Never trust the client-supplied filename or a declared content-type alone;
this module checks extension, actual file content (magic bytes), and size
against configured limits. A hand-rolled signature check is used instead
of pulling in a MIME-sniffing library + its system dependencies (Rules.md
-> Libraries Rule) since the set of formats we accept is small and fixed.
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


def _matches_known_signature(header: bytes, extension: str) -> bool:
    """
    Checks the first bytes of the file against the magic-number signature
    expected for `extension`. Returns False if the content clearly doesn't
    match what the extension claims (Rules.md -> "Do not trust the
    filename supplied by the client").
    """
    if extension == ".mp3":
        return header.startswith(b"ID3") or header[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2", b"\xff\xe3")
    if extension == ".wav":
        return header.startswith(b"RIFF") and header[8:12] == b"WAVE"
    if extension in (".m4a", ".mp4", ".mov"):
        # ISO Base Media File Format container: bytes 4-8 are "ftyp".
        return header[4:8] == b"ftyp"
    if extension == ".ogg":
        return header.startswith(b"OggS")
    if extension == ".flac":
        return header.startswith(b"fLaC")
    if extension in (".webm", ".mkv"):
        return header.startswith(b"\x1a\x45\xdf\xa3")  # EBML header
    if extension == ".avi":
        return header.startswith(b"RIFF") and header[8:12] == b"AVI "
    if extension == ".aac":
        # Raw ADTS AAC has no reliable universal magic number; accept any
        # non-empty content here and rely on Faster-Whisper/ffmpeg to
        # reject genuinely unplayable files downstream during processing.
        return True

    return False


def validate_and_classify_upload(file: UploadFile) -> MeetingFileType:
    """
    Validates extension, content signature, and size for an incoming
    meeting upload, and returns whether it's AUDIO or VIDEO. Raises
    ValidationAppError on any failure.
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

    header = file.file.read(16)
    file.file.seek(0)
    if not _matches_known_signature(header, extension):
        raise ValidationAppError(
            f"This file's content doesn't look like a valid {extension} file.",
            code="FILE_CONTENT_MISMATCH",
        )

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
