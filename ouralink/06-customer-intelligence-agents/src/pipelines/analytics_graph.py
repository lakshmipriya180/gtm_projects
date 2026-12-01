"""Scheduled batch graph: Trend Detection -> Opportunity Scoring -> Executive Summary.
Separate from the ingestion graph deliberately — different trigger (scheduled, not per-item),
different cadence, and re-running analytics shouldn't require re-ingesting anything.
"""

from functools import partial

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from src.agents.nodes.executive_summary import executive_summary_node
from src.agents.nodes.opportunity_scoring import opportunity_scoring_node
from src.agents.nodes.trend_detection import trend_detection_node
from src.agents.state import AnalyticsState


def _build_graph(db: Session):
    graph = StateGraph(AnalyticsState)
    graph.add_node("trend_detection", partial(trend_detection_node, db=db))
    graph.add_node("opportunity_scoring", partial(opportunity_scoring_node, db=db))
    graph.add_node("executive_summary", executive_summary_node)

    graph.add_edge(START, "trend_detection")
    graph.add_edge("trend_detection", "opportunity_scoring")
    graph.add_edge("opportunity_scoring", "executive_summary")
    graph.add_edge("executive_summary", END)
    return graph.compile()


def run_analytics_graph(db: Session, window_days: int = 30) -> AnalyticsState:
    graph = _build_graph(db)
    return graph.invoke({"window_days": window_days})
