from src.agents.nodes.cleaning import clean_node


def test_clean_node_strips_extra_whitespace():
    result = clean_node({"raw_text": "  hello   world  \n\n\n\nnext paragraph  "})
    assert result["cleaned_text"] == "hello world\n\nnext paragraph"


def test_clean_node_replaces_urls():
    result = clean_node({"raw_text": "check this out https://example.com/thing?x=1 cool right"})
    assert "https://example.com" not in result["cleaned_text"]
    assert "[link]" in result["cleaned_text"]
