"""
Key decision extraction via Gemini.

PRD.md -> Key Decisions: must distinguish "Discussion" from "Decision";
a proposal is not automatically a final decision. Implemented in Phase 8.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ExtractedDecision:
    decision: str
    context: str | None
    supporting_discussion: str | None
    timestamp_seconds: float | None


def extract_decisions(*, transcript_text: str) -> list[ExtractedDecision]:
    raise NotImplementedError("Decision extraction (Gemini) is implemented in Phase 8.")
