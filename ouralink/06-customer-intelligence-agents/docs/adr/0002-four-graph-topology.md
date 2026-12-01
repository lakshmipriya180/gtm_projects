# ADR 0002: Four separate LangGraph graphs, not one monolith

## Status
Accepted

## Context
The original spec listed ~17 distinct "agents" spanning per-item enrichment (cleaning through
competitor intelligence), cross-item synthesis (trend detection, opportunity scoring, executive
summary), report generation (weekly/monthly), and interactive Q&A (research chat). These have
fundamentally different triggers, cadences, and retry/idempotency needs.

## Decision
Four graphs, sharing node code from `src/agents/nodes/`:

1. **Ingestion Graph** — per-item, event-triggered (a new `RawItem` arrives).
2. **Analytics Graph** — scheduled batch, operates over a time window across all items.
3. **Reporting Graph** — scheduled, consumes the Analytics Graph's output, formats + persists.
4. **Chat Graph** — synchronous, per user query.

Weekly and monthly reports share the Reporting Graph (parametrized by window), rather than
being a fifth graph — the original spec's "Monthly Strategy Agent" is not structurally distinct
from the "Weekly Report Agent" at this scale.

## Consequences
- Re-running analytics doesn't require re-ingesting anything, and vice versa.
- Each graph's failure mode is independent — a bad LLM response in one ingestion item doesn't
  affect the analytics batch or an in-flight chat query.
- Slightly more orchestration code than one graph would need, but each graph stays small and
  legible (`src/pipelines/*.py` are each under ~60 lines).
- If a genuinely distinct monthly-strategy process emerges later (different inputs, not just a
  longer window), split it into its own graph then — this ADR doesn't preclude that.
