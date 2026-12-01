"""Executive summary node (analytics graph): synthesizes the period's top opportunities and
pain/feature-request frequencies into a leadership-ready markdown summary."""

from src.agents.state import AnalyticsState
from src.core.llm_client import complete
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt

logger = get_logger(__name__)


def executive_summary_node(state: AnalyticsState) -> dict:
    opportunities = state.get("opportunities", [])[:5]
    trends = state.get("trends", [])
    pain_points = [t for t in trends if t.get("category") == "pain_point"][:5]
    feature_requests = [t for t in trends if t.get("category") == "feature_request"][:5]

    period_label = f"the last {state.get('window_days', 30)} days"
    try:
        summary = complete(
            render_prompt(
                "executive_summary",
                period_label=period_label,
                opportunities=opportunities,
                pain_points=[
                    {"label": p["label"], "count": p["current_count"]} for p in pain_points
                ],
                feature_requests=[
                    {"label": f["label"], "count": f["current_count"]} for f in feature_requests
                ],
            )
        )
    except Exception as exc:  # noqa: BLE001
        logger.error("executive_summary_failed", error=str(exc))
        summary = "Executive summary generation failed this run — see logs."
    return {"executive_summary": summary}
