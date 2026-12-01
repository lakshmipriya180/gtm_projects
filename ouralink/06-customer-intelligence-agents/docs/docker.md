# Docker

## Local development: `docker/docker-compose.yml`

Runs one service — `postgres` (`pgvector/pgvector:pg16`), exposed on host port `5433` (not the
default `5432`, to avoid clashing with any other local Postgres). Named volume
`pip_postgres_data` persists data across restarts; `make dev-down` stops the container without
losing data, delete the volume manually (`docker volume rm ...`) to fully reset.

The API and dashboard run directly via `uv run uvicorn`/`uv run streamlit` in local dev — no
container needed for those until deploying.

## Production image: `docker/Dockerfile`

Single image, multi-purpose via `CMD` override:

- Default `CMD` runs the FastAPI app: `uvicorn src.api.main:app --host 0.0.0.0 --port ${PORT}`.
- The Streamlit dashboard deploys from the same image with `CMD` overridden — see
  `docs/deployment-guide.md`.

Key properties:
- `python:3.11-slim` base, `uv` for dependency install (`uv pip install --system --no-cache .`).
- Runs as a non-root `appuser`, not root.
- Binds to `0.0.0.0` on `$PORT` (Railway injects this) — **never** a hardcoded port. This
  mirrors a real prior incident on the existing Ouralink Node services: hardcoding the port or
  manually setting `PORT` in Railway variables caused 502s from a `targetPort` mismatch.

## Building locally

```bash
docker build -f docker/Dockerfile -t ouralink-pip .
docker run -p 8000:8000 --env-file .env -e PORT=8000 ouralink-pip
```
