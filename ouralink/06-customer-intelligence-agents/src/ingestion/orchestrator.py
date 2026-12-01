"""The 'Connector Agent' from the spec: orchestrates a sync run for one Source — instantiate
the registered connector, fetch new RawItems, dedupe, persist, hand each new item to the
ingestion graph, and record an IngestionRun for resumability/observability.
"""

import hashlib
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.database.models import IngestionRun, Source
from src.database.models import RawItem as RawItemModel
from src.ingestion.connectors import get_connector
from src.pipelines.ingestion_graph import run_ingestion_graph

logger = get_logger(__name__)


def _dedupe_hash(raw_item: RawItem) -> str:
    return hashlib.sha256(f"{raw_item.source_id}:{raw_item.external_id}".encode()).hexdigest()


def get_or_create_source(
    db: Session, connector_type: ConnectorType, name: str, config: dict
) -> Source:
    """Shared by every API sync/ingest route — reuse an existing named Source (merging in any
    updated config) or create one."""
    source = db.query(Source).filter_by(name=name, connector_type=connector_type.value).first()
    if source:
        source.config = {**source.config, **config}
    else:
        source = Source(connector_type=connector_type.value, name=name, config=config)
        db.add(source)
    db.flush()
    return source


def sync_source(db: Session, source: Source) -> IngestionRun:
    connector = get_connector(ConnectorType(source.connector_type), source.id, source.config)
    run = IngestionRun(
        source_id=source.id,
        status="running",
        cursor=source.last_synced_at and str(source.last_synced_at),
    )
    db.add(run)
    db.flush()

    items_ingested = 0
    try:
        for raw_item in connector.fetch(cursor=source.config.get("_cursor")):
            dedupe_hash = _dedupe_hash(raw_item)
            exists = (
                db.query(RawItemModel)
                .filter_by(source_id=source.id, external_id=raw_item.external_id)
                .first()
            )
            if exists:
                continue

            raw_item_row = RawItemModel(
                source_id=source.id,
                external_id=raw_item.external_id,
                dedupe_hash=dedupe_hash,
                url=raw_item.url,
            )
            db.add(raw_item_row)
            db.flush()

            run_ingestion_graph(db, raw_item_row.id, raw_item)
            items_ingested += 1

        run.status = "success"
        run.items_ingested = items_ingested
        if connector.next_cursor is not None:
            source.config = {**source.config, "_cursor": connector.next_cursor}
        source.last_synced_at = datetime.now(UTC)
    except Exception as exc:  # noqa: BLE001 — recorded on the run row, then re-raised
        run.status = "failed"
        run.error = str(exc)[:2000]
        logger.error("source_sync_failed", source_id=source.id, error=str(exc))
        raise
    finally:
        run.finished_at = datetime.now(UTC)
        db.commit()

    return run
