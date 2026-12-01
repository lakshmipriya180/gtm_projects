"""Apple App Store reviews — official App Store Connect API
(https://api.appstoreconnect.apple.com/v1/apps/{id}/customerReviews), JWT (ES256) auth. No
scraping, no third-party review-aggregation service. Requires a real App Store Connect API key
(Users and Access > Integrations > App Store Connect API in App Store Connect) — this connector
has nothing to pull until Ouralink's app is live on the App Store with an assigned Apple app ID.
"""

import time
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import httpx
import jwt

from src.core.logging import get_logger
from src.core.schemas import ConnectorType, RawItem
from src.ingestion.connectors.base import BaseConnector, register_connector

logger = get_logger(__name__)

_BASE_URL = "https://api.appstoreconnect.apple.com/v1"
_TOKEN_TTL_SECONDS = 19 * 60  # Apple caps tokens at 20 minutes


def _generate_token(key_id: str, issuer_id: str, private_key_path: str) -> str:
    private_key = Path(private_key_path).read_text()
    now = int(time.time())
    payload = {
        "iss": issuer_id,
        "iat": now,
        "exp": now + _TOKEN_TTL_SECONDS,
        "aud": "appstoreconnect-v1",
    }
    headers = {"kid": key_id, "typ": "JWT"}
    return jwt.encode(payload, private_key, algorithm="ES256", headers=headers)


@register_connector(ConnectorType.APP_STORE_REVIEWS)
class AppStoreReviewsConnector(BaseConnector):
    """config: {"app_id": "1234567890", "key_id": "...", "issuer_id": "...",
    "private_key_path": "/path/to/AuthKey_XXXX.p8", "limit": 200}. Cursor is the ISO timestamp
    of the newest review seen so far — reviews are fetched sorted by -createdDate and the walk
    stops once it reaches an already-seen review."""

    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]:
        app_id = self.config["app_id"]
        key_id = self.config["key_id"]
        issuer_id = self.config["issuer_id"]
        private_key_path = self.config["private_key_path"]
        limit = int(self.config.get("limit", 200))
        since = datetime.fromisoformat(cursor) if cursor else None
        max_seen_at = since

        token = _generate_token(key_id, issuer_id, private_key_path)
        headers = {"Authorization": f"Bearer {token}"}
        url: str | None = f"{_BASE_URL}/apps/{app_id}/customerReviews"
        params: dict[str, str | int] = {"sort": "-createdDate", "limit": min(limit, 200)}

        fetched = 0
        with httpx.Client(timeout=30.0, headers=headers) as client:
            while url and fetched < limit:
                response = client.get(url, params=params if fetched == 0 else None)
                response.raise_for_status()
                body = response.json()

                for review in body.get("data", []):
                    attrs = review["attributes"]
                    created_at = datetime.fromisoformat(attrs["createdDate"].replace("Z", "+00:00"))
                    if since and created_at <= since:
                        url = None  # reached already-seen reviews, stop paginating
                        break

                    if max_seen_at is None or created_at > max_seen_at:
                        max_seen_at = created_at

                    text = f"{attrs.get('title', '')}\n\n{attrs.get('body', '')}".strip()
                    if not text:
                        continue

                    yield RawItem(
                        source_id=self.source_id,
                        external_id=f"asr_{review['id']}",
                        raw_text=text,
                        author=attrs.get("reviewerNickname"),
                        posted_at=created_at,
                        metadata={
                            "rating": attrs.get("rating"),
                            "territory": attrs.get("territory"),
                        },
                    )
                    fetched += 1

                url = body.get("links", {}).get("next") if url else None

        self.next_cursor = max_seen_at.isoformat() if max_seen_at else None
