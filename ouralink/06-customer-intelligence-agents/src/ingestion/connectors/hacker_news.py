"""Hacker News connector — Algolia's public HN Search API (hn.algolia.com), no authentication
required. Fully live, automated, no manual paste — searches stories and comments by keyword.
"""

import html
from collections.abc import Iterator
from datetime import UTC, datetime

import httpx

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)

_SEARCH_URL = "https://hn.algolia.com/api/v1/search_by_date"


@register_connector(ConnectorType.HACKER_NEWS)
class HackerNewsConnector(BaseConnector):
    """config: {"query": "family calendar app", "tags": "story" | "comment" | "(story,comment)",
    "limit": 100}. Cursor is the Unix timestamp of the newest item seen so far — the next run
    only fetches items created after it (`numericFilters=created_at_i>cursor`)."""

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        query = self.config.get("query", "")
        tags = self.config.get("tags", "(story,comment)")
        limit = int(self.config.get("limit", 100))
        since_ts = int(cursor) if cursor else 0
        max_seen_ts = since_ts

        params = {
            "query": query,
            "tags": tags,
            "hitsPerPage": min(limit, 1000),
        }
        if since_ts:
            params["numericFilters"] = f"created_at_i>{since_ts}"

        with httpx.Client(timeout=30.0) as client:
            response = client.get(_SEARCH_URL, params=params)
            response.raise_for_status()
            hits = response.json().get("hits", [])

        for hit in hits:
            text = hit.get("story_text") or hit.get("comment_text") or hit.get("title") or ""
            text = html.unescape(text)
            if not text.strip():
                continue

            created_at_i = hit.get("created_at_i", 0)
            max_seen_ts = max(max_seen_ts, created_at_i)

            object_id = hit.get("objectID")
            title = html.unescape(hit.get("title") or "")
            full_text = f"{title}\n\n{text}".strip() if title and title != text else text

            yield RawItem(
                source_id=self.source_id,
                external_id=f"hn_{object_id}",
                raw_text=full_text,
                author=hit.get("author"),
                url=hit.get("url") or f"https://news.ycombinator.com/item?id={object_id}",
                posted_at=datetime.fromtimestamp(created_at_i, tz=UTC) if created_at_i else None,
                metadata={
                    "points": hit.get("points"),
                    "num_comments": hit.get("num_comments"),
                    "tags": hit.get("_tags", []),
                },
            )

        self.next_cursor = str(max_seen_ts)
