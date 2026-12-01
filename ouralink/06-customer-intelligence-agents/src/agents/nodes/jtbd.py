from src.agents.state import IngestionState
from src.core.llm_client import complete_json
from src.core.logging import get_logger
from src.core.prompt_loader import render_prompt
from src.core.schemas import JTBDStatement

logger = get_logger(__name__)


def jtbd_node(state: IngestionState) -> dict:
    try:
        result = complete_json(render_prompt("jtbd", text=state["redacted_text"]))
        jtbd = [JTBDStatement(**j).model_dump() for j in result.get("jtbd", [])]
    except Exception as exc:  # noqa: BLE001
        logger.warning("jtbd_node_failed", error=str(exc))
        jtbd = []
    return {"jtbd": jtbd}
