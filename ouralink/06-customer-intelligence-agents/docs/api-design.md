# API Design

FastAPI app: `src/api/main.py`. Interactive docs at `/docs` once running.

## Auth & rate limiting

Every route except `/health` requires `Authorization: Bearer <API_AUTH_TOKEN>`
(`src/core/security.py::require_api_token`, constant-time comparison) and passes through
DB-backed rate limiting (`src/api/rate_limit.py`, fail-open on DB error, 60 req/60s per client
IP by default). Both are composed into one dependency: `src/api/deps.py::authenticated`.

This is a single shared token for an internal tool with a handful of users. See
`docs/security.md` for when/how to upgrade to per-user JWT auth.

## Routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Unauthenticated liveness check |
| POST | `/ingest/csv` | Multipart CSV/Excel upload → CSV connector → ingestion graph |
| POST | `/ingest/transcript` | Multipart file upload → transcript connector → ingestion graph |
| POST | `/ingest/manual` | JSON body of pasted entries → manual-import connector (Quora, etc.) |
| POST | `/sync/reddit` | JSON body (subreddits, query, limit) → Reddit connector sync |
| POST | `/sync/hacker-news` | JSON body (query, tags, limit) → Hacker News sync, no credentials needed |
| POST | `/sync/rss` | JSON body (source_name, feed_url, limit) → RSS/blog feed sync, no credentials needed |
| POST | `/sync/app-store-reviews` | JSON body (app_id, key_id, issuer_id, private_key_path) → Apple App Store reviews sync |
| POST | `/sync/google-play-reviews` | JSON body (package_name, service_account_json_path) → Google Play reviews sync |
| GET | `/search?q=&top_k=` | Semantic search over the knowledge base |
| POST | `/chat` | Research Chat — question in, cited answer out |
| GET | `/opportunities?limit=` | Ranked opportunity backlog |
| POST | `/opportunities/rescore?window_days=` | Re-cluster and re-score recent evidence |
| GET | `/trends?window_days=&category=` | Trend counts (pain_point / feature_request / topic) |
| GET | `/reports/{type}/latest?format=` | Latest weekly/monthly report — markdown (default), html, or pdf |
| POST | `/reports/generate?report_type=` | Run the reporting graph now |

## Request/response contracts

Defined in `src/core/schemas.py` (Pydantic v2) and per-router `BaseModel`s
(`RedditSyncRequest`, `ManualImportRequest`). File-upload endpoints use FastAPI `Form`/`File`
parameters, not JSON bodies (multipart is the natural fit for uploads).

## Error handling

- `400` — bad connector config (e.g. missing CSV text column).
- `401` — missing/invalid bearer token.
- `404` — no report generated yet for the requested type.
- `429` — rate limit exceeded.
- `502` — upstream connector failure (e.g. Reddit API error) surfaced explicitly rather than a
  generic 500, so it's clear the platform itself didn't fail.

## Why the dashboard never queries the DB directly

Streamlit talks only to this API (`src/dashboard/api_client.py`) — keeps auth, validation, and
rate limiting in exactly one place. See `docs/dashboard.md`.
