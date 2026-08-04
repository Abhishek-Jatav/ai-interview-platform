"""
Action item extraction via Gemini.

Rules.md -> AI Hallucination Boundary: assignee/deadline must be null when
not explicitly mentioned in the transcript -- never invented.
Implemented in Phase 8 (AI Intelligence).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ExtractedActionItem:
    task: str
    assignee: str | None
    deadline: str | None
    context: str | None
    confidence: float | None


def extract_action_items(*, transcript_text: str) -> list[ExtractedActionItem]:
    raise NotImplementedError("Action item extraction (Gemini) is implemented in Phase 8.")
