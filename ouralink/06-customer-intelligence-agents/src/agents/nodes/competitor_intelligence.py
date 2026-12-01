from src.agents.state import IngestionState
from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt
from src.core.schemas import CompetitorMention

logger = get_logger(__name__)


def competitor_intelligence_node(state: IngestionState) -> dict:
    try:
        result = complete_json(
            render_prompt("competitor_intelligence", text=state["redacted_text"])
        )
        mentions = [
            CompetitorMention(**m).model_dump() for m in result.get("competitor_mentions", [])
        ]
    except Exception as exc:  # noqa: BLE001
        logger.warning("competitor_intelligence_failed", error=str(exc))
        mentions = []
    return {"competitor_mentions": mentions}
