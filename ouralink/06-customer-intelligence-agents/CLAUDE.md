# CLAUDE.md

Internal codename: **Parent Intelligence Platform** (Ouralink's product/customer intelligence system).
Originally a private internal repo; this is a portfolio copy.

## What this is

Ingests customer feedback from multiple sources, runs it through an AI pipeline (PII redaction,
embeddings, topic/pain-point/feature-request/emotion/JTBD extraction, opportunity scoring), and
surfaces it via a FastAPI backend + Streamlit dashboard so Ouralink can make evidence-based
product decisions. Full design in `docs/architecture.md`.

## Commands

```bash
make install        # uv sync --extra dev
make dev-up          # docker compose: postgres+pgvector
make migrate         # alembic upgrade head
make run-api         # uvicorn src.api.main:app --reload
make run-dashboard   # streamlit run src/dashboard/app.py
make sync-reddit     # trigger the Reddit connector once (real data, configure subreddits first)
make weekly-report    # generate a weekly report from whatever has actually been ingested
make weekly-report-email  # generate + email it (needs SMTP_* + REPORT_RECIPIENT_EMAIL in .env)
make check            # lint + typecheck + test
```

No seed/demo data: the platform only ever holds what's actually been ingested through a real
connector (Reddit sync, or a CSV/transcript/manual-paste upload via the dashboard's Ingest page
or the `/ingest/*` API routes). `tests/fixtures/sample_feedback.csv` exists solely as a pytest
fixture for the CSV connector's unit tests — never load it into the running database.

## Architecture (see docs/ for full detail)

- **4 LangGraph graphs**, not one monolith: `src/pipelines/ingestion_graph.py` (per-item),
  `analytics_graph.py` (scheduled batch), `reporting_graph.py` (weekly/monthly), `chat_graph.py`
  (synchronous RAG). All share node logic from `src/agents/nodes/`.
- **Connectors**: `src/ingestion/connectors/base.py` defines `BaseConnector` + `CONNECTOR_REGISTRY`.
  Reddit, Hacker News, RSS, CSV, transcript, manual-paste, Apple App Store reviews, and Google
  Play reviews are wired up for real — see `docs/connectors.md` for the authoring guide before
  adding a new one. Do not add empty stub connector files; a connector should be added when
  it's actually being implemented.
- **Report delivery**: `src/reports/emailer.py` (SMTP) + `scripts/generate_and_email_report.py`
  is what a Railway cron job calls for unattended weekly/monthly email delivery — see
  `docs/deployment-guide.md`. Claude Code's own `CronCreate` scheduling cannot do this reliably
  (session-scoped, caps out at 7 days); don't rely on it for anything meant to run indefinitely.
- **LLM calls**: always through `src/core/llm_client.py` (LiteLLM). Never call the OpenAI/OpenRouter
  SDKs directly elsewhere — model/provider is a config change (`LLM_MODEL` env var), not a code change.
- **Vectors**: pgvector on the same Postgres instance as the relational data (no separate
  ChromaDB/FAISS service). `src/embeddings/store.py` defines the swappable interface.
- **Dashboard**: Streamlit talks only to the FastAPI layer, never directly to the database.

## Non-negotiable rules

1. **PII**: `normalized_items.redacted_text` is the only text field queried/embedded downstream.
   Raw text is never the default hot column — see `src/core/pii.py` and `docs/security.md`.
   `audit_log.pii_categories_redacted` records *what category* was redacted, never the raw value.
2. **Secrets**: `.env` only, never committed. `API_AUTH_TOKEN` compared with a constant-time
   comparison (`src/core/security.py`), not `==`.
3. **Compliance**: Quora and Facebook groups have no automated connector — no public API for Quora,
   and scraping breaches ToS. They're `manual_import` sources only. See `docs/connectors.md`.
4. **Database migrations**: schema changes go through Alembic (`src/database/migrations/`), never
   hand-edited in production.

## Conventions

- Python 3.11+, `uv` for dependency management, `ruff` + `black` for formatting/linting, `mypy` for types.
- SQLAlchemy 2.0 style models (`src/database/models.py`), Pydantic v2 schemas (`src/core/schemas.py`).
- Prompt templates live in `src/prompts/*.md` (Jinja2-rendered), not inlined in Python — keeps them
  reviewable/versionable independent of code.
- Tests mirror `src/` structure under `tests/`.

## Roadmap

Phase 0-1.5 (done): scaffold, full analysis pipeline, API + dashboard, and 8 real connectors
(Reddit, Hacker News, RSS, CSV, transcript, manual-paste, Apple App Store, Google Play) —
live-verified end to end against real Postgres+pgvector and real external sources.
Phases 2+ (documented, not built): surveys, support tickets, CRM, analytics platforms,
Slack/Notion/Linear, Product Hunt, and the rest of the long tail. See `docs/roadmap.md`.
