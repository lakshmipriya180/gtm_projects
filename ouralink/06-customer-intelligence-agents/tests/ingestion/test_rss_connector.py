"""feedparser accepts raw feed content directly (not just a URL), so this test feeds it a real
in-memory RSS document rather than mocking HTTP — deterministic and network-free. The connector
was also verified against a real live feed (news.ycombinator.com/rss) during development."""

from src.ingestion.connectors.rss import RSSConnector

_FEED_XML = """<?xml version="1.0"?>
<rss version="2.0">
<channel>
<title>Example Parenting Blog</title>
<item>
<title>Why bedtime routines fall apart</title>
<link>https://example.com/posts/bedtime</link>
<guid>https://example.com/posts/bedtime</guid>
<description>&lt;p&gt;Parents keep telling us the same thing about bedtime chaos.&lt;/p&gt;</description>
<pubDate>Mon, 01 Jul 2026 10:00:00 GMT</pubDate>
<author>jane@example.com</author>
</item>
<item>
<title>Older post</title>
<link>https://example.com/posts/old</link>
<guid>https://example.com/posts/old</guid>
<description>An older post that should be excluded by the cursor.</description>
<pubDate>Mon, 01 Jun 2026 10:00:00 GMT</pubDate>
</item>
</channel>
</rss>
"""


def test_rss_connector_parses_entries():
    connector = RSSConnector(source_id="src-1", config={"feed_url": _FEED_XML, "limit": 10})
    items = list(connector.fetch())

    assert len(items) == 2
    assert items[0].external_id == "https://example.com/posts/bedtime"
    assert "bedtime chaos" in items[0].raw_text
    assert "<p>" not in items[0].raw_text  # HTML stripped
    assert items[0].url == "https://example.com/posts/bedtime"


def test_rss_connector_respects_cursor():
    # Cursor set to just after the older post's timestamp — only the newer post should return.
    connector = RSSConnector(source_id="src-1", config={"feed_url": _FEED_XML, "limit": 10})
    all_items = list(connector.fetch())
    cursor = str(
        min(item.posted_at.timestamp() for item in all_items if item.posted_at is not None) + 1
    )

    connector2 = RSSConnector(source_id="src-1", config={"feed_url": _FEED_XML, "limit": 10})
    filtered = list(connector2.fetch(cursor=cursor))
    assert len(filtered) == 1
    assert filtered[0].external_id == "https://example.com/posts/bedtime"
