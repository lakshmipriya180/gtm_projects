"""The single call surface for every LLM interaction in this repo.

No node, connector, or route should import `openai` or an OpenRouter SDK directly — go through
`complete()` / `acomplete()` here so provider/model is a config change (`LLM_MODEL` env var),
not a code change, and so retries/cost-logging/tracing live in one place.
"""

import json
from typing import Any

import litellm
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config.settings import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


def _configure_litellm() -> None:
    settings = get_settings()
    if settings.langsmith_tracing and settings.langsmith_api_key:
        litellm.success_callback = ["langsmith"]
        litellm.failure_callback = ["langsmith"]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=20))
def complete(
    prompt: str,
    *,
    system: str | None = None,
    model: str | None = None,
    temperature: float = 0.2,
    json_mode: bool = False,
) -> str:
    """Synchronous single-turn completion. Returns raw text."""
    _configure_litellm()
    settings = get_settings()
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    kwargs: dict[str, Any] = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = litellm.completion(
        model=model or settings.llm_model,
        messages=messages,
        temperature=temperature,
        timeout=60,
        **kwargs,
    )
    return response.choices[0].message.content or ""


async def acomplete(
    prompt: str,
    *,
    system: str | None = None,
    model: str | None = None,
    temperature: float = 0.2,
    json_mode: bool = False,
) -> str:
    """Async single-turn completion. Returns raw text."""
    _configure_litellm()
    settings = get_settings()
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    kwargs: dict[str, Any] = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = await litellm.acompletion(
        model=model or settings.llm_model,
        messages=messages,
        temperature=temperature,
        timeout=60,
        **kwargs,
    )
    return response.choices[0].message.content or ""


def complete_json(
    prompt: str, *, system: str | None = None, model: str | None = None
) -> dict[str, Any]:
    """Convenience wrapper: complete() in JSON mode, parsed. Raises json.JSONDecodeError on
    malformed output rather than silently swallowing it — callers should decide how to handle
    a bad LLM response, not have it hidden here."""
    raw = complete(prompt, system=system, model=model, temperature=0.0, json_mode=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.error("llm_json_decode_failed", raw_response=raw[:500])
        raise
