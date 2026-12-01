#!/usr/bin/env python
"""One-time (but safe to re-run — idempotent via get_or_create_source) setup: registers real
Source rows so the daily sync / weekly report have something to work with from day one.

Run this once against a fresh database (e.g. the new Neon project):
    DATABASE_URL=<neon connection string> uv run python scripts/configure_sources.py

Registers Hacker News searches directly relevant to Ouralink's domain — verified live during
development to surface genuinely relevant results (ChoresMates, Carpooly, Homeschool.fit, etc.
all came from these kinds of queries). Add RSS feeds of your own choosing later via the
dashboard's Ingest page (point it at the same DATABASE_URL) — not guessed here, since picking a
"good" blog isn't something to do without knowing which ones you actually want tracked.

Each query is a single short phrase, not several joined with "OR" — Algolia's HN search
(hn.algolia.com) has no boolean OR operator; a literal "OR" is just another required word, so a
combined query like "X OR Y OR Z" matches nothing. Register each concept as its own source
instead — verified live to return real hits before being added here.
"""

from src.core.schemas import ConnectorType
from src.database.session import get_session_factory
from src.ingestion.orchestrator import get_or_create_source

_HACKER_NEWS_SOURCES = [
    ("hn_family_calendar_app", "family calendar app"),
    ("hn_co_parenting", "co-parenting"),
    ("hn_chore_tracking_app", "chore tracking app"),
    ("hn_parenting_app", "parenting app"),
]


def main() -> None:
    db = get_session_factory()()
    try:
        for name, query in _HACKER_NEWS_SOURCES:
            source = get_or_create_source(
                db,
                ConnectorType.HACKER_NEWS,
                name,
                {"query": query, "tags": "(story,comment)", "limit": 50},
            )
            print(f"Configured: {source.name} (query: {query!r})")
        db.commit()
    finally:
        db.close()

    print("\nDone. Run scripts/sync_all_sources.py (or wait for the daily workflow) to pull data.")


if __name__ == "__main__":
    main()
