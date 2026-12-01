"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-07-18
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

EMBEDDING_DIM = 384  # sentence-transformers/all-MiniLM-L6-v2 — see src/config/settings.py


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "sources",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("connector_type", sa.String(50), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("config", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column("last_synced_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "ingestion_runs",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("source_id", sa.String, sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="running"),
        sa.Column("cursor", sa.String(500)),
        sa.Column("items_ingested", sa.Integer, nullable=False, server_default="0"),
        sa.Column("error", sa.Text),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "raw_items",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("source_id", sa.String, sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("external_id", sa.String(300), nullable=False),
        sa.Column("dedupe_hash", sa.String(64)),
        sa.Column("url", sa.String(1000)),
        sa.Column("fetched_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("source_id", "external_id", name="uq_raw_items_source_external"),
    )
    op.create_index("ix_raw_items_dedupe_hash", "raw_items", ["dedupe_hash"])

    op.create_table(
        "normalized_items",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column(
            "raw_item_id", sa.String, sa.ForeignKey("raw_items.id"), nullable=False, unique=True
        ),
        sa.Column("source_id", sa.String, sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("cleaned_text", sa.Text, nullable=False),
        sa.Column("redacted_text", sa.Text, nullable=False),
        sa.Column("pii_categories_redacted", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("language", sa.String(10), nullable=False, server_default="en"),
        sa.Column("author_hash", sa.String(64)),
        sa.Column("posted_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "embeddings",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column("embedding_type", sa.String(50), nullable=False, server_default="full_text"),
        sa.Column("vector", Vector(EMBEDDING_DIM), nullable=False),
        sa.Column("model", sa.String(200)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("item_id", "embedding_type", name="uq_embeddings_item_type"),
    )
    op.execute(
        "CREATE INDEX ix_embeddings_vector ON embeddings "
        "USING ivfflat (vector vector_cosine_ops) WITH (lists = 100)"
    )

    op.create_table(
        "topics",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("name", sa.String(200), nullable=False, unique=True),
        sa.Column("description", sa.Text),
    )

    op.create_table(
        "item_topics",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column("topic_id", sa.String, sa.ForeignKey("topics.id"), nullable=False),
        sa.Column("confidence", sa.Float, nullable=False, server_default="1.0"),
        sa.UniqueConstraint("item_id", "topic_id", name="uq_item_topics"),
    )

    op.create_table(
        "pain_points",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("label", sa.String(300), nullable=False),
    )

    op.create_table(
        "item_pain_points",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column("pain_point_id", sa.String, sa.ForeignKey("pain_points.id"), nullable=False),
        sa.Column("quote", sa.Text, nullable=False),
        sa.Column("severity", sa.Float, nullable=False, server_default="0.5"),
    )

    op.create_table(
        "feature_requests",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("label", sa.String(300), nullable=False),
    )

    op.create_table(
        "item_feature_requests",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column(
            "feature_request_id", sa.String, sa.ForeignKey("feature_requests.id"), nullable=False
        ),
        sa.Column("quote", sa.Text, nullable=False),
    )

    op.create_table(
        "emotions",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column("emotion", sa.String(50), nullable=False),
        sa.Column("intensity", sa.Float, nullable=False, server_default="0.5"),
    )

    op.create_table(
        "jtbd_statements",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column("situation", sa.Text, nullable=False),
        sa.Column("motivation", sa.Text, nullable=False),
        sa.Column("outcome", sa.Text, nullable=False),
    )

    op.create_table(
        "competitor_mentions",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("item_id", sa.String, sa.ForeignKey("normalized_items.id"), nullable=False),
        sa.Column("competitor", sa.String(200), nullable=False),
        sa.Column("sentiment", sa.String(20), nullable=False, server_default="neutral"),
        sa.Column("quote", sa.Text, nullable=False),
    )

    op.create_table(
        "opportunities",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("summary", sa.Text, nullable=False),
        sa.Column("scores", sa.JSON, nullable=False),
        sa.Column("total_score", sa.Float, nullable=False),
        sa.Column("confidence", sa.Float, nullable=False, server_default="0.5"),
        sa.Column("evidence_item_ids", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_opportunities_total_score", "opportunities", ["total_score"])

    op.create_table(
        "reports",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("type", sa.String(20), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("content_md", sa.Text, nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "audit_log",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("actor", sa.String(200), nullable=False),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("resource", sa.String(300), nullable=False),
        sa.Column("pii_categories_redacted", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "rate_limit_log",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("identifier", sa.String(200), nullable=False),
        sa.Column("route", sa.String(200), nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_rate_limit_log_identifier", "rate_limit_log", ["identifier"])


def downgrade() -> None:
    op.drop_table("rate_limit_log")
    op.drop_table("audit_log")
    op.drop_table("reports")
    op.drop_table("opportunities")
    op.drop_table("competitor_mentions")
    op.drop_table("jtbd_statements")
    op.drop_table("emotions")
    op.drop_table("item_feature_requests")
    op.drop_table("feature_requests")
    op.drop_table("item_pain_points")
    op.drop_table("pain_points")
    op.drop_table("item_topics")
    op.drop_table("topics")
    op.drop_table("embeddings")
    op.drop_table("normalized_items")
    op.drop_table("raw_items")
    op.drop_table("ingestion_runs")
    op.drop_table("sources")
