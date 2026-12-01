"""Weekly Report / Monthly Strategy graph: runs the analytics graph over the appropriate
window, then formats + persists a markdown report. Two report types share this one graph,
parametrized by `report_type` — a monthly report is not a fundamentally different pipeline,
just a longer window with different framing in the executive summary (see
src/reports/generator.py).
"""

from functools import partial

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from src.agents.state import AnalyticsState
from src.pipelines.analytics_graph import run_analytics_graph
from src.reports.generator import format_report_markdown, persist_report

_WINDOW_DAYS = {"weekly": 7, "monthly": 30}


def _run_analytics(state: AnalyticsState, db: Session) -> AnalyticsState:
    return run_analytics_graph(db, window_days=state["window_days"])


def _format_and_persist(state: AnalyticsState, db: Session, report_type: str) -> dict:
    content_md = format_report_markdown(state, report_type=report_type)
    persist_report(
        db, report_type=report_type, window_days=state["window_days"], content_md=content_md
    )
    return {"report_content_md": content_md}


def _build_graph(db: Session, report_type: str):
    graph = StateGraph(AnalyticsState)
    graph.add_node("run_analytics", partial(_run_analytics, db=db))
    graph.add_node(
        "format_and_persist", partial(_format_and_persist, db=db, report_type=report_type)
    )
    graph.add_edge(START, "run_analytics")
    graph.add_edge("run_analytics", "format_and_persist")
    graph.add_edge("format_and_persist", END)
    return graph.compile()


def run_reporting_graph(db: Session, report_type: str = "weekly") -> str:
    if report_type not in _WINDOW_DAYS:
        raise ValueError(f"report_type must be one of {list(_WINDOW_DAYS)}")
    graph = _build_graph(db, report_type)
    final_state = graph.invoke({"window_days": _WINDOW_DAYS[report_type]})
    return final_state["report_content_md"]
