# Repository Structure

```
ouralink-parent-intelligence-platform/
├── src/
│   ├── agents/
│   │   ├── state.py            # LangGraph state TypedDicts (IngestionState, AnalyticsState, ChatState)
│   │   └── nodes/               # one module per analysis step, shared across graphs
│   ├── pipelines/                # the 4 LangGraph graphs — see docs/langgraph-workflow.md
│   ├── ingestion/
│   │   ├── connectors/            # BaseConnector + reddit/csv/transcript/manual_import
│   │   └── orchestrator.py        # sync_source(): dedupe, persist, invoke ingestion graph
│   ├── database/
│   │   ├── models.py               # SQLAlchemy 2.0 models — see docs/database-schema.md
│   │   ├── session.py               # engine/session factory, FastAPI get_db dependency
│   │   ├── alembic.ini               # Alembic config (script_location = migrations/)
│   │   └── migrations/versions/       # migration scripts
│   ├── embeddings/                     # EmbeddingStore interface + pgvector impl + embedder
│   ├── rag/                             # semantic search + Research Chat synthesis
│   ├── prompts/                          # prompt templates (.md, Jinja2-rendered)
│   ├── reports/                           # markdown formatting + HTML/PDF export
│   ├── analytics/                          # trend stats, opportunity scoring math
│   ├── api/
│   │   ├── main.py                          # FastAPI app, router registration
│   │   ├── deps.py                           # auth + rate-limit dependency composition
│   │   ├── rate_limit.py                      # DB-backed rate limiting
│   │   └── routers/                            # ingest, sync, search, chat, opportunities, reports, trends
│   ├── dashboard/
│   │   ├── app.py                               # Streamlit entrypoint / landing page
│   │   ├── api_client.py                         # thin HTTP client (dashboard → API only)
│   │   └── pages/                                 # Ingest, Search, Pain Points, Feature Requests,
│   │                                                #   Opportunities, Weekly Report, Chat
│   ├── core/                                       # llm_client, pii, security, logging, schemas, prompt_loader
│   └── config/settings.py                           # pydantic-settings, lazy-loaded
├── scripts/                                          # run_pipeline.py, generate_report.py, embedding_eval.py
├── tests/                                             # mirrors src/, see docs/testing-strategy.md
├── docker/                                             # Dockerfile, docker-compose.yml (postgres+pgvector)
├── docs/                                                # this directory
├── .github/workflows/ci.yml
├── pyproject.toml                                        # uv-managed deps, ruff/black/mypy/pytest config
├── Makefile
├── .env.example
└── CLAUDE.md
```

## Conventions

- Python 3.11+ (mypy/CI validated against 3.12), `uv` for dependency management.
- SQLAlchemy 2.0 declarative style (`Mapped[...]`, `mapped_column`).
- Pydantic v2 for all API/pipeline data contracts (`src/core/schemas.py`).
- Prompt templates live as `.md` files, not inlined strings — see `src/prompts/`.
- Every module that persists text redacts PII first; there is no code path that writes raw
  feedback text to the database — see `docs/security.md`.
