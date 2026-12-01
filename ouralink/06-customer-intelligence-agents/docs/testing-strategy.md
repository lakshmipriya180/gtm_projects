# Testing Strategy

## What's automated (`uv run pytest`)

Runs without any external dependency — no Docker, no LLM API key — so it's fast and safe for
every contributor and every CI run:

- **PII redaction golden tests** (`tests/core/test_pii.py`) — the most important test in the
  repo. If these need loosening to pass, that's a regression signal, not a test problem.
- **Security** (`tests/core/test_security.py`) — constant-time comparison, token validation.
- **Opportunity scoring math** (`tests/analytics/test_scoring.py`) — the deterministic weighted
  formula, independent of any LLM call.
- **Connector parsing** (`tests/ingestion/test_*_connector.py`) — CSV/transcript/manual-import
  `fetch()` behavior against fixture files, pure I/O, no DB.
- **Cleaning node** (`tests/agents/test_cleaning.py`) — pure text transformation.
- **API auth** (`tests/api/test_auth.py`, `test_health.py`) — every protected route 401s
  without a token; auth is checked before any DB access, so this needs no Postgres either.

## What's DB-gated (skips locally without Postgres, runs for real in CI)

`tests/conftest.py::db_session` attempts a real connection to `DATABASE_URL` and
`pytest.skip()`s the test if none is reachable, rather than mocking the database. One example:
`tests/ingestion/test_orchestrator_integration.py` — runs the real ingestion graph against a
throwaway temp CSV and asserts PII was actually redacted in the persisted row. This is a
one-off test fixture, not sample/demo data loaded into any running instance of the platform.

`.github/workflows/ci.yml` runs a `pgvector/pgvector:pg16` service container, so these tests
execute for real on every PR — this repo has no reachable Postgres in every dev sandbox, but CI
always does.

## What's explicitly NOT automated, and why

- **LLM-based extraction quality** (topic classifier, pain point extractor, JTBD, etc.) — these
  call a real LLM via LiteLLM. Automating them in CI would require a paid API key as a CI
  secret and would make CI flaky/slow/costly for what's fundamentally a prompt-quality question,
  not a code-correctness one. Extraction nodes fail closed (empty results) without a key, so
  the pipeline plumbing is still exercised by the DB-gated integration test above — just not
  the extraction quality itself.
- **Full end-to-end ingestion → dashboard** — verify manually: `make dev-up && make migrate &&
  make run-api && make run-dashboard`, then ingest something real via the Ingest page and watch
  it show up in Search/Pain Points/Opportunities.
- **Reddit connector against the live API** — needs real Reddit app credentials; not something
  to run unattended in CI.

## Adding tests for a new connector or agent node

Follow the existing pattern: pure-function/pure-I/O tests with no DB or LLM dependency where
possible (most connector `fetch()` logic and every deterministic node like cleaning/PII
qualifies); reserve the `db_session` fixture for genuinely DB-dependent behavior.
