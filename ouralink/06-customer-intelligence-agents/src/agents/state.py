"""LangGraph state shapes. Kept as TypedDicts (not Pydantic models) because that's what
LangGraph's StateGraph expects for partial-update merging between nodes."""

from typing import Any, TypedDict


class IngestionState(TypedDict, total=False):
    raw_text: str
    cleaned_text: str
    redacted_text: str
    pii_categories: list[str]
    topics: list[str]
    pain_points: list[dict[str, Any]]
    feature_requests: list[dict[str, Any]]
    emotions: list[dict[str, Any]]
    jtbd: list[dict[str, Any]]
    competitor_mentions: list[dict[str, Any]]


class AnalyticsState(TypedDict, total=False):
    window_days: int
    trends: list[dict[str, Any]]
    opportunities: list[dict[str, Any]]
    executive_summary: str
    report_content_md: str


class ChatState(TypedDict, total=False):
    question: str
    top_k: int
    results: list[dict[str, Any]]
    answer: str
