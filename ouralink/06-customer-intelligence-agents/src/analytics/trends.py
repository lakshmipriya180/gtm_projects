"""Trend detection: compares mention counts in the current window vs. the immediately prior
window of equal length, per pain point / feature request / topic label. Pure aggregation
(pandas), no LLM call."""

from datetime import UTC, datetime, timedelta

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import (
    FeatureRequest,
    ItemFeatureRequest,
    ItemPainPoint,
    ItemTopic,
    NormalizedItem,
    PainPoint,
    Topic,
)

_CATEGORY_QUERIES = {
    "pain_point": (ItemPainPoint, PainPoint, PainPoint.label, ItemPainPoint.pain_point_id),
    "feature_request": (
        ItemFeatureRequest,
        FeatureRequest,
        FeatureRequest.label,
        ItemFeatureRequest.feature_request_id,
    ),
    "topic": (ItemTopic, Topic, Topic.name, ItemTopic.topic_id),
}


def _counts_in_range(
    db: Session, link_model, label_model, label_col, fk_col, start: datetime, end: datetime
) -> pd.Series:
    stmt = (
        select(label_col, NormalizedItem.id)
        .select_from(link_model)
        .join(label_model, fk_col == label_model.id)
        .join(NormalizedItem, link_model.item_id == NormalizedItem.id)
        .where(NormalizedItem.created_at >= start, NormalizedItem.created_at < end)
    )
    rows = db.execute(stmt).all()
    if not rows:
        return pd.Series(dtype=int)
    df = pd.DataFrame(rows, columns=["label", "item_id"])
    return df.groupby("label")["item_id"].nunique()


def compute_trends(db: Session, window_days: int = 7) -> list[dict]:
    now = datetime.now(UTC)
    current_start = now - timedelta(days=window_days)
    previous_start = now - timedelta(days=2 * window_days)

    results: list[dict] = []
    for category, (link_model, label_model, label_col, fk_col) in _CATEGORY_QUERIES.items():
        current = _counts_in_range(
            db, link_model, label_model, label_col, fk_col, current_start, now
        )
        previous = _counts_in_range(
            db, link_model, label_model, label_col, fk_col, previous_start, current_start
        )
        all_labels = set(current.index) | set(previous.index)
        for label in all_labels:
            current_count = int(current.get(label, 0))
            previous_count = int(previous.get(label, 0))
            delta_pct = (
                ((current_count - previous_count) / previous_count * 100)
                if previous_count
                else None
            )
            direction = (
                "new"
                if previous_count == 0 and current_count > 0
                else (
                    "increasing"
                    if current_count > previous_count
                    else "decreasing" if current_count < previous_count else "flat"
                )
            )
            results.append(
                {
                    "category": category,
                    "label": label,
                    "current_count": current_count,
                    "previous_count": previous_count,
                    "delta_pct": delta_pct,
                    "direction": direction,
                }
            )

    results.sort(key=lambda r: r["current_count"], reverse=True)
    return results
