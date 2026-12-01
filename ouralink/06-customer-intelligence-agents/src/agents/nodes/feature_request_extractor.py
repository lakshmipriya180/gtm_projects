from src.agents.state import IngestionState
from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt
from src.core.schemas import FeatureRequest

logger = get_logger(__name__)


def feature_request_extractor_node(state: IngestionState) -> dict:
    try:
        result = complete_json(
            render_prompt("feature_request_extractor", text=state["redacted_text"])
        )
        feature_requests = [
            FeatureRequest(**f).model_dump() for f in result.get("feature_requests", [])
        ]
    except Exception as exc:  # noqa: BLE001
        logger.warning("feature_request_extractor_failed", error=str(exc))
        feature_requests = []
    return {"feature_requests": feature_requests}
