from src.agents.state import IngestionState
from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt
from src.core.schemas import PainPoint

logger = get_logger(__name__)


def pain_point_extractor_node(state: IngestionState) -> dict:
    try:
        result = complete_json(render_prompt("pain_point_extractor", text=state["redacted_text"]))
        pain_points = [PainPoint(**p).model_dump() for p in result.get("pain_points", [])]
    except Exception as exc:  # noqa: BLE001
        logger.warning("pain_point_extractor_failed", error=str(exc))
        pain_points = []
    return {"pain_points": pain_points}
