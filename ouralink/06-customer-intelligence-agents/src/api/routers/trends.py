from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.analytics.trends import compute_trends
from src.api.deps import authenticated, get_db_session

router = APIRouter(prefix="/trends", tags=["trends"])


@router.get("")
def list_trends(
    window_days: int = 7,
    category: str | None = None,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    trends = compute_trends(db, window_days=window_days)
    if category:
        trends = [t for t in trends if t["category"] == category]
    return trends
