"""Opportunity scoring: clusters recent pain points / feature requests by label, asks the LLM
to synthesize each cluster into a title/summary/per-dimension scores
(src/prompts/opportunity_scoring.md), then computes a deterministic weighted total so ranking
isn't purely at the mercy of the LLM's holistic judgment.

Clustering is by exact label match on the (already LLM-normalized, short) pain-point/feature-
request labels — simple and good enough for MVP; embedding-based fuzzy clustering across
near-duplicate labels is documented as a Phase 2+ improvement in docs/roadmap.md, not built
here.
"""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt
from src.database.models import (
    FeatureRequest,
    ItemFeatureRequest,
    ItemPainPoint,
    NormalizedItem,
    Opportunity,
    PainPoint,
)

logger = get_logger(__name__)

# Weights sum to 1.0 across the 11 directly-scored dimensions; implementation_complexity is
# inverted (10 - value) before weighting, since higher complexity should reduce the score.
_WEIGHTS = {
    "reach": 0.12,
    "frequency": 0.08,
    "severity": 0.12,
    "emotional_intensity": 0.06,
    "customer_impact": 0.12,
    "business_value": 0.12,
    "strategic_fit": 0.08,
    "implementation_complexity": 0.10,  # inverted, see compute_total_score
    "differentiation_potential": 0.06,
    "revenue_potential": 0.08,
    "retention_impact": 0.06,
}
_MIN_EVIDENCE_ITEMS = 1


def compute_total_score(scores: dict) -> float:
    weighted = 0.0
    for dim, weight in _WEIGHTS.items():
        value = float(scores.get(dim, 0))
        if dim == "implementation_complexity":
            value = 10 - value
        weighted += weight * value
    confidence = float(scores.get("confidence", 5))
    confidence_scale = 0.5 + confidence / 20  # confidence 0 -> 0.5x, confidence 10 -> 1.0x
    return round(weighted * confidence_scale, 2)


def _pain_point_clusters(db: Session, since: datetime) -> dict[str, list[dict]]:
    stmt = (
        select(PainPoint.label, ItemPainPoint.quote, ItemPainPoint.item_id)
        .join(ItemPainPoint, ItemPainPoint.pain_point_id == PainPoint.id)
        .join(NormalizedItem, NormalizedItem.id == ItemPainPoint.item_id)
        .where(NormalizedItem.created_at >= since)
    )
    clusters: dict[str, list[dict]] = {}
    for label, quote, item_id in db.execute(stmt).all():
        clusters.setdefault(label, []).append(
            {"kind": "pain_point", "label": label, "quote": quote, "item_id": item_id}
        )
    return clusters


def _feature_request_clusters(db: Session, since: datetime) -> dict[str, list[dict]]:
    stmt = (
        select(FeatureRequest.label, ItemFeatureRequest.quote, ItemFeatureRequest.item_id)
        .join(ItemFeatureRequest, ItemFeatureRequest.feature_request_id == FeatureRequest.id)
        .join(NormalizedItem, NormalizedItem.id == ItemFeatureRequest.item_id)
        .where(NormalizedItem.created_at >= since)
    )
    clusters: dict[str, list[dict]] = {}
    for label, quote, item_id in db.execute(stmt).all():
        clusters.setdefault(label, []).append(
            {"kind": "feature_request", "label": label, "quote": quote, "item_id": item_id}
        )
    return clusters


def score_opportunities(db: Session, window_days: int = 30, persist: bool = True) -> list[dict]:
    since = datetime.now(UTC) - timedelta(days=window_days)
    themes: dict[str, list[dict]] = {}
    for label, evidence in _pain_point_clusters(db, since).items():
        themes[f"pain:{label}"] = evidence
    for label, evidence in _feature_request_clusters(db, since).items():
        themes[f"feature:{label}"] = evidence

    opportunities: list[dict] = []
    for theme_key, evidence in themes.items():
        if len(evidence) < _MIN_EVIDENCE_ITEMS:
            continue
        theme_label = theme_key.split(":", 1)[1]
        try:
            result = complete_json(
                render_prompt("opportunity_scoring", theme=theme_label, evidence=evidence[:20])
            )
        except Exception as exc:  # noqa: BLE001 — skip this theme, don't fail the whole batch
            logger.warning("opportunity_scoring_failed", theme=theme_label, error=str(exc))
            continue

        scores = result.get("scores", {})
        total_score = compute_total_score(scores)
        evidence_item_ids = sorted({e["item_id"] for e in evidence})

        opp = {
            "title": result.get("title", theme_label),
            "summary": result.get("summary", ""),
            "scores": scores,
            "total_score": total_score,
            "confidence": scores.get("confidence", 5) / 10,
            "evidence_item_ids": evidence_item_ids,
        }
        opportunities.append(opp)

        if persist:
            # Commit per opportunity, not once at the end of the whole batch. With one LLM
            # call per theme, scoring hundreds of themes can span many minutes — long enough
            # for a serverless Postgres connection (Neon) to be dropped mid-transaction, which
            # loses every uncommitted row in one shot. Found live: a run that scored 346
            # opportunities lost all of them when the final bulk commit hit a dropped
            # connection. Small, frequent commits bound the blast radius of any one failure to
            # a single opportunity instead of the whole run.
            db.add(
                Opportunity(
                    title=opp["title"],
                    summary=opp["summary"],
                    scores=opp["scores"],
                    total_score=opp["total_score"],
                    confidence=opp["confidence"],
                    evidence_item_ids=opp["evidence_item_ids"],
                )
            )
            try:
                db.commit()
            except Exception as exc:  # noqa: BLE001 — this theme's row is lost, keep going
                db.rollback()
                logger.error("opportunity_commit_failed", theme=theme_label, error=str(exc))

    opportunities.sort(key=lambda o: o["total_score"], reverse=True)
    return opportunities
