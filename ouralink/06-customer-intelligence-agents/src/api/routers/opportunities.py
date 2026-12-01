from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.analytics.scoring import score_opportunities
from src.api.deps import authenticated, get_db_session
from src.database.models import Opportunity

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


@router.get("")
def list_opportunities(
    limit: int = 20,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    rows = db.query(Opportunity).order_by(Opportunity.total_score.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "summary": r.summary,
            "scores": r.scores,
            "total_score": r.total_score,
            "confidence": r.confidence,
            "evidence_item_ids": r.evidence_item_ids,
        }
        for r in rows
    ]


@router.post("/rescore")
def rescore_opportunities(
    window_days: int = 30,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    """Re-clusters recent pain points/feature requests and (re)generates scored opportunities.
    Intended to run on a schedule (Railway cron) rather than per-request — see docs/roadmap.md."""
    opportunities = score_opportunities(db, window_days=window_days)
    return {"opportunities_scored": len(opportunities)}
