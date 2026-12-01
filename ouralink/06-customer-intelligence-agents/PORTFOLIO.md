# 06 · Customer intelligence agents

A multi-agent system that turns raw customer feedback into evidence-backed product decisions. It feeds the "feedback loop" part of the GTM engine: what people say → recurring pain points → scored opportunities → roadmap.

- **Ingestion:** 8 real connectors (Reddit, Hacker News, RSS, CSV, transcripts, manual paste, Apple App Store, Google Play), each behind one `BaseConnector` interface.
- **Four LangGraph graphs:**
  - **Per-item ingestion:** PII redaction, cleaning, embeddings, then topic, pain-point, feature-request, emotion and JTBD extraction.
  - **Batch analytics:** trends and opportunity scoring.
  - **Weekly reporting.**
  - **RAG chat over the evidence.**
- **13 agent nodes** in [`src/agents/nodes`](src/agents/nodes), with prompts kept as reviewable templates in [`src/prompts`](src/prompts).
- **Privacy by design:** only redacted text is embedded or queried downstream, and the audit log records which category was redacted, never the value.
- **Model-agnostic:** every LLM call goes through LiteLLM, so changing provider is a config change.
- **Stack:** Python 3.11, FastAPI, Streamlit, Postgres + pgvector, Alembic, pytest, GitHub Actions.

Start with [`docs/architecture.md`](docs/architecture.md).

## Walkthrough and screenshots

- [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md): a 2½-minute walkthrough script with timings, on-screen actions and a shot list.
- [`scripts/capture_screenshots.mjs`](scripts/capture_screenshots.mjs): captures all seven dashboard pages into `docs/screenshots/` once the app is running locally with real ingested data. The screenshots will be added here after that run. None are mocked.
