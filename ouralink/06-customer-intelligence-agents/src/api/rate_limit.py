"""DB-backed rate limiting, matching the existing Ouralink API convention: fail-open on DB
error (a rate-limiter outage shouldn't take down the API), a simple sliding-window count
against `rate_limit_log`."""

from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.database.models import RateLimitLog

logger = get_logger(__name__)

_WINDOW_SECONDS = 60
_MAX_REQUESTS_PER_WINDOW = 60


def enforce_rate_limit(request: Request, db: Session) -> None:
    identifier = request.client.host if request.client else "unknown"
    route = request.url.path

    try:
        window_start = datetime.now(UTC) - timedelta(seconds=_WINDOW_SECONDS)
        recent_count = (
            db.query(RateLimitLog)
            .filter(
                RateLimitLog.identifier == identifier, RateLimitLog.requested_at >= window_start
            )
            .count()
        )
        if recent_count >= _MAX_REQUESTS_PER_WINDOW:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded"
            )
        db.add(RateLimitLog(identifier=identifier, route=route))
        db.commit()
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001 — fail open, log, don't block requests on a DB hiccup
        logger.error("rate_limit_check_failed", error=str(exc))
