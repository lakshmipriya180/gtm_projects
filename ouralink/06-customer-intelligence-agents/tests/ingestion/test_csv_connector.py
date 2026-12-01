from pathlib import Path

from src.ingestion.connectors.csv_import import CSVConnector

FIXTURE = str(Path(__file__).resolve().parent.parent / "fixtures" / "sample_feedback.csv")


def test_csv_connector_yields_one_item_per_row():
    connector = CSVConnector(
        source_id="src-1",
        config={
            "file_path": FIXTURE,
            "text_column": "feedback",
            "id_column": "id",
            "author_column": "email",
        },
    )
    items = list(connector.fetch())
    assert len(items) == 6
    assert items[0].external_id == "1"
    assert "meal planning" in items[0].raw_text
    assert items[0].author == "parent1@example.com"


def test_csv_connector_raises_on_missing_text_column():
    connector = CSVConnector(
        source_id="src-1", config={"file_path": FIXTURE, "text_column": "nope"}
    )
    try:
        list(connector.fetch())
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "nope" in str(exc)


def test_csv_connector_skips_empty_rows(tmp_path):
    csv_path = tmp_path / "empty_rows.csv"
    csv_path.write_text("id,feedback\n1,hello world this is feedback\n2,\n")
    connector = CSVConnector(
        source_id="src-1",
        config={"file_path": str(csv_path), "text_column": "feedback", "id_column": "id"},
    )
    items = list(connector.fetch())
    assert len(items) == 1
