"""Opportunity scoring node (analytics graph): clusters recent pain points/feature requests by
theme, asks the LLM to synthesize each cluster into a scored opportunity (see
src/prompts/opportunity_scoring.md), computes a deterministic weighted total, and persists.
See src/analytics/scoring.py for clustering + the weighting formula."""

from sqlalchemy.orm import Session

from src.agents.state import AnalyticsState
from src.analytics.scoring import score_opportunities


def opportunity_scoring_node(state: AnalyticsState, db: Session) -> dict:
    opportunities = score_opportunities(db, window_days=state.get("window_days", 30))
    return {"opportunities": opportunities}
