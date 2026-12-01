"""Cleaning node: whitespace/boilerplate normalization only. Deterministic, no LLM call —
this is text hygiene, not analysis."""

import re

from src.agents.state import IngestionState

_MULTI_WHITESPACE = re.compile(r"[ \t]+")
_SPACE_AROUND_NEWLINE = re.compile(r" *\n *")
_MULTI_NEWLINE = re.compile(r"\n{3,}")
_URL = re.compile(r"https?://\S+")


def clean_node(state: IngestionState) -> dict:
    text = state["raw_text"]
    text = _URL.sub("[link]", text)
    text = _MULTI_WHITESPACE.sub(" ", text)
    text = _SPACE_AROUND_NEWLINE.sub("\n", text)
    text = _MULTI_NEWLINE.sub("\n\n", text)
    return {"cleaned_text": text.strip()}
