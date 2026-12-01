"""Unit tests mock the HTTP layer for deterministic, network-free CI runs — the connector was
also verified against the real Algolia API during development (see docs/connectors.md); that
live check isn't re-encoded here to avoid making CI depend on a third party's uptime."""

import httpx
from src.ingestion.connectors.hacker_news import HackerNewsConnector

_FIXTURE_RESPONSE = {
    "hits": [
        {
            "objectID": "111",
            "title": "Show HN: A calendar app for co-parents",
            "story_text": "We built this because shared custody scheduling is a nightmare.",
            "author": "alice",
            "url": "https://example.com/show-hn",
            "created_at_i": 1_700_000_100,
            "points": 42,
            "num_comments": 5,
            "_tags": ["story"],
        },
        {
            "objectID": "222",
            "comment_text": "Bedtime routines &amp; sleep schedules are the real pain point.",
            "author": "bob",
            "created_at_i": 1_700_000_050,
            "_tags": ["comment"],
        },
    ]
}


def test_hacker_news_connector_parses_hits(monkeypatch):
    def fake_get(self, url, params=None):
        request = httpx.Request("GET", url)
        return httpx.Response(200, json=_FIXTURE_RESPONSE, request=request)

    monkeypatch.setattr(httpx.Client, "get", fake_get)

    connector = HackerNewsConnector(source_id="src-1", config={"query": "calendar", "limit": 10})
    items = list(connector.fetch())

    assert len(items) == 2
    assert items[0].external_id == "hn_111"
    assert "co-parents" in items[0].raw_text
    assert items[1].raw_text == "Bedtime routines & sleep schedules are the real pain point."
    assert connector.next_cursor == "1700000100"


def test_hacker_news_connector_respects_cursor(monkeypatch):
    def fake_get(self, url, params=None):
        assert "numericFilters" in params
        request = httpx.Request("GET", url)
        return httpx.Response(200, json={"hits": []}, request=request)

    monkeypatch.setattr(httpx.Client, "get", fake_get)

    connector = HackerNewsConnector(source_id="src-1", config={"query": "x"})
    items = list(connector.fetch(cursor="1700000000"))
    assert items == []
    assert connector.next_cursor == "1700000000"
