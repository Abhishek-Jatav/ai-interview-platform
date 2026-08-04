"""
Transcription via Faster-Whisper (Phase 7 -- AI Transcription).

PRD.md -> AI Transcription: generate full transcript, timestamps where
available, and (if implemented) speaker info. Advanced diarization is
explicitly out of MVP scope (PRD.md -> MVP Boundaries), so segments carry
timing but not a real speaker label unless supplied.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


@dataclass
class TranscriptResult:
    full_text: str
    language: str | None
    segments: list[dict] | None  # [{start, end, speaker, text}, ...]
    duration_seconds: int | None


@lru_cache
def _get_model():
    # Imported lazily: importing faster_whisper (and its ctranslate2
    # backend) is fairly heavy, and we don't want it to slow down every
    # FastAPI process/import (e.g. plain API requests, tests) that never
    # actually transcribes anything.
    from faster_whisper import WhisperModel

    logger.info(
        "Loading Faster-Whisper model=%s device=%s",
        settings.whisper_model_size,
        settings.whisper_device,
    )
    compute_type = "int8" if settings.whisper_device == "cpu" else "float16"
    return WhisperModel(settings.whisper_model_size, device=settings.whisper_device, compute_type=compute_type)


def transcribe_meeting(*, local_audio_path: str) -> TranscriptResult:
    """
    Runs Faster-Whisper against a local (already-extracted) audio file and
    returns a structured transcript. Raises on any transcription failure --
    the caller (app/workers/tasks.py) is responsible for turning that into
    a FAILED meeting status (Rules.md -> AI Failure Handling).
    """
    if not os.path.exists(local_audio_path):
        raise FileNotFoundError(f"Audio file not found for transcription: {local_audio_path}")

    model = _get_model()
    segments_iter, info = model.transcribe(local_audio_path, beam_size=5, vad_filter=True)

    segments: list[dict] = []
    full_text_parts: list[str] = []
    for segment in segments_iter:
        text = segment.text.strip()
        full_text_parts.append(text)
        segments.append(
            {
                "start": round(segment.start, 2),
                "end": round(segment.end, 2),
                "speaker": None,  # diarization is out of MVP scope (PRD.md)
                "text": text,
            }
        )

    return TranscriptResult(
        full_text=" ".join(full_text_parts).strip(),
        language=info.language,
        segments=segments or None,
        duration_seconds=int(info.duration) if info.duration else None,
    )
