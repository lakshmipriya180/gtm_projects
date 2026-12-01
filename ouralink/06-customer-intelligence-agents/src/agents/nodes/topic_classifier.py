from src.agents.state import IngestionState
from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt

logger = get_logger(__name__)


def topic_classifier_node(state: IngestionState) -> dict:
    try:
        result = complete_json(render_prompt("topic_classifier", text=state["redacted_text"]))
        topics = result.get("topics", [])
    except Exception as exc:  # noqa: BLE001 — one bad LLM response shouldn't fail the pipeline
        logger.warning("topic_classifier_failed", error=str(exc))
        topics = []
    return {"topics": [str(t) for t in topics if t]}
