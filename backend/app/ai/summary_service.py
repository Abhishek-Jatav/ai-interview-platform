"""
AI meeting summary generation via Gemini (Phase 8 -- AI Intelligence).

PRD.md -> AI Meeting Summary: overview, main topics, discussion points,
conclusions, key takeaways -- concise, not a re-statement of the
transcript.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.ai.gemini_client import generate_structured

_SYSTEM_INSTRUCTION = (
    "You summarize meeting transcripts for busy professionals. Be concise and "
    "specific. Never invent facts, names, numbers, or outcomes that are not "
    "clearly present in the transcript. If the transcript is too short or "
    "unclear to summarize meaningfully, say so honestly in the overview "
    "rather than fabricating content."
)


class _SummarySchema(BaseModel):
    overview: str = Field(description="2-3 sentence high-level summary of what the meeting was about.")
    main_topics: list[str] = Field(description="Short labels for the main topics discussed.")
    discussion_points: list[str] = Field(description="Key points raised during discussion.")
    conclusions: list[str] = Field(description="What the meeting concluded, if anything.")
    key_takeaways: list[str] = Field(description="The most important things a reader should remember.")


@dataclass
class MeetingSummary:
    overview: str
    main_topics: list[str]
    discussion_points: list[str]
    conclusions: list[str]
    key_takeaways: list[str]


def generate_summary(*, transcript_text: str) -> MeetingSummary:
    prompt = (
        "Summarize the following meeting transcript.\n\n"
        "Transcript:\n"
        f"{transcript_text}\n\n"
        "Return only the structured summary -- overview, main topics, discussion "
        "points, conclusions, and key takeaways. Do not repeat the transcript "
        "verbatim; synthesize it."
    )

    result = generate_structured(
        prompt=prompt,
        response_schema=_SummarySchema,
        system_instruction=_SYSTEM_INSTRUCTION,
    )

    return MeetingSummary(
        overview=result.overview,
        main_topics=result.main_topics,
        discussion_points=result.discussion_points,
        conclusions=result.conclusions,
        key_takeaways=result.key_takeaways,
    )
