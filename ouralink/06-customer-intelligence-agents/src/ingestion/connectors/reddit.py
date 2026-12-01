"""Reddit connector (PRAW). Public, read-only API access — compliant with Reddit's API terms
when using an authenticated app with a descriptive user agent (see docs/connectors.md).
"""

from collections.abc import Iterator
from datetime import UTC, datetime

import praw

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)


@register_connector(ConnectorType.REDDIT)
class RedditConnector(BaseConnector):
    """config: {"subreddits": ["Parenting", ...], "query": "optional keyword search",
    "limit": 100, "reddit_client_id": "...", "reddit_client_secret": "...", "user_agent": "..."}
    Falls back to env-configured app credentials (REDDIT_CLIENT_ID/SECRET) when the source
    config doesn't override them.
    """

    def _client(self) -> praw.Reddit:
        from src.config.settings import get_settings

        settings = get_settings()
        return praw.Reddit(
            client_id=self.config.get("reddit_client_id") or settings.reddit_client_id,
            client_secret=self.config.get("reddit_client_secret") or settings.reddit_client_secret,
            user_agent=self.config.get("user_agent") or settings.reddit_user_agent,
        )

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        subreddits: list[str] = self.config.get("subreddits", [])
        if not subreddits:
            logger.warning("reddit_connector_no_subreddits_configured", source_id=self.source_id)
            return

        query = self.config.get("query")
        limit = int(self.config.get("limit", 100))
        since_ts = float(cursor) if cursor else 0.0
        max_seen_ts = since_ts

        reddit = self._client()
        for subreddit_name in subreddits:
            subreddit = reddit.subreddit(subreddit_name)
            submissions = (
                subreddit.search(query, sort="new", limit=limit)
                if query
                else subreddit.new(limit=limit)
            )
            for submission in submissions:
                if submission.created_utc <= since_ts:
                    continue
                max_seen_ts = max(max_seen_ts, submission.created_utc)
                body = submission.selftext or ""
                text = f"{submission.title}\n\n{body}".strip()
                yield RawItem(
                    source_id=self.source_id,
                    external_id=f"t3_{submission.id}",
                    raw_text=text,
                    author=str(submission.author) if submission.author else None,
                    url=f"https://reddit.com{submission.permalink}",
                    posted_at=datetime.fromtimestamp(submission.created_utc, tz=UTC),
                    metadata={
                        "subreddit": subreddit_name,
                        "score": submission.score,
                        "num_comments": submission.num_comments,
                    },
                )

        self.next_cursor = str(max_seen_ts)
