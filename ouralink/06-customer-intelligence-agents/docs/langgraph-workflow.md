# LangGraph Workflow

Four separate graphs, sharing node code from `src/agents/nodes/`. See
`docs/adr/0002-four-graph-topology.md` for why this isn't one monolithic graph.

## 1. Ingestion Graph — `src/pipelines/ingestion_graph.py`

Triggered once per new `RawItem` by `src/ingestion/orchestrator.py::sync_source`.

```
START → clean → pii_redact → topic_classifier → pain_point_extractor
      → feature_request_extractor → emotion_analyzer → jtbd
      → competitor_intelligence → END
```

Nodes run sequentially (not fanned out in parallel) — simpler to reason about and debug at MVP
ingestion volume. If/when volume grows, the independent LLM-call nodes (topic classifier
through competitor intelligence — everything after PII redaction) could run as parallel
branches with a `LastValue`/list reducer on `IngestionState`, since none of them depend on each
other's output, only on `redacted_text`.

`run_ingestion_graph(db, raw_item_id, raw_item)` invokes the compiled graph, then persists:
`NormalizedItem`, `ItemTopic`/`Topic`, `ItemPainPoint`/`PainPoint`, `ItemFeatureRequest`/
`FeatureRequest`, `Emotion`, `JTBDStatement`, `CompetitorMention`, an `AuditLog` row if any PII
was redacted, and an embedding via `EmbeddingStore.upsert`.

## 2. Analytics Graph — `src/pipelines/analytics_graph.py`

Scheduled batch run (see `docs/deployment-guide.md` for the Railway cron trigger).

```
START → trend_detection → opportunity_scoring → executive_summary → END
```

`trend_detection` and `opportunity_scoring` need a DB session; it's bound via `functools.partial`
when the graph is built per invocation (`_build_graph(db)`), not carried in the LangGraph state —
state stays JSON-serializable, the DB handle doesn't need to be.

## 3. Reporting Graph — `src/pipelines/reporting_graph.py`

```
START → run_analytics (invokes the Analytics Graph) → format_and_persist → END
```

Weekly and monthly reports share this graph, parametrized by `report_type` (7-day vs. 30-day
window). A distinct "Monthly Strategy" pipeline isn't warranted at MVP scale — see
`src/reports/generator.py` for the formatting logic both share.

## 4. Chat Graph — `src/pipelines/chat_graph.py`

Synchronous, one graph build + invoke per user question (via `POST /chat`).

```
START → research_chat (retrieve via pgvector, synthesize via LiteLLM) → END
```

Kept as a graph (not a plain function call) for consistency with the other three and so a
future query-rewriting or multi-hop-retrieval node can be inserted without changing the caller.

## State shapes

`src/agents/state.py` — `IngestionState`, `AnalyticsState`, `ChatState`, all `TypedDict`s (not
Pydantic models — that's what LangGraph's `StateGraph` expects for partial-update merging
between nodes).

## Failure handling

Every LLM-based node (`src/agents/nodes/{topic_classifier,pain_point_extractor,...}.py`) catches
its own exceptions and defaults to an empty result rather than raising — a malformed LLM
response or transient API error shouldn't kill the whole pipeline for one item. Failures are
logged (`structlog`) but not silently ignored.
