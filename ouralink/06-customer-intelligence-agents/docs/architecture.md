# Architecture

## What this is

The Ouralink Parent Intelligence Platform ingests customer feedback from multiple sources,
runs it through an AI analysis pipeline, and surfaces prioritized, evidence-backed product
intelligence via an API and a dashboard. It is an internal tool, not a customer-facing product.

## System diagram (textual)

```
 Connectors (Reddit, CSV, Transcript, Manual)
        │  BaseConnector.fetch() → RawItem
        ▼
 Ingestion orchestrator (src/ingestion/orchestrator.py)
        │  dedupe, persist RawItem, invoke ingestion graph per item
        ▼
 Ingestion Graph (src/pipelines/ingestion_graph.py)
   Clean → PII Redact → Topic → Pain Point → Feature Request → Emotion → JTBD → Competitor
        │  persist NormalizedItem + extracted signals + embedding (pgvector)
        ▼
 Postgres + pgvector  ◄────────────┐
        │                          │
        ▼                          │
 Analytics Graph (scheduled)  ─────┘   Chat Graph (synchronous, per query)
   Trend Detection → Opportunity        Retrieve (pgvector) → Synthesize (LiteLLM)
   Scoring → Executive Summary
        │
        ▼
 Reporting Graph → Report (markdown, exported to HTML/PDF on demand)
        │
        ▼
 FastAPI (src/api) ──── Streamlit Dashboard (src/dashboard, talks only to the API)
```

## Layers and ownership

| Layer | Owns | Location |
|---|---|---|
| Connectors | Pulling/accepting raw feedback from a source | `src/ingestion/connectors/` |
| Orchestrator | Dedup, persistence, triggering the ingestion graph | `src/ingestion/orchestrator.py` |
| Agent nodes | Individual analysis steps (cleaning, PII, extraction) | `src/agents/nodes/` |
| Pipelines | LangGraph graphs wiring nodes together | `src/pipelines/` |
| Database | Schema, migrations, session management | `src/database/` |
| Embeddings | Vector generation + storage interface | `src/embeddings/` |
| RAG | Semantic search + chat synthesis | `src/rag/` |
| Analytics | Trend stats, opportunity scoring math | `src/analytics/` |
| Reports | Markdown formatting, HTML/PDF export | `src/reports/` |
| API | HTTP surface, auth, rate limiting | `src/api/` |
| Dashboard | Internal UI, talks only to the API | `src/dashboard/` |

## Why this shape

- **Four LangGraph graphs, not one.** Per-item enrichment (ingestion) and cross-item synthesis
  (analytics/reporting) have different triggers, cadences, and retry semantics — see
  `docs/langgraph-workflow.md` and `docs/adr/0002-four-graph-topology.md`.
- **pgvector, not a separate vector DB.** One Postgres instance for MVP — see
  `docs/adr/0001-pgvector-over-chroma.md`.
- **LiteLLM as the only LLM call surface.** Model/provider is a config change — see
  `src/core/llm_client.py` and `docs/adr/0004-litellm-single-call-surface.md`.
- **Connectors are intentionally few.** Only Reddit, CSV, transcript, and manual-paste import
  are implemented; everything else is a documented extension point, not a stub — see
  `docs/connectors.md` and `docs/roadmap.md`.

## What is NOT built yet

App reviews, surveys, support tickets, CRM, analytics platforms, Slack/Notion/Linear/GitHub
Issues, and the rest of the long tail from the original wishlist. See `docs/roadmap.md` for the
phased plan and `docs/connectors.md` for how to add one when it's time.
