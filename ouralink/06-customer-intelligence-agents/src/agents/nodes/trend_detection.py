"""Trend detection node (analytics graph). Pure stats over the DB — comparing mention counts
in the current window vs. the prior window of equal length — not an LLM call. See
src/analytics/trends.py for the query/aggregation logic."""

from sqlalchemy.orm import Session

from src.agents.state import AnalyticsState
from src.analytics.trends import compute_trends


def trend_detection_node(state: AnalyticsState, db: Session) -> dict:
    trends = compute_trends(db, window_days=state.get("window_days", 7))
    return {"trends": trends}
