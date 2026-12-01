#!/usr/bin/env python
"""Syncs every configured, active source that needs no runtime-provided credentials —
Hacker News and RSS today. This is what the daily GitHub Actions workflow
(.github/workflows/daily-sync.yml) calls; Reddit/App Store/Play Store sources are skipped here
since they need credentials not every environment running this script has, and a missing-config
failure on one of those shouldn't block syncing the sources that do work.

Continues past a single source's failure — one broken feed shouldn't stop the rest from
syncing. Each failure is still recorded on that source's IngestionRun (see
src/ingestion/orchestrator.py), so it's visible without stopping the batch.
"""

from src.core.logging import configure_logging, get_logger
from src.database.models import Source
from src.database.session import get_session_factory
from src.ingestion.orchestrator import sync_source

configure_logging()
logger = get_logger(__name__)

_NO_CREDENTIALS_NEEDED = ("hacker_news", "rss")


def main() -> None:
    db = get_session_factory()()
    try:
        sources = (
            db.query(Source)
            .filter(Source.connector_type.in_(_NO_CREDENTIALS_NEEDED), Source.status == "active")
            .all()
        )
        if not sources:
            print(
                "No active hacker_news/rss sources configured yet — "
                "run scripts/configure_sources.py first, or add sources via the dashboard."
            )
            return

        total_ingested = 0
        for source in sources:
            try:
                run = sync_source(db, source)
                print(
                    f"{source.name} ({source.connector_type}): {run.items_ingested} item(s), {run.status}"
                )
                total_ingested += run.items_ingested
            except Exception as exc:  # noqa: BLE001 — logged + recorded on the run, keep going
                logger.error("source_sync_failed_in_batch", source_name=source.name, error=str(exc))
                print(f"{source.name} ({source.connector_type}): FAILED — {exc}")

        print(f"\nTotal: {total_ingested} item(s) ingested across {len(sources)} source(s).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
