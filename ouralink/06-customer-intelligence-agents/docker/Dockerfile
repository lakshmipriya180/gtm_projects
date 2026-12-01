# Single image, used for both the API and the dashboard via CMD override — see docs/docker.md.
FROM python:3.11-slim AS base

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml ./
COPY src ./src
COPY scripts ./scripts

RUN uv pip install --system --no-cache .

RUN useradd --create-home --shell /bin/bash appuser
USER appuser

# Railway injects $PORT; bind to 0.0.0.0 always (see feedback_railway_docker memory — never
# hardcode a port or EXPOSE a fixed one as the source of truth).
ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "uvicorn src.api.main:app --host 0.0.0.0 --port ${PORT}"]
