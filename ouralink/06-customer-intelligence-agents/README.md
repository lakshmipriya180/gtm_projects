# Ouralink Parent Intelligence Platform

Internal, private product/customer-intelligence system for Ouralink. Turns raw customer feedback
(Reddit threads, CSV exports, interview transcripts — more sources on the roadmap) into
prioritized, evidence-backed product decisions: top pain points, feature requests, emerging
trends, and a scored opportunity backlog, searchable and chattable via RAG.

Portfolio copy of a private internal project, published by its author. Credentials and project IDs removed.

## Quickstart

```bash
cp .env.example .env               # fill in at least OPENAI_API_KEY (or another LiteLLM provider)
make install
make dev-up                        # starts local Postgres + pgvector via Docker Compose
make migrate
make run-api                       # FastAPI on :8000
make run-dashboard                 # Streamlit on :8501, in a second terminal
```

There is no seed/demo data — the platform only ever holds what you actually ingest. Open
http://localhost:8501 → **Ingest** and either upload a real CSV of feedback, upload a real
interview transcript, paste a real Quora/forum excerpt, or sync a real subreddit. Once something
has been ingested, **Search**, **Pain Points**, **Feature Requests**, **Opportunities**, and
**Chat** will reflect it. `tests/fixtures/sample_feedback.csv` exists only as a pytest fixture for
the connector test suite — it is never loaded into the running platform.

## Docs

Full architecture, database schema, LangGraph workflow, agent specs, connector authoring guide,
API design, security model, deployment guide, testing strategy, and phased roadmap live in
[`docs/`](docs/architecture.md). Start there for anything beyond a quickstart.

## Status

MVP: Reddit, CSV, and manual transcript/paste connectors are live. Everything else in the original
wishlist (app reviews, surveys, support tickets, CRM, analytics platforms, Slack/Notion/Linear,
and 20+ more) is designed and documented in [`docs/roadmap.md`](docs/roadmap.md) but not yet built.
