"""
Unit tests for app/ai/gemini_client.py and the three Gemini-backed
services (summary, action items, decisions). No real network calls --
`_get_client` is monkeypatched with a fake client.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from app.ai.gemini_client import AIGenerationError, generate_structured


class _Widget(BaseModel):
    name: str
    count: int


class _FakeResponse:
    def __init__(self, parsed=None, text: str | None = None):
        self.parsed = parsed
        self.text = text


class _FakeModels:
    def __init__(self, behavior):
        self._behavior = behavior

    def generate_content(self, *, model, contents, config):
        return self._behavior(model=model, contents=contents, config=config)


class _FakeClient:
    def __init__(self, behavior):
        self.models = _FakeModels(behavior)


@pytest.fixture(autouse=True)
def _reset_client_cache():
    from app.ai import gemini_client

    gemini_client._get_client.cache_clear()
    yield
    gemini_client._get_client.cache_clear()


def _patch_client(monkeypatch, behavior):
    monkeypatch.setattr("app.ai.gemini_client._get_client", lambda: _FakeClient(behavior))


def test_generate_structured_returns_parsed_response(monkeypatch):
    _patch_client(monkeypatch, lambda **kwargs: _FakeResponse(parsed=_Widget(name="gizmo", count=3)))

    result = generate_structured(prompt="describe a widget", response_schema=_Widget)

    assert result.name == "gizmo"
    assert result.count == 3


def test_generate_structured_falls_back_to_manual_json_parsing(monkeypatch):
    _patch_client(monkeypatch, lambda **kwargs: _FakeResponse(parsed=None, text='{"name": "gadget", "count": 5}'))

    result = generate_structured(prompt="describe a widget", response_schema=_Widget)

    assert result.name == "gadget"
    assert result.count == 5


def test_generate_structured_raises_on_empty_response(monkeypatch):
    _patch_client(monkeypatch, lambda **kwargs: _FakeResponse(parsed=None, text=None))

    with pytest.raises(AIGenerationError, match="empty response"):
        generate_structured(prompt="x", response_schema=_Widget)


def test_generate_structured_raises_on_malformed_json(monkeypatch):
    _patch_client(monkeypatch, lambda **kwargs: _FakeResponse(parsed=None, text="not valid json {{"))

    with pytest.raises(AIGenerationError, match="expected structured schema"):
        generate_structured(prompt="x", response_schema=_Widget)


def test_generate_structured_wraps_rate_limit_error(monkeypatch):
    from google.genai import errors as genai_errors

    def _raise_rate_limit(**kwargs):
        exc = genai_errors.ClientError(429, {"error": {"message": "rate limited"}})
        raise exc

    _patch_client(monkeypatch, _raise_rate_limit)

    with pytest.raises(AIGenerationError, match="rate limit"):
        generate_structured(prompt="x", response_schema=_Widget)


def test_generate_structured_wraps_server_error(monkeypatch):
    from google.genai import errors as genai_errors

    def _raise_server_error(**kwargs):
        raise genai_errors.ServerError(503, {"error": {"message": "model overloaded"}})

    _patch_client(monkeypatch, _raise_server_error)

    with pytest.raises(AIGenerationError, match="provider error"):
        generate_structured(prompt="x", response_schema=_Widget)


# --- Higher-level services, mocking generate_structured directly ---


def test_summary_service_maps_schema_to_dataclass(monkeypatch):
    from app.ai.summary_service import _SummarySchema, generate_summary

    fake = _SummarySchema(
        overview="Short overview.",
        main_topics=["Budget"],
        discussion_points=["Discussed Q3 spend"],
        conclusions=["Approved budget"],
        key_takeaways=["Budget approved"],
    )
    monkeypatch.setattr("app.ai.summary_service.generate_structured", lambda **kwargs: fake)

    result = generate_summary(transcript_text="some transcript")

    assert result.overview == "Short overview."
    assert result.main_topics == ["Budget"]


def test_action_item_service_preserves_null_assignee_and_deadline(monkeypatch):
    from app.ai.action_item_service import (
        _ActionItemSchema,
        _ActionItemsSchema,
        extract_action_items,
    )

    fake = _ActionItemsSchema(
        action_items=[
            _ActionItemSchema(task="Follow up with client", assignee=None, deadline=None, context=None, confidence=0.6)
        ]
    )
    monkeypatch.setattr("app.ai.action_item_service.generate_structured", lambda **kwargs: fake)

    result = extract_action_items(transcript_text="some transcript")

    assert len(result) == 1
    assert result[0].assignee is None
    assert result[0].deadline is None


def test_action_item_service_normalizes_blank_strings_to_none(monkeypatch):
    """
    Rules.md -> AI Hallucination Boundary: even if Gemini returns an empty
    string instead of null (despite the prompt), it must be normalized to
    None rather than stored as a fake-looking blank value.
    """
    from app.ai.action_item_service import (
        _ActionItemSchema,
        _ActionItemsSchema,
        extract_action_items,
    )

    fake = _ActionItemsSchema(
        action_items=[
            _ActionItemSchema(task="Follow up with client", assignee="  ", deadline="", context="", confidence=0.6)
        ]
    )
    monkeypatch.setattr("app.ai.action_item_service.generate_structured", lambda **kwargs: fake)

    result = extract_action_items(transcript_text="some transcript")

    assert result[0].assignee is None
    assert result[0].deadline is None
    assert result[0].context is None


def test_decision_service_maps_schema_to_dataclass(monkeypatch):
    from app.ai.decision_service import (
        _DecisionSchema,
        _DecisionsSchema,
        extract_decisions,
    )

    fake = _DecisionsSchema(
        decisions=[
            _DecisionSchema(
                decision="Adopt the new pricing model.",
                context="Discussed for a quarter.",
                supporting_discussion="Sales and finance both agreed.",
                timestamp_seconds=120.5,
            )
        ]
    )
    monkeypatch.setattr("app.ai.decision_service.generate_structured", lambda **kwargs: fake)

    result = extract_decisions(transcript_text="some transcript")

    assert len(result) == 1
    assert result[0].decision == "Adopt the new pricing model."
    assert result[0].timestamp_seconds == 120.5
