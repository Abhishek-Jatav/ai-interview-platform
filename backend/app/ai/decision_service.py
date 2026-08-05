"""
Key decision extraction via Gemini (Phase 8 -- AI Intelligence).

PRD.md -> Key Decisions: must distinguish "Discussion" from "Decision" --
a proposal that was merely floated is not automatically a final decision.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.ai.gemini_client import generate_structured, none_if_blank

_SYSTEM_INSTRUCTION = (
    "You extract concrete decisions from meeting transcripts. A decision is "
    "something the group explicitly agreed on or committed to -- not every "
    "idea, proposal, or option that was merely discussed. If people only "
    "discussed possibilities without agreeing on one, that is NOT a "
    "decision and must not be included. If there are no real decisions, "
    "return an empty list. Never invent a decision that wasn't actually "
    "reached."
)


class _DecisionSchema(BaseModel):
    decision: str = Field(description="The concrete decision that was made.")
    context: str | None = Field(description="Why this decision came up.")
    supporting_discussion: str | None = Field(description="Relevant discussion that led to the decision.")
    timestamp_seconds: float | None = Field(description="Approximate time in the meeting, if inferable, else null.")


class _DecisionsSchema(BaseModel):
    decisions: list[_DecisionSchema]


@dataclass
class ExtractedDecision:
    decision: str
    context: str | None
    supporting_discussion: str | None
    timestamp_seconds: float | None


def extract_decisions(*, transcript_text: str) -> list[ExtractedDecision]:
    prompt = (
        "Extract all concrete decisions made in the following meeting transcript. "
        "Do not include ideas or options that were only discussed but not decided.\n\n"
        "Transcript:\n"
        f"{transcript_text}"
    )

    result = generate_structured(
        prompt=prompt,
        response_schema=_DecisionsSchema,
        system_instruction=_SYSTEM_INSTRUCTION,
    )

    return [
        ExtractedDecision(
            decision=item.decision,
            context=none_if_blank(item.context),
            supporting_discussion=none_if_blank(item.supporting_discussion),
            timestamp_seconds=item.timestamp_seconds,
        )
        for item in result.decisions
    ]
