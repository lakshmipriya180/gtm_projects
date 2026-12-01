# Security

## PII handling

- `src/core/pii.py::redact` is the gate. Regex-based (email, phone, SSN, credit card, IP
  address, credential-bearing URLs), deterministic, golden-tested
  (`tests/core/test_pii.py`) — no LLM call in the hot path, no non-determinism.
- Runs as the second node of the ingestion graph (`src/agents/nodes/pii_redaction.py`), right
  after cleaning, before any LLM-based extraction node sees the text.
- `normalized_items.redacted_text` is the **only** text field embedded, searched, chatted over,
  or shown in the dashboard. `raw_items` has no long-lived raw-text column at all — raw payloads
  live only in memory for the duration of one ingestion-graph run.
- `audit_log.pii_categories_redacted` records *what category* was found (e.g. `["email",
  "phone"]`), never the matched value — that's the compliance trail without re-creating the
  privacy problem it's meant to document.
- Regex-based redaction catches structured PII (emails, phone numbers, SSNs, credit cards) but
  not free-text names — NER-based name redaction is a documented future enhancement, not built
  here. Don't treat `redacted_text` as PII-free for names; treat it as PII-free for the
  structured categories the golden test covers.

## Secrets

- `.env` only, gitignored (`.env.example` is the template, never contains real values).
- `ANTHROPIC_API_KEY`/`OPENAI_API_KEY`/etc. resolved lazily via `src/config/settings.py`
  (`get_settings()`, `@lru_cache`) — never at import time, so a missing key doesn't crash the
  process at startup, only when an LLM call is actually attempted.
- `API_AUTH_TOKEN` compared with `hmac.compare_digest` (`src/core/security.py`), never `==`.

## API auth

Single shared bearer token (`src/api/deps.py::authenticated`), appropriate for an internal tool
with a handful of trusted users. **Upgrade path**: swap `require_api_token` for per-user
JWT/Supabase auth (`admin.auth.getUser`-style validation, matching the existing Ouralink API
convention) once this platform has more than a few internal users, or once it's exposed beyond
the local network.

## Rate limiting

DB-backed (`src/api/rate_limit.py`, `rate_limit_log` table), sliding 60-second window, 60
requests/window per client IP, **fails open** on a DB error — a rate-limiter outage shouldn't
take the whole API down. Matches the existing Ouralink API convention.

## Database

- RLS is not yet configured (local Postgres has no multi-tenant concern at MVP scale). If/when
  this platform moves to a shared Supabase project, follow the existing convention: RLS split
  into explicit `FOR SELECT`/`FOR INSERT` policies, never `FOR ALL`.
- Service-role-equivalent access (the app's DB user) is isolated to `src/database/session.py` —
  no route or connector opens its own connection.
- Migrations only via Alembic — no hand-edited schema in any environment.

## Infra isolation

This platform is a separate repo/deployment from the main Ouralink family app
(`ouralink_2`/`Ouralink/`), deliberately — customer-research data (Reddit posts, feedback,
transcripts) is a different data domain from family/child data, and mixing them in one Supabase
project would blur two different privacy postures. See
`docs/adr/0003-local-postgres-deferred-supabase.md`.

## Docker

Non-root user (`docker/Dockerfile`), binds to `$PORT` on `0.0.0.0` (never a hardcoded port —
this is the exact class of bug that caused prior 502s on Railway for the Node services), lazy
SDK client init throughout.
