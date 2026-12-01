from src.ingestion.connectors.manual_import import ManualImportConnector


def test_manual_import_yields_entries():
    connector = ManualImportConnector(
        source_id="src-1",
        config={
            "platform": "quora",
            "entries": [
                {"text": "Pasted Quora answer text here.", "url": "https://quora.com/a/123"},
                {"text": "  "},  # blank, should be skipped
            ],
        },
    )
    items = list(connector.fetch())
    assert len(items) == 1
    assert items[0].external_id == "https://quora.com/a/123"
    assert items[0].metadata["platform"] == "quora"
    assert items[0].metadata["manually_entered"] is True


def test_manual_import_generates_id_when_no_url():
    connector = ManualImportConnector(
        source_id="src-1", config={"entries": [{"text": "No URL provided for this one."}]}
    )
    items = list(connector.fetch())
    assert len(items) == 1
    assert items[0].external_id  # a hash was generated
