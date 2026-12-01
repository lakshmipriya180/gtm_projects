"""Integration test: exercises the real ingestion graph end-to-end against a live Postgres
(skipped locally without one — see tests/conftest.py; runs for real in CI against the
pgvector service container). Uses a throwaway temp file as connector input, not sample/demo
data loaded into any running platform instance.

LLM-based extraction nodes (topics, pain points, etc.) fail closed to empty results without a
real LLM API key configured — this test only asserts what's guaranteed regardless of LLM
availability: the item is stored with PII redacted. See docs/testing-strategy.md.
"""

from src.database.models import NormalizedItem, RawItem, Source
from src.ingestion.orchestrator import sync_source


def test_csv_ingestion_persists_redacted_item(db_session, tmp_path):
    csv_path = tmp_path / "integration_test.csv"
    csv_path.write_text(
        "id,feedback\n"
        '1,"Contact me at test.integration@example.com about the calendar sync bug."\n'
    )

    source = Source(
        connector_type="csv",
        name="integration_test_source",
        config={"file_path": str(csv_path), "text_column": "feedback", "id_column": "id"},
    )
    db_session.add(source)
    db_session.flush()

    run = sync_source(db_session, source)

    assert run.status == "success"
    assert run.items_ingested == 1

    raw_item = db_session.query(RawItem).filter_by(source_id=source.id).one()
    normalized = db_session.query(NormalizedItem).filter_by(raw_item_id=raw_item.id).one()

    assert "test.integration@example.com" not in normalized.redacted_text
    assert "email" in normalized.pii_categories_redacted
