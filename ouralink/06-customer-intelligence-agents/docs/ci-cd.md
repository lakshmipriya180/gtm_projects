# CI/CD

`.github/workflows/ci.yml` — runs on every push to `main` and every PR.

## Pipeline

1. Checkout, install `uv`, `uv sync --extra dev`.
2. `ruff check` — lint.
3. `black --check` — format check.
4. `mypy src` — type check.
5. `alembic upgrade head` against a `pgvector/pgvector:pg16` service container.
6. `pytest --cov=src --cov-report=term-missing` — the automated suite, including the DB-gated
   tests, which run for real here (see `docs/testing-strategy.md`).

## Why a Postgres service container

Every dev sandbox may not have Docker available for local Postgres, so `tests/conftest.py`
skips DB-dependent tests locally when it can't connect. CI always provisions Postgres via the
GitHub Actions `services:` block, so those tests still run somewhere on every PR — CI is the
source of truth for "does this actually work against a real database," not any individual
contributor's machine.

## What CI does not do

- No LLM API calls (no API key is provided as a CI secret) — see `docs/testing-strategy.md` for
  why extraction-quality testing is deliberately manual, not automated.
- No deployment step yet — see `docs/deployment-guide.md` for the Railway target once this
  platform is ready to deploy. When that's wired up, add a `deploy` job gated on `main` pushes
  that only runs after `check` passes.
- No Docker image build/push yet — Railway builds the image itself from `docker/Dockerfile` on
  deploy; a standalone `docker build` CI step can be added when there's a registry to push to.

## Local equivalent

`make check` runs lint + typecheck + test locally (test step will skip DB-gated tests if you
don't have `make dev-up` running).
