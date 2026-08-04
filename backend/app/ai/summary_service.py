"""
AI meeting summary generation via Gemini.

Rules.md -> AI Structured Output: responses must use a structured schema
and be validated before storage -- never save raw AI output blindly.
Implemented in Phase 8 (AI Intelligence); this is the seam Phase 6's
pipeline calls.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class MeetingSummary:
    overview: str
    main_topics: list[str]
    discussion_points: list[str]
    conclusions: list[str]
    key_takeaways: list[str]


def generate_summary(*, transcript_text: str) -> MeetingSummary:
    raise NotImplementedError("AI summary generation (Gemini) is implemented in Phase 8.")
