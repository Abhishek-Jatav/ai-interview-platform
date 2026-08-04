"""
Transcription via Faster-Whisper.

Phase 6 (Background Processing) only needs this seam to exist so the
Celery pipeline can call it and handle failure predictably. The real
Faster-Whisper integration lands in Phase 7.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TranscriptResult:
    full_text: str
    language: str | None
    segments: list[dict] | None  # [{start, end, speaker, text}, ...]
    duration_seconds: int | None


def transcribe_meeting(*, local_audio_path: str) -> TranscriptResult:
    """
    Run Faster-Whisper against the extracted audio and return a structured
    transcript. Not implemented until Phase 7 -- see Phases.md.
    """
    raise NotImplementedError("Transcription (Faster-Whisper) is implemented in Phase 7.")
