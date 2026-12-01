from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.api.deps import authenticated, get_db_session
from src.core.schemas import ConnectorType
from src.database.models import Source
from src.ingestion.orchestrator import get_or_create_source, sync_source

router = APIRouter(prefix="/sync", tags=["sync"])


def _run_sync(db: Session, source: Source) -> dict:
    try:
        run = sync_source(db, source)
    except (
        Exception
    ) as exc:  # noqa: BLE001 — connector/API errors surfaced as 502, not a generic 500
        raise HTTPException(status_code=502, detail=f"Sync failed: {exc}") from exc
    return {"source_id": source.id, "run_id": run.id, "items_ingested": run.items_ingested}


class RedditSyncRequest(BaseModel):
    source_name: str = "reddit_sync"
    subreddits: list[str]
    query: str | None = None
    limit: int = 100


@router.post("/reddit")
def sync_reddit(
    body: RedditSyncRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    config = {"subreddits": body.subreddits, "query": body.query, "limit": body.limit}
    source = get_or_create_source(db, ConnectorType.REDDIT, body.source_name, config)
    return _run_sync(db, source)


class HackerNewsSyncRequest(BaseModel):
    source_name: str = "hacker_news_sync"
    query: str = ""
    tags: str = "(story,comment)"
    limit: int = 100


@router.post("/hacker-news")
def sync_hacker_news(
    body: HackerNewsSyncRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    config = {"query": body.query, "tags": body.tags, "limit": body.limit}
    source = get_or_create_source(db, ConnectorType.HACKER_NEWS, body.source_name, config)
    return _run_sync(db, source)


class RSSSyncRequest(BaseModel):
    source_name: str
    feed_url: str
    limit: int = 50


@router.post("/rss")
def sync_rss(
    body: RSSSyncRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    config = {"feed_url": body.feed_url, "limit": body.limit}
    source = get_or_create_source(db, ConnectorType.RSS, body.source_name, config)
    return _run_sync(db, source)


class AppStoreReviewsSyncRequest(BaseModel):
    source_name: str = "app_store_reviews_sync"
    app_id: str
    key_id: str
    issuer_id: str
    private_key_path: str
    limit: int = 200


@router.post("/app-store-reviews")
def sync_app_store_reviews(
    body: AppStoreReviewsSyncRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    config = {
        "app_id": body.app_id,
        "key_id": body.key_id,
        "issuer_id": body.issuer_id,
        "private_key_path": body.private_key_path,
        "limit": body.limit,
    }
    source = get_or_create_source(db, ConnectorType.APP_STORE_REVIEWS, body.source_name, config)
    return _run_sync(db, source)


class GooglePlayReviewsSyncRequest(BaseModel):
    source_name: str = "google_play_reviews_sync"
    package_name: str
    service_account_json_path: str
    limit: int = 100


@router.post("/google-play-reviews")
def sync_google_play_reviews(
    body: GooglePlayReviewsSyncRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    config = {
        "package_name": body.package_name,
        "service_account_json_path": body.service_account_json_path,
        "limit": body.limit,
    }
    source = get_or_create_source(db, ConnectorType.GOOGLE_PLAY_REVIEWS, body.source_name, config)
    return _run_sync(db, source)
