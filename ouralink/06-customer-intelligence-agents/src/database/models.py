import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, DateTime, Float, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from src.config.settings import get_settings


class Base(DeclarativeBase):
    pass


def _uuid() -> str:
    return str(uuid.uuid4())


class Source(Base):
    """A configured feedback source. New connectors need a row here + code in
    src/ingestion/connectors/ — not a schema migration (config is JSONB)."""

    __tablename__ = "sources"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    connector_type: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    config: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(20), default="active")
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    ingestion_runs: Mapped[list["IngestionRun"]] = relationship(back_populates="source")
    raw_items: Mapped[list["RawItem"]] = relationship(back_populates="source")


class IngestionRun(Base):
    """One sync attempt for a source. Makes connector syncs resumable/observable —
    a cursor + status here, not only in-memory state."""

    __tablename__ = "ingestion_runs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="running")
    cursor: Mapped[str | None] = mapped_column(String(500))
    items_ingested: Mapped[int] = mapped_column(default=0)
    error: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    source: Mapped["Source"] = relationship(back_populates="ingestion_runs")


class RawItem(Base):
    """Deliberately has NO long-lived raw-text column. Raw payloads are processed in-memory
    by the ingestion graph and only the PII-redacted result is persisted in NormalizedItem —
    see docs/security.md. dedupe_hash lets connectors skip items already ingested."""

    __tablename__ = "raw_items"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_raw_items_source_external"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    external_id: Mapped[str] = mapped_column(String(300), nullable=False)
    dedupe_hash: Mapped[str] = mapped_column(String(64), index=True)
    url: Mapped[str | None] = mapped_column(String(1000))
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    source: Mapped["Source"] = relationship(back_populates="raw_items")
    normalized_item: Mapped["NormalizedItem | None"] = relationship(
        back_populates="raw_item", uselist=False
    )


class NormalizedItem(Base):
    """`redacted_text` is the only text field embedded, searched, or shown in the dashboard.
    `cleaned_text` still exists for internal QA of the cleaning step but downstream code must
    never read it directly for anything user-facing."""

    __tablename__ = "normalized_items"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    raw_item_id: Mapped[str] = mapped_column(
        ForeignKey("raw_items.id"), nullable=False, unique=True
    )
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)
    redacted_text: Mapped[str] = mapped_column(Text, nullable=False)
    pii_categories_redacted: Mapped[list] = mapped_column(JSON, default=list)
    language: Mapped[str] = mapped_column(String(10), default="en")
    author_hash: Mapped[str | None] = mapped_column(String(64))
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    raw_item: Mapped["RawItem"] = relationship(back_populates="normalized_item")
    embeddings: Mapped[list["ItemEmbedding"]] = relationship(back_populates="item")
    item_topics: Mapped[list["ItemTopic"]] = relationship(back_populates="item")
    item_pain_points: Mapped[list["ItemPainPoint"]] = relationship(back_populates="item")
    item_feature_requests: Mapped[list["ItemFeatureRequest"]] = relationship(back_populates="item")
    emotions: Mapped[list["Emotion"]] = relationship(back_populates="item")
    jtbd_statements: Mapped[list["JTBDStatement"]] = relationship(back_populates="item")
    competitor_mentions: Mapped[list["CompetitorMention"]] = relationship(back_populates="item")


class ItemEmbedding(Base):
    """Separate table (not a column on NormalizedItem) so multiple embedding granularities
    (e.g. full item vs. per-pain-point) can coexist later without a schema change."""

    __tablename__ = "embeddings"
    __table_args__ = (
        UniqueConstraint("item_id", "embedding_type", name="uq_embeddings_item_type"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    embedding_type: Mapped[str] = mapped_column(String(50), default="full_text")
    vector: Mapped[list[float]] = mapped_column(Vector(get_settings().embedding_dim))
    model: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    item: Mapped["NormalizedItem"] = relationship(back_populates="embeddings")


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    item_topics: Mapped[list["ItemTopic"]] = relationship(back_populates="topic")


class ItemTopic(Base):
    __tablename__ = "item_topics"
    __table_args__ = (UniqueConstraint("item_id", "topic_id", name="uq_item_topics"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)

    item: Mapped["NormalizedItem"] = relationship(back_populates="item_topics")
    topic: Mapped["Topic"] = relationship(back_populates="item_topics")


class PainPoint(Base):
    __tablename__ = "pain_points"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    label: Mapped[str] = mapped_column(String(300), nullable=False)

    item_pain_points: Mapped[list["ItemPainPoint"]] = relationship(back_populates="pain_point")


class ItemPainPoint(Base):
    __tablename__ = "item_pain_points"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    pain_point_id: Mapped[str] = mapped_column(ForeignKey("pain_points.id"), nullable=False)
    quote: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[float] = mapped_column(Float, default=0.5)

    item: Mapped["NormalizedItem"] = relationship(back_populates="item_pain_points")
    pain_point: Mapped["PainPoint"] = relationship(back_populates="item_pain_points")


class FeatureRequest(Base):
    __tablename__ = "feature_requests"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    label: Mapped[str] = mapped_column(String(300), nullable=False)

    item_feature_requests: Mapped[list["ItemFeatureRequest"]] = relationship(
        back_populates="feature_request"
    )


class ItemFeatureRequest(Base):
    __tablename__ = "item_feature_requests"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    feature_request_id: Mapped[str] = mapped_column(
        ForeignKey("feature_requests.id"), nullable=False
    )
    quote: Mapped[str] = mapped_column(Text, nullable=False)

    item: Mapped["NormalizedItem"] = relationship(back_populates="item_feature_requests")
    feature_request: Mapped["FeatureRequest"] = relationship(back_populates="item_feature_requests")


class Emotion(Base):
    __tablename__ = "emotions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    emotion: Mapped[str] = mapped_column(String(50), nullable=False)
    intensity: Mapped[float] = mapped_column(Float, default=0.5)

    item: Mapped["NormalizedItem"] = relationship(back_populates="emotions")


class JTBDStatement(Base):
    __tablename__ = "jtbd_statements"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    situation: Mapped[str] = mapped_column(Text, nullable=False)
    motivation: Mapped[str] = mapped_column(Text, nullable=False)
    outcome: Mapped[str] = mapped_column(Text, nullable=False)

    item: Mapped["NormalizedItem"] = relationship(back_populates="jtbd_statements")


class CompetitorMention(Base):
    __tablename__ = "competitor_mentions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    item_id: Mapped[str] = mapped_column(ForeignKey("normalized_items.id"), nullable=False)
    competitor: Mapped[str] = mapped_column(String(200), nullable=False)
    sentiment: Mapped[str] = mapped_column(String(20), default="neutral")
    quote: Mapped[str] = mapped_column(Text, nullable=False)

    item: Mapped["NormalizedItem"] = relationship(back_populates="competitor_mentions")


class Opportunity(Base):
    """`scores` is JSONB holding the 12 scoring dimensions — kept flexible because the
    scoring rubric will change before this schema should (see analytics_graph + opportunity
    scoring node in docs/agent-specs.md)."""

    __tablename__ = "opportunities"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    scores: Mapped[dict] = mapped_column(JSON, nullable=False)
    total_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    evidence_item_ids: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # weekly | monthly
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    content_md: Mapped[str] = mapped_column(Text, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class AuditLog(Base):
    """Compliance evidence. `pii_categories_redacted` records *what category* was found and
    redacted (e.g. ["email", "phone"]) — never the raw matched value."""

    __tablename__ = "audit_log"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    actor: Mapped[str] = mapped_column(String(200), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource: Mapped[str] = mapped_column(String(300), nullable=False)
    pii_categories_redacted: Mapped[list] = mapped_column(JSON, default=list)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class RateLimitLog(Base):
    """DB-backed rate limiting, matching the existing Ouralink API convention
    (fail-open on DB error, see docs/security.md)."""

    __tablename__ = "rate_limit_log"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    identifier: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    route: Mapped[str] = mapped_column(String(200), nullable=False)
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
