"""CSV/Excel import connector. Handles ad-hoc customer-feedback exports (support tickets,
survey dumps, review exports) uploaded via the API — see src/api/routers/ingest.py.
"""

import hashlib
from collections.abc import Iterator
from datetime import UTC

import pandas as pd

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)


@register_connector(ConnectorType.CSV)
class CSVConnector(BaseConnector):
    """config: {"file_path": "...", "text_column": "feedback", "id_column": "id" (optional,
    falls back to row hash), "author_column": "email" (optional), "date_column": "created_at"
    (optional)}. Every row becomes one RawItem; `fetch` is one-shot (a CSV upload isn't an
    ongoing stream) so cursor is unused."""

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        file_path = self.config["file_path"]
        text_column = self.config["text_column"]
        id_column = self.config.get("id_column")
        author_column = self.config.get("author_column")
        date_column = self.config.get("date_column")

        read_fn = pd.read_excel if file_path.lower().endswith((".xlsx", ".xls")) else pd.read_csv
        df = read_fn(file_path)

        if text_column not in df.columns:
            raise ValueError(
                f"CSV missing configured text_column {text_column!r}. Found: {list(df.columns)}"
            )

        for idx, row in df.iterrows():
            if pd.isna(row[text_column]):
                continue
            text = str(row[text_column]).strip()
            if not text:
                continue

            if id_column and id_column in df.columns and pd.notna(row[id_column]):
                external_id = str(row[id_column])
            else:
                external_id = hashlib.sha256(f"{file_path}:{idx}:{text}".encode()).hexdigest()[:32]

            posted_at = None
            if date_column and date_column in df.columns and pd.notna(row[date_column]):
                try:
                    posted_at = pd.to_datetime(row[date_column]).to_pydatetime()
                    if posted_at.tzinfo is None:
                        posted_at = posted_at.replace(tzinfo=UTC)
                except (ValueError, TypeError):
                    logger.warning("csv_connector_bad_date", value=str(row[date_column]))

            author = None
            if author_column and author_column in df.columns and pd.notna(row[author_column]):
                author = str(row[author_column])

            yield RawItem(
                source_id=self.source_id,
                external_id=external_id,
                raw_text=text,
                author=author,
                posted_at=posted_at,
                metadata={"row_index": int(idx), "file_path": file_path},
            )

        self.next_cursor = None
