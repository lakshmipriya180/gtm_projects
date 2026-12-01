# Agent Specs

Every "agent" from the original spec, mapped to what's actually implemented and where.

| Agent | Status | Implementation |
|---|---|---|
| Source Discovery Agent | Simplified | `CONNECTOR_REGISTRY` (`src/ingestion/connectors/base.py`) + configured `Source` rows — lists what's available/configured rather than autonomously discovering new sources on the web. Autonomous discovery is unscoped speculation at this stage. |
| Connector Agent | Real | `src/ingestion/orchestrator.py::sync_source` — dedupe, persist, invoke ingestion graph, record `IngestionRun`. |
| Ingestion Agent | Real | `src/ingestion/orchestrator.py` + `src/pipelines/ingestion_graph.py`. |
| Cleaning Agent | Real, deterministic | `src/agents/nodes/cleaning.py` — whitespace/URL normalization, no LLM call. |
| PII Redaction Agent | Real, deterministic | `src/agents/nodes/pii_redaction.py` wraps `src/core/pii.py` — regex-based, golden-tested (`tests/core/test_pii.py`), no LLM call in the hot path. |
| Topic Classifier | Real | `src/agents/nodes/topic_classifier.py`, prompt: `src/prompts/topic_classifier.md`. |
| Pain Point Extractor | Real | `src/agents/nodes/pain_point_extractor.py`, prompt: `src/prompts/pain_point_extractor.md`. |
| JTBD Agent | Real | `src/agents/nodes/jtbd.py`, prompt: `src/prompts/jtbd.md`. |
| Emotion Analyzer | Real | `src/agents/nodes/emotion_analyzer.py`, prompt: `src/prompts/emotion_analyzer.md`. |
| Feature Request Extractor | Real | `src/agents/nodes/feature_request_extractor.py`, prompt: `src/prompts/feature_request_extractor.md`. |
| Competitor Intelligence Agent | Real | `src/agents/nodes/competitor_intelligence.py`, prompt: `src/prompts/competitor_intelligence.md`. |
| Trend Detection Agent | Real, deterministic | `src/agents/nodes/trend_detection.py` → `src/analytics/trends.py` — pandas aggregation comparing current vs. prior window, no LLM call. |
| Opportunity Scoring Agent | Real | `src/agents/nodes/opportunity_scoring.py` → `src/analytics/scoring.py` — LLM synthesizes title/summary/per-dimension scores (prompt: `src/prompts/opportunity_scoring.md`), then a deterministic weighted formula computes `total_score` so ranking isn't purely at the LLM's discretion. |
| Executive Summary Agent | Real | `src/agents/nodes/executive_summary.py`, prompt: `src/prompts/executive_summary.md`. |
| Research Chat Agent (RAG) | Real | `src/agents/nodes/research_chat.py` → `src/rag/chat.py` + `src/rag/search.py`, prompt: `src/prompts/research_chat.md`. |
| Weekly Report Agent | Real | `src/pipelines/reporting_graph.py` with `report_type="weekly"` → `src/reports/generator.py`. |
| Monthly Strategy Agent | Real, shares the weekly pipeline | Same graph, `report_type="monthly"`, 30-day window. A structurally distinct pipeline wasn't warranted at MVP scale — see `docs/adr/0002-four-graph-topology.md`. |

## Node I/O contract pattern

Every LLM-based node follows the same shape:
1. Render a prompt template from `src/prompts/*.md` via `src/core/prompt_loader.py`.
2. Call `src/core/llm_client.py::complete_json` (or `complete` for free-text output like the
   executive summary).
3. Validate/coerce the response into the matching `src/core/schemas.py` Pydantic model.
4. On any failure (malformed JSON, API error), log and return an empty result — see
   `docs/langgraph-workflow.md`'s Failure Handling section.

## Adding a new agent node

1. Add a prompt template to `src/prompts/`.
2. Add a node function to `src/agents/nodes/` following the pattern above.
3. Wire it into the relevant graph in `src/pipelines/`.
4. Add the field it produces to the relevant `TypedDict` in `src/agents/state.py`.
5. If it should persist, add the DB write to the graph's runner function (e.g.
   `run_ingestion_graph`) and a migration if a new table is needed.
