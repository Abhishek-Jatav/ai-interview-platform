"""
Action item extraction via Gemini (Phase 8 -- AI Intelligence).

Rules.md -> AI Hallucination Boundary: assignee/deadline must be null
(never invented) when not explicitly stated in the transcript.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.ai.gemini_client import generate_structured, none_if_blank

_SYSTEM_INSTRUCTION = (
    "You extract action items from meeting transcripts. An action item is a "
    "concrete task someone needs to do after the meeting. "
    "CRITICAL RULE: if an assignee or deadline is not explicitly stated in "
    "the transcript, you MUST set that field to null. Never guess or infer "
    "a name or date that isn't clearly present. If there are no action "
    "items, return an empty list."
)


class _ActionItemSchema(BaseModel):
    task: str = Field(description="What needs to be done.")
    assignee: str | None = Field(description="Who is responsible, or null if not explicitly stated.")
    deadline: str | None = Field(description="When it's due (as stated, e.g. 'Friday'), or null if not stated.")
    context: str | None = Field(description="Brief context for why this task exists.")
    confidence: float | None = Field(description="0-1 confidence this is truly an action item.")


class _ActionItemsSchema(BaseModel):
    action_items: list[_ActionItemSchema]


@dataclass
class ExtractedActionItem:
    task: str
    assignee: str | None
    deadline: str | None
    context: str | None
    confidence: float | None


def extract_action_items(*, transcript_text: str) -> list[ExtractedActionItem]:
    prompt = (
        "Extract all action items from the following meeting transcript.\n\n"
        "Transcript:\n"
        f"{transcript_text}\n\n"
        "Remember: assignee and deadline must be null unless explicitly stated."
    )

    result = generate_structured(
        prompt=prompt,
        response_schema=_ActionItemsSchema,
        system_instruction=_SYSTEM_INSTRUCTION,
    )

    return [
        ExtractedActionItem(
            task=item.task,
            assignee=none_if_blank(item.assignee),
            deadline=none_if_blank(item.deadline),
            context=none_if_blank(item.context),
            confidence=item.confidence,
        )
        for item in result.action_items
    ]
