"""Importing this package registers every implemented connector against CONNECTOR_REGISTRY.
Add new connector modules here as they're implemented — see docs/connectors.md."""

from src.ingestion.connectors import (  # noqa: F401
    app_store_reviews,
    csv_import,
    google_play_reviews,
    hacker_news,
    manual_import,
    reddit,
    rss,
    transcript,
)
from src.ingestion.connectors.base import CONNECTOR_REGISTRY, BaseConnector, get_connector

__all__ = ["BaseConnector", "CONNECTOR_REGISTRY", "get_connector"]
