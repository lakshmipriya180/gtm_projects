"""Manual transcript import: interview transcripts, research notes — .txt/.md/.docx/.pdf.
Splits into paragraph-level chunks (rather than one RawItem per whole document) so pain-point
and feature-request extraction downstream has enough granularity to attribute a quote to a
specific moment in the transcript, not "somewhere in a 5,000-word document."
"""

import hashlib
from collections.abc import Iterator
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)

_MIN_CHUNK_CHARS = 40


def _extract_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix in (".txt", ".md"):
        return file_path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".docx":
        doc = DocxDocument(str(file_path))
        return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if suffix == ".pdf":
        reader = PdfReader(str(file_path))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    raise ValueError(f"Unsupported transcript file type: {suffix}")


def _chunk_paragraphs(text: str) -> list[str]:
    raw_chunks = [c.strip() for c in text.split("\n\n")]
    return [c for c in raw_chunks if len(c) >= _MIN_CHUNK_CHARS]


@register_connector(ConnectorType.TRANSCRIPT)
class TranscriptConnector(BaseConnector):
    """config: {"file_path": "...", "participant": "optional label", "interview_date": "..."}."""

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        file_path = Path(self.config["file_path"])
        text = _extract_text(file_path)
        chunks = _chunk_paragraphs(text)

        if not chunks:
            logger.warning("transcript_connector_no_content", file_path=str(file_path))
            return

        for i, chunk in enumerate(chunks):
            external_id = hashlib.sha256(f"{file_path}:{i}".encode()).hexdigest()[:32]
            yield RawItem(
                source_id=self.source_id,
                external_id=external_id,
                raw_text=chunk,
                author=self.config.get("participant"),
                metadata={
                    "file_path": str(file_path),
                    "chunk_index": i,
                    "interview_date": self.config.get("interview_date"),
                },
            )

        self.next_cursor = None
