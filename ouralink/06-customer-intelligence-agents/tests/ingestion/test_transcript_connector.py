from src.ingestion.connectors.transcript import TranscriptConnector


def test_transcript_connector_chunks_paragraphs(tmp_path):
    txt_path = tmp_path / "interview.txt"
    txt_path.write_text(
        "This is the first paragraph of the interview and it has enough characters to count.\n\n"
        "This is the second paragraph, also long enough to pass the minimum chunk threshold.\n\n"
        "short\n\n"
        "This is the third and final paragraph, again well above the minimum character count."
    )
    connector = TranscriptConnector(
        source_id="src-1", config={"file_path": str(txt_path), "participant": "P1"}
    )
    items = list(connector.fetch())
    assert len(items) == 3  # "short" is filtered out for being under the min chunk length
    assert all(item.author == "P1" for item in items)
    assert items[0].metadata["chunk_index"] == 0


def test_transcript_connector_rejects_unsupported_extension(tmp_path):
    bad_path = tmp_path / "notes.xyz"
    bad_path.write_text("whatever")
    connector = TranscriptConnector(source_id="src-1", config={"file_path": str(bad_path)})
    try:
        list(connector.fetch())
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
