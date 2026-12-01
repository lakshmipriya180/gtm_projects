.PHONY: install dev-up dev-down migrate run-api run-dashboard sync-reddit weekly-report monthly-report weekly-report-email monthly-report-email lint format typecheck test check

install:
	uv sync --extra dev

dev-up:
	docker compose -f docker/docker-compose.yml up -d

dev-down:
	docker compose -f docker/docker-compose.yml down

migrate:
	uv run alembic -c src/database/alembic.ini upgrade head

run-api:
	uv run uvicorn src.api.main:app --reload --port 8000

run-dashboard:
	uv run streamlit run src/dashboard/app.py

sync-reddit:
	uv run python scripts/run_pipeline.py --connector reddit

weekly-report:
	uv run python scripts/generate_report.py --type weekly

monthly-report:
	uv run python scripts/generate_report.py --type monthly

weekly-report-email:
	uv run python scripts/generate_and_email_report.py --type weekly

monthly-report-email:
	uv run python scripts/generate_and_email_report.py --type monthly

lint:
	uv run ruff check src tests scripts

format:
	uv run black src tests scripts
	uv run ruff check --fix src tests scripts

typecheck:
	uv run mypy src

test:
	uv run pytest

check: lint typecheck test
