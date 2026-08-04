"""
Downloads the meeting's original file from S3 and converts it to a plain
16kHz mono WAV file that Faster-Whisper can consume, regardless of whether
the source was audio or video (Phase 7 -- AI Transcription).

Uses ffmpeg directly via subprocess rather than a Python wrapper library --
one less dependency, and ffmpeg's CLI is already the de facto standard
(Rules.md -> Libraries Rule: don't add a dependency you don't need).
"""

from __future__ import annotations

import subprocess
import tempfile
import uuid
from pathlib import Path

from app.core.logging import get_logger
from app.storage.s3_storage import S3Storage, get_s3_storage

logger = get_logger(__name__)

# Faster-Whisper's expected input format.
_TARGET_SAMPLE_RATE = 16000


def extract_audio(*, file_key: str, file_type: str, storage: S3Storage | None = None) -> str:
    """
    Downloads `file_key` from S3 and returns the local filesystem path to a
    16kHz mono WAV file ready for transcription. Caller is responsible for
    cleaning up the returned file (and its parent temp dir) when done.
    """
    storage = storage or get_s3_storage()

    work_dir = Path(tempfile.mkdtemp(prefix="meeting_audio_"))
    source_suffix = Path(file_key).suffix or (".mp4" if file_type == "VIDEO" else ".mp3")
    source_path = work_dir / f"source{source_suffix}"
    output_path = work_dir / f"{uuid.uuid4()}.wav"

    logger.info("Downloading %s for audio extraction", file_key)
    storage.download_to_path(file_key, str(source_path))

    cmd = [
        "ffmpeg",
        "-y",  # overwrite output if present
        "-i", str(source_path),
        "-vn",  # drop any video stream
        "-acodec", "pcm_s16le",
        "-ar", str(_TARGET_SAMPLE_RATE),
        "-ac", "1",  # mono
        str(output_path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logger.error("ffmpeg failed for %s: %s", file_key, result.stderr[-2000:])
        raise RuntimeError(f"Audio extraction failed for {file_key}: ffmpeg exited {result.returncode}")

    # Source file no longer needed once we have the extracted WAV.
    source_path.unlink(missing_ok=True)

    return str(output_path)
