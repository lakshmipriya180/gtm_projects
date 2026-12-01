"""Manual-paste import. For sources with no compliant automated API — Quora (no public API,
scraping breaches ToS) and consent-gated Facebook groups are the two called out in the original
spec. A human copies the relevant post/answer text and pastes it in; nothing is scraped.
See docs/connectors.md for the compliance reasoning.
"""

import hashlib
from collections.abc import Iterator
from datetime import datetime

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)


@register_connector(ConnectorType.MANUAL_IMPORT)
class ManualImportConnector(BaseConnector):
    """config: {"entries": [{"text": "...", "url": "...", "author": "...",
    "posted_at": "2026-01-01T00:00:00Z"}, ...], "platform": "quora"}."""

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        entries: list[dict] = self.config.get("entries", [])
        platform = self.config.get("platform", "manual")

        for i, entry in enumerate(entries):
            text = str(entry.get("text", "")).strip()
            if not text:
                continue

            posted_at = None
            if entry.get("posted_at"):
                try:
                    posted_at = datetime.fromisoformat(entry["posted_at"])
                except ValueError:
                    logger.warning("manual_import_bad_date", value=entry.get("posted_at"))

            external_id = (
                str(entry.get("url"))
                if entry.get("url")
                else hashlib.sha256(f"{self.source_id}:{i}:{text}".encode()).hexdigest()[:32]
            )

            yield RawItem(
                source_id=self.source_id,
                external_id=external_id,
                raw_text=text,
                author=entry.get("author"),
                url=entry.get("url"),
                posted_at=posted_at,
                metadata={"platform": platform, "manually_entered": True},
            )

        self.next_cursor = None
