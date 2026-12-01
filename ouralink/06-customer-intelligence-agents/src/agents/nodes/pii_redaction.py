"""PII redaction node: wraps src/core/pii.py. Deterministic, no LLM call — see that module's
docstring for why. This is the gate everything downstream trusts."""

from src.agents.state import IngestionState
from src.core.pii import redact


def pii_redaction_node(state: IngestionState) -> dict:
    result = redact(state["cleaned_text"])
    return {"redacted_text": result.redacted_text, "pii_categories": result.categories_found}
