"""Shared Pydantic v2 schemas — the contracts between connectors, pipeline nodes, the API,
and the dashboard. Keeping these in one module (rather than duplicating per-layer DTOs) is the
right amount of abstraction for a repo this size; split per-domain only if this file gets
unwieldy.
"""

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class ConnectorType(StrEnum):
    REDDIT = "reddit"
    CSV = "csv"
    TRANSCRIPT = "transcript"
    MANUAL_IMPORT = "manual_import"
    HACKER_NEWS = "hacker_news"
    RSS = "rss"
    APP_STORE_REVIEWS = "app_store_reviews"
    GOOGLE_PLAY_REVIEWS = "google_play_reviews"


class RawItem(BaseModel):
    """What a connector produces. `raw_text` lives only in memory / short-lived storage —
    see docs/security.md — it is never the field passed to embedding or dashboard code."""

    source_id: str
    external_id: str
    raw_text: str
    author: str | None = None
    url: str | None = None
    posted_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class NormalizedItem(BaseModel):
    item_id: str
    source_id: str
    cleaned_text: str
    redacted_text: str
    pii_categories_redacted: list[str] = Field(default_factory=list)
    language: str = "en"


class PainPoint(BaseModel):
    label: str
    quote: str
    severity: float = Field(ge=0, le=1)


class FeatureRequest(BaseModel):
    label: str
    quote: str
    frequency_hint: str | None = None


class EmotionSignal(BaseModel):
    emotion: str
    intensity: float = Field(ge=0, le=1)


class JTBDStatement(BaseModel):
    situation: str
    motivation: str
    outcome: str


class CompetitorMention(BaseModel):
    competitor: str
    sentiment: str
    quote: str


class OpportunityScores(BaseModel):
    reach: float = Field(ge=0, le=10)
    frequency: float = Field(ge=0, le=10)
    severity: float = Field(ge=0, le=10)
    emotional_intensity: float = Field(ge=0, le=10)
    customer_impact: float = Field(ge=0, le=10)
    business_value: float = Field(ge=0, le=10)
    strategic_fit: float = Field(ge=0, le=10)
    implementation_complexity: float = Field(ge=0, le=10, description="Higher = more complex")
    differentiation_potential: float = Field(ge=0, le=10)
    revenue_potential: float = Field(ge=0, le=10)
    retention_impact: float = Field(ge=0, le=10)
    confidence: float = Field(ge=0, le=10)


class ItemAnalysis(BaseModel):
    """Aggregated output of the ingestion graph for one normalized item."""

    item_id: str
    topics: list[str] = Field(default_factory=list)
    pain_points: list[PainPoint] = Field(default_factory=list)
    feature_requests: list[FeatureRequest] = Field(default_factory=list)
    emotions: list[EmotionSignal] = Field(default_factory=list)
    jtbd: list[JTBDStatement] = Field(default_factory=list)
    competitor_mentions: list[CompetitorMention] = Field(default_factory=list)


class Opportunity(BaseModel):
    id: str | None = None
    title: str
    summary: str
    scores: OpportunityScores
    total_score: float
    evidence_item_ids: list[str] = Field(default_factory=list)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    question: str
    history: list[ChatMessage] = Field(default_factory=list)
    top_k: int = 8


class ChatResponse(BaseModel):
    answer: str
    citations: list[dict[str, Any]] = Field(default_factory=list)


class SearchResult(BaseModel):
    item_id: str
    snippet: str
    score: float
    source_type: str
    url: str | None = None
