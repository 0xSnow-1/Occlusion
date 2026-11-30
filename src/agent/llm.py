"""Single LLM provider boundary: Cerebras via the OpenAI-compatible API.

One factory builds every chat model the product and evals use, so the
provider, base URL, model id, and key handling live in one place. The key is
read from `CEREBRAS_API_KEY`, never hardcoded, never logged; a missing key
does not crash construction (generation fails closed at the graph instead).
"""

from __future__ import annotations

import os

from langchain_openai import ChatOpenAI

CEREBRAS_BASE_URL = "https://api.cerebras.ai/v1"
DEFAULT_MODEL_ID = "gpt-oss-120b"

__all__ = [
    "CEREBRAS_BASE_URL",
    "DEFAULT_MODEL_ID",
    "build_llm",
]


def build_llm(
    *,
    model_id: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    temperature: float = 0.0,
) -> ChatOpenAI:
    """Build a Cerebras chat model (OpenAI-compatible) at temperature 0.

    Resolution order for each field: explicit argument, environment
    (`CEREBRAS_MODEL_ID` / `CEREBRAS_API_KEY` / `CEREBRAS_BASE_URL`), then
    the Cerebras defaults.
    """
    return ChatOpenAI(
        model=model_id or os.getenv("CEREBRAS_MODEL_ID") or DEFAULT_MODEL_ID,
        api_key=(
            api_key
            if api_key is not None
            else os.getenv("CEREBRAS_API_KEY")
        )
        or "not-set",
        base_url=base_url or os.getenv("CEREBRAS_BASE_URL") or CEREBRAS_BASE_URL,
        temperature=temperature,
    )
