from src.agents.state import IngestionState
from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt
from src.core.schemas import EmotionSignal

logger = get_logger(__name__)


def emotion_analyzer_node(state: IngestionState) -> dict:
    try:
        result = complete_json(render_prompt("emotion_analyzer", text=state["redacted_text"]))
        emotions = [EmotionSignal(**e).model_dump() for e in result.get("emotions", [])]
    except Exception as exc:  # noqa: BLE001
        logger.warning("emotion_analyzer_failed", error=str(exc))
        emotions = []
    return {"emotions": emotions}
