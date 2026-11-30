"""Cerebras wiring: `CEREBRAS_API_KEY` must reach the chat client explicitly.

`ChatOpenAI` falls back to `OPENAI_API_KEY` when `api_key` is not passed,
which would silently target the wrong provider. A missing key must not crash
construction; generation fails closed at the graph instead. This test pins
env var in, client kwarg out.
"""

from __future__ import annotations

import pytest

import src.agent.llm as llm_mod
import src.ui.app as app


@pytest.fixture()
def captured(monkeypatch):
    box: dict = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs):
            box.update(kwargs)

    monkeypatch.setattr(llm_mod, "ChatOpenAI", FakeChatOpenAI)
    return box


def test_build_llm_passes_cerebras_key(monkeypatch, captured):
    """build_llm must forward CEREBRAS_API_KEY as api_key."""
    monkeypatch.setenv("CEREBRAS_API_KEY", "test-cerebras-key-123")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app.build_llm()
    assert captured.get("api_key") == "test-cerebras-key-123"
    assert captured.get("temperature") == 0
    assert captured.get("base_url") == llm_mod.CEREBRAS_BASE_URL


def test_build_llm_targets_cerebras(monkeypatch, captured):
    """The base URL must be Cerebras, never OpenAI's default."""
    monkeypatch.delenv("CEREBRAS_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app.build_llm()
    assert str(captured.get("base_url")).rstrip("/").endswith("cerebras.ai/v1")


def test_build_llm_works_without_key(monkeypatch, captured):
    """No Cerebras key in env must not crash construction (fail-closed later)."""
    monkeypatch.delenv("CEREBRAS_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app.build_llm()
    assert captured.get("api_key")  # a placeholder, never None/empty


def test_build_llm_default_model(monkeypatch, captured):
    """Default model id is a real Cerebras model; env override wins."""
    monkeypatch.delenv("CEREBRAS_MODEL_ID", raising=False)
    monkeypatch.delenv("CEREBRAS_API_KEY", raising=False)
    app.build_llm()
    assert captured.get("model") == llm_mod.DEFAULT_MODEL_ID

    monkeypatch.setenv("CEREBRAS_MODEL_ID", "qwen-3.8-27b")
    app.build_llm()
    assert captured.get("model") == "qwen-3.8-27b"
