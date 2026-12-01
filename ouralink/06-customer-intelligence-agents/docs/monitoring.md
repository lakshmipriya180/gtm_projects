# Monitoring & Observability

## What's wired up now

- **Structured logging** — `structlog` (`src/core/logging.py`), JSON-rendered, configured once
  at process start (`configure_logging()`). Every agent node and connector logs key events
  (`item_ingested`, `pii_redaction`, connector failures, LLM call failures) with structured
  fields, not string interpolation — greppable/parseable in any log aggregator.
- **LangSmith tracing** — `src/core/llm_client.py` registers LangSmith as a LiteLLM
  success/failure callback when `LANGSMITH_TRACING=true` and `LANGSMITH_API_KEY` is set. Off by
  default (adds latency + a dependency on an external service) — turn on for debugging
  extraction quality or cost issues.
- **Ingestion observability** — the `ingestion_runs` table (`status`, `items_ingested`,
  `error`, `started_at`/`finished_at`) is queryable directly for "did the last Reddit sync
  work?" without needing a separate dashboard.

## What's documented but not yet instrumented

- **OpenTelemetry** — no tracing spans across the FastAPI → LangGraph → LiteLLM call chain yet.
  When needed: instrument `src/api/main.py` with the standard FastAPI OTel middleware, and wrap
  graph invocations in spans inside `src/pipelines/`.
- **Prometheus + Grafana** — no metrics endpoint yet. When needed: add a `/metrics` route
  (`prometheus-fastapi-instrumentator` or similar) exposing request counts/latencies, plus
  custom counters for ingestion volume, extraction failures, and LLM cost per run.
- **Cost tracking** — LiteLLM's response includes token usage; not yet aggregated anywhere. The
  existing Ouralink infra has a cost-monitoring pattern (`ai_cost_by_household`/
  `ai_cost_this_month` views in `ouralink_2`'s Supabase project) — a similar
  `ingestion_runs`-keyed cost table would be the natural analog here.

## Alerting

None configured yet — this is a low-traffic internal tool. The first alert worth adding, once
deployed, is probably "Reddit sync `IngestionRun.status = 'failed'` more than N times in a row"
or "weekly report failed to generate."
