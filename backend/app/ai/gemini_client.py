"""
Shared Gemini client wrapper.

Rules.md -> AI Failure Handling: the system must handle timeouts, rate
limits, invalid responses, malformed JSON, provider errors, and model
unavailability without crashing. Every app/ai/*_service.py module routes
its Gemini calls through `generate_structured` below so that handling is
centralized rather than repeated per-service (Rules.md -> Reusable Code).

Rules.md -> AI Structured Output: responses always use a structured
schema (a Pydantic model here) and are validated before the caller ever
sees them.
"""

from __future__ import annotations

from functools import lru_cache
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

SchemaT = TypeVar("SchemaT", bound=BaseModel)


class AIGenerationError(Exception):
    """
    Raised for any Gemini failure mode Rules.md calls out: timeout, rate
    limit, invalid response, malformed JSON, provider error, or model
    unavailable. Callers (the Celery pipeline) catch this the same way
    they catch NotImplementedError -- turning it into a FAILED meeting
    status with a clear reason, never a crashed worker.
    """


def none_if_blank(value: str | None) -> str | None:
    """
    Defense in depth for Rules.md -> AI Hallucination Boundary: prompts
    ask Gemini to return null when a field isn't stated, but models
    sometimes return an empty (or whitespace-only) string instead.
    Normalize that here rather than trusting the prompt alone.
    """
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


@lru_cache
def _get_client():
    # Imported lazily so plain API requests / tests that never touch
    # Gemini don't pay for importing the SDK.
    from google import genai

    if not settings.gemini_api_key:
        raise AIGenerationError("GEMINI_API_KEY is not configured.")

    from google.genai import types

    return genai.Client(
        api_key=settings.gemini_api_key,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=6, initial_delay=3, max_delay=30)
        ),
    )


def generate_structured(*, prompt: str, response_schema: type[SchemaT], system_instruction: str | None = None) -> SchemaT:
    """
    Sends `prompt` to Gemini, requesting JSON that matches `response_schema`,
    and returns a validated instance of it. Raises AIGenerationError for
    every failure mode instead of letting SDK-specific exceptions leak
    into the rest of the app.
    """
    from google.genai import errors as genai_errors
    from google.genai import types

    client = _get_client()

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=response_schema,
        system_instruction=system_instruction,
        temperature=0.2,  # low temperature: we want faithful extraction, not creative writing
    )

    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=config,
        )
    except genai_errors.ClientError as exc:
        # 4xx: bad request, invalid API key, rate limit (429), etc.
        status = getattr(exc, "code", None)
        if status == 429:
            raise AIGenerationError("Gemini rate limit exceeded.") from exc
        raise AIGenerationError(f"Gemini rejected the request: {exc}") from exc
    except genai_errors.ServerError as exc:
        # 5xx: provider-side outage / model unavailable.
        raise AIGenerationError(f"Gemini provider error / model unavailable: {exc}") from exc
    except TimeoutError as exc:
        raise AIGenerationError("Gemini request timed out.") from exc
    except Exception as exc:
        raise AIGenerationError(f"Unexpected error calling Gemini: {exc}") from exc

    if response.parsed is not None:
        # SDK already validated + parsed into response_schema for us.
        return response.parsed

    # Fall back to manual parsing/validation if `.parsed` wasn't populated
    # (e.g. the model returned JSON that's syntactically valid but doesn't
    # quite match the schema in a way the SDK's own parsing tolerates).
    raw_text = getattr(response, "text", None)
    if not raw_text:
        raise AIGenerationError("Gemini returned an empty response.")

    try:
        return response_schema.model_validate_json(raw_text)
    except ValidationError as exc:
        logger.error("Gemini response failed schema validation: %s | raw=%s", exc, raw_text[:2000])
        raise AIGenerationError("Gemini response did not match the expected structured schema.") from exc
