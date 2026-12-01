# Database Schema

Postgres + pgvector. Models: `src/database/models.py`. Migrations: `src/database/migrations/versions/`.

## Entity overview

```
sources ──< ingestion_runs
   │
   └──< raw_items ──1:1── normalized_items ──< embeddings
                               │  ├──< item_topics >── topics
                               │  ├──< item_pain_points >── pain_points
                               │  ├──< item_feature_requests >── feature_requests
                               │  ├──< emotions
                               │  ├──< jtbd_statements
                               │  └──< competitor_mentions

opportunities   (independent — references normalized_items via evidence_item_ids JSON, not FK)
reports         (independent — generated output)
audit_log       (independent — compliance trail)
rate_limit_log  (independent — API rate limiting)
```

## Tables

- **`sources`** — one row per configured feedback source. `connector_type` selects the
  `BaseConnector` subclass (`src/ingestion/connectors/base.py`). `config` is JSONB — adding a
  new connector needs a row here + code, not a migration.
- **`ingestion_runs`** — one row per sync attempt. `cursor` makes connector syncs resumable;
  `status`/`error` make failures observable without grepping logs.
- **`raw_items`** — dedup ledger only. **Deliberately has no long-lived raw-text column** — raw
  payloads are processed in-memory by the ingestion graph and only the PII-redacted result is
  persisted. `dedupe_hash` + the `(source_id, external_id)` unique constraint prevent
  re-ingesting the same item.
- **`normalized_items`** — `redacted_text` is the only text field embedded, searched, or shown
  anywhere downstream. `cleaned_text` exists for internal QA of the cleaning step only.
  `pii_categories_redacted` records which categories were found (never the raw values).
- **`embeddings`** — separate table (not a column on `normalized_items`), keyed by
  `(item_id, embedding_type)`, so multiple embedding granularities can coexist later without a
  schema change. `vector` is a pgvector column, dimension from `settings.embedding_dim`.
- **`topics` / `item_topics`**, **`pain_points` / `item_pain_points`**,
  **`feature_requests` / `item_feature_requests`** — label tables + join tables. Labels are
  deduplicated by exact string match (see `docs/adr` note on clustering) — an LLM-extracted
  label like "Calendar Sync Friction" gets its own row the first time it's seen, then reused.
- **`emotions`**, **`jtbd_statements`**, **`competitor_mentions`** — one row per signal per item,
  no separate label table (these aren't clustered/counted the same way pain points and feature
  requests are).
- **`opportunities`** — `scores` is JSONB holding the 12 scoring dimensions from
  `src/core/schemas.py::OpportunityScores`, kept flexible because the rubric will change before
  this schema should. `total_score` is the deterministic weighted composite from
  `src/analytics/scoring.py::compute_total_score`.
- **`reports`** — one row per generated weekly/monthly report, `content_md` is canonical;
  HTML/PDF are generated on demand from it (`src/reports/exporters.py`), never stored.
- **`audit_log`** — compliance evidence. `pii_categories_redacted` records *what category* was
  redacted, never the raw value.
- **`rate_limit_log`** — sliding-window rate limiting ledger, matches the existing Ouralink API
  convention (fail-open on DB error).

## Migrations

Alembic, config at `src/database/alembic.ini` (note: `script_location` points at
`migrations/`, run from `src/database/` context — the Makefile/CI always invoke it with
`-c src/database/alembic.ini` from the repo root). `0001_initial_schema.py` creates the
`vector` extension and every table above. New schema changes always go through a new Alembic
revision — never hand-edit the production schema.
