"""
Extracts a local audio file from the meeting's S3 object (downloading video
and stripping the audio track when needed) so Faster-Whisper has a plain
audio file to work with. Implemented in Phase 7 (AI Transcription).
"""

from __future__ import annotations


def extract_audio(*, file_key: str, file_type: str) -> str:
    """
    Downloads the meeting's file from S3 and returns a local filesystem
    path to a playable audio file (converting video -> audio if needed).
    """
    raise NotImplementedError("Audio extraction is implemented in Phase 7.")
