"""RSS/Atom feed connector — blogs, Medium (append `/feed` to a profile/publication URL),
forums, and any other publicly syndicated source. feedparser handles both RSS and Atom, no
authentication required. Fully live and automated.
"""

import calendar
import re
from collections.abc import Iterator
from datetime import UTC, datetime

import feedparser

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)

_TAG_RE = re.compile(r"<[^>]+>")


def _strip_html(value: str) -> str:
    return _TAG_RE.sub(" ", value).strip()


@register_connector(ConnectorType.RSS)
class RSSConnector(BaseConnector):
    """config: {"feed_url": "https://example.com/feed", "limit": 50}. Cursor is the Unix
    timestamp of the newest entry seen so far."""

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        feed_url = self.config["feed_url"]
        limit = int(self.config.get("limit", 50))
        since_ts = float(cursor) if cursor else 0.0
        max_seen_ts = since_ts

        parsed = feedparser.parse(feed_url)
        if parsed.bozo and not parsed.entries:
            raise ValueError(f"Could not parse feed at {feed_url!r}: {parsed.bozo_exception}")

        for entry in parsed.entries[:limit]:
            published_struct = entry.get("published_parsed") or entry.get("updated_parsed")
            published_ts = calendar.timegm(published_struct) if published_struct else None

            if published_ts is not None and published_ts <= since_ts:
                continue
            if published_ts is not None:
                max_seen_ts = max(max_seen_ts, published_ts)

            content_list = entry.get("content")
            raw_body = (
                content_list[0].get("value")
                if content_list
                else entry.get("summary") or entry.get("description") or ""
            )
            body = _strip_html(raw_body)
            title = entry.get("title", "")
            text = f"{title}\n\n{body}".strip()
            if not text:
                continue

            external_id = entry.get("id") or entry.get("link") or f"{feed_url}#{title}"

            yield RawItem(
                source_id=self.source_id,
                external_id=str(external_id),
                raw_text=text,
                author=entry.get("author"),
                url=entry.get("link"),
                posted_at=datetime.fromtimestamp(published_ts, tz=UTC) if published_ts else None,
                metadata={"feed_url": feed_url, "feed_title": parsed.feed.get("title")},
            )

        self.next_cursor = str(max_seen_ts)
