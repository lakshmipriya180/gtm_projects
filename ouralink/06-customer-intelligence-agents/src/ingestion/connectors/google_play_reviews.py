"""Google Play reviews — official Android Publisher API v3
(https://developers.google.com/android-publisher/api-ref/rest/v3/reviews), OAuth service
account auth. No scraping. Requires a real Google Play Console service account with access to
Ouralink's app listing — this connector has nothing to pull until the app is published.
"""

from collections.abc import Iterator
from datetime import UTC, datetime

from google.oauth2 import service_account
from googleapiclient.discovery import build

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)

_SCOPES = ["https://www.googleapis.com/auth/androidpublisher"]


@register_connector(ConnectorType.GOOGLE_PLAY_REVIEWS)
class GooglePlayReviewsConnector(BaseConnector):
    """config: {"package_name": "com.ouralink.app", "service_account_json_path": "...",
    "limit": 100}. Cursor is the Unix timestamp (seconds) of the newest review comment seen so
    far — the Play API doesn't support server-side date filtering, so this connector fetches
    up to `limit` most-recent reviews per run and filters client-side."""

    def _service(self):
        credentials = service_account.Credentials.from_service_account_file(
            self.config["service_account_json_path"], scopes=_SCOPES
        )
        return build("androidpublisher", "v3", credentials=credentials, cache_discovery=False)

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        package_name = self.config["package_name"]
        limit = int(self.config.get("limit", 100))
        since_ts = int(cursor) if cursor else 0
        max_seen_ts = since_ts

        service = self._service()
        fetched = 0
        page_token = None

        while fetched < limit:
            request = service.reviews().list(
                packageName=package_name,
                maxResults=min(100, limit - fetched),
                token=page_token,
            )
            response = request.execute()

            for review in response.get("reviews", []):
                comments = review.get("comments", [])
                if not comments:
                    continue
                user_comment = comments[0].get("userComment", {})
                text = user_comment.get("text", "").strip()
                if not text:
                    continue

                last_modified_seconds = int(user_comment.get("lastModified", {}).get("seconds", 0))
                if last_modified_seconds <= since_ts:
                    continue
                max_seen_ts = max(max_seen_ts, last_modified_seconds)

                yield RawItem(
                    source_id=self.source_id,
                    external_id=f"gpr_{review['reviewId']}",
                    raw_text=text,
                    author=review.get("authorName"),
                    posted_at=(
                        datetime.fromtimestamp(last_modified_seconds, tz=UTC)
                        if last_modified_seconds
                        else None
                    ),
                    metadata={
                        "star_rating": user_comment.get("starRating"),
                        "reviewer_language": user_comment.get("reviewerLanguage"),
                        "app_version_name": user_comment.get("appVersionName"),
                    },
                )
                fetched += 1

            page_token = response.get("tokenPagination", {}).get("nextPageToken")
            if not page_token:
                break

        self.next_cursor = str(max_seen_ts)
