# ADR 0004: LiteLLM as the single LLM call surface

## Status
Accepted

## Context
The original spec listed OpenAI, OpenRouter, and (implicitly, via Ouralink's existing
conventions) Anthropic as LLM providers, plus LiteLLM as an abstraction layer. Using all three
SDKs directly in different parts of the codebase would mean provider/model choice is scattered
across many files, and cross-cutting concerns (retries, cost logging, tracing) would need to be
implemented per-SDK.

## Decision
Every LLM call in this repo goes through `src/core/llm_client.py` (`complete`, `acomplete`,
`complete_json`), which wraps `litellm.completion`/`acompletion`. No module imports `openai` or
an OpenRouter SDK directly. Model/provider selection is one config value:
`LLM_MODEL=openai/gpt-4o-mini`, `LLM_MODEL=openrouter/anthropic/claude-3-7-sonnet`, etc. —
OpenRouter is just another LiteLLM provider prefix, not a parallel integration path.

Retries (`tenacity`, exponential backoff), LangSmith tracing (opt-in via
`LANGSMITH_TRACING=true`), and future cost logging all live in this one module.

## Consequences
- Swapping models or providers is a `.env` change, not a code change, across every agent node.
- Adding retry/tracing/cost-logging behavior touches one file, not seventeen agent nodes.
- API keys for every provider (`OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`)
  are resolved lazily via `src/config/settings.py`, consistent with the existing
  "never crash at import time on a missing key" convention.
