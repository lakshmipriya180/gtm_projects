"""Per-item ingestion graph: Cleaning -> PII Redaction -> Topic Classifier -> Pain Point
Extractor -> Feature Request Extractor -> Emotion Analyzer -> JTBD -> Competitor Intelligence
-> persist. Triggered once per new RawItem by src/ingestion/orchestrator.py.

Nodes run sequentially rather than fanned out in parallel — simpler to reason about and debug
for an MVP-scale ingestion volume; see docs/langgraph-workflow.md for the note on when to
parallelize (independent LLM calls with no shared state) if/when ingestion volume grows.
"""

import hashlib

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from src.agents.nodes.cleaning import clean_node
from src.agents.nodes.competitor_intelligence import competitor_intelligence_node
from src.agents.nodes.emotion_analyzer import emotion_analyzer_node
from src.agents.nodes.feature_request_extractor import feature_request_extractor_node
from src.agents.nodes.jtbd import jtbd_node
from src.agents.nodes.pain_point_extractor import pain_point_extractor_node
from src.agents.nodes.pii_redaction import pii_redaction_node
from src.agents.nodes.topic_classifier import topic_classifier_node
from src.agents.state import IngestionState
from src.core.logging import get_logger
from src.core.schemas import RawItem
from src.database.models import (
    AuditLog,
    CompetitorMention,
    Emotion,
    ItemFeatureRequest,
    ItemPainPoint,
    ItemTopic,
    NormalizedItem,
    Topic,
)
from src.database.models import (
    FeatureRequest as FeatureRequestModel,
)
from src.database.models import (
    JTBDStatement as JTBDStatementModel,
)
from src.database.models import (
    PainPoint as PainPointModel,
)
from src.embeddings.store import get_embedding_store

logger = get_logger(__name__)


def _build_graph():
    graph = StateGraph(IngestionState)
    graph.add_node("clean", clean_node)
    graph.add_node("pii_redact", pii_redaction_node)
    graph.add_node("topic_classifier", topic_classifier_node)
    graph.add_node("pain_point_extractor", pain_point_extractor_node)
    graph.add_node("feature_request_extractor", feature_request_extractor_node)
    graph.add_node("emotion_analyzer", emotion_analyzer_node)
    graph.add_node("jtbd", jtbd_node)
    graph.add_node("competitor_intelligence", competitor_intelligence_node)

    graph.add_edge(START, "clean")
    graph.add_edge("clean", "pii_redact")
    graph.add_edge("pii_redact", "topic_classifier")
    graph.add_edge("topic_classifier", "pain_point_extractor")
    graph.add_edge("pain_point_extractor", "feature_request_extractor")
    graph.add_edge("feature_request_extractor", "emotion_analyzer")
    graph.add_edge("emotion_analyzer", "jtbd")
    graph.add_edge("jtbd", "competitor_intelligence")
    graph.add_edge("competitor_intelligence", END)
    return graph.compile()


_compiled_graph = None


def _get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = _build_graph()
    return _compiled_graph


def _get_or_create_topic(db: Session, name: str) -> Topic:
    topic = db.query(Topic).filter_by(name=name).first()
    if not topic:
        topic = Topic(name=name)
        db.add(topic)
        db.flush()
    return topic


def _get_or_create_pain_point(db: Session, label: str) -> PainPointModel:
    pp = db.query(PainPointModel).filter_by(label=label).first()
    if not pp:
        pp = PainPointModel(label=label)
        db.add(pp)
        db.flush()
    return pp


def _get_or_create_feature_request(db: Session, label: str) -> FeatureRequestModel:
    fr = db.query(FeatureRequestModel).filter_by(label=label).first()
    if not fr:
        fr = FeatureRequestModel(label=label)
        db.add(fr)
        db.flush()
    return fr


def run_ingestion_graph(db: Session, raw_item_id: str, raw_item: RawItem) -> NormalizedItem:
    """Runs the graph on one item's raw text, then persists the normalized item and every
    extracted signal, plus an audit_log row recording which PII categories (not values) were
    redacted."""
    final_state = _get_graph().invoke({"raw_text": raw_item.raw_text})

    author_hash = hashlib.sha256(raw_item.author.encode()).hexdigest() if raw_item.author else None

    normalized_item = NormalizedItem(
        raw_item_id=raw_item_id,
        source_id=raw_item.source_id,
        cleaned_text=final_state["cleaned_text"],
        redacted_text=final_state["redacted_text"],
        pii_categories_redacted=final_state.get("pii_categories", []),
        author_hash=author_hash,
        posted_at=raw_item.posted_at,
    )
    db.add(normalized_item)
    db.flush()

    for topic_name in final_state.get("topics", []):
        topic = _get_or_create_topic(db, topic_name)
        db.add(ItemTopic(item_id=normalized_item.id, topic_id=topic.id))

    for pp in final_state.get("pain_points", []):
        pain_point = _get_or_create_pain_point(db, pp["label"])
        db.add(
            ItemPainPoint(
                item_id=normalized_item.id,
                pain_point_id=pain_point.id,
                quote=pp["quote"],
                severity=pp["severity"],
            )
        )

    for fr in final_state.get("feature_requests", []):
        feature_request = _get_or_create_feature_request(db, fr["label"])
        db.add(
            ItemFeatureRequest(
                item_id=normalized_item.id,
                feature_request_id=feature_request.id,
                quote=fr["quote"],
            )
        )

    for e in final_state.get("emotions", []):
        db.add(Emotion(item_id=normalized_item.id, emotion=e["emotion"], intensity=e["intensity"]))

    for j in final_state.get("jtbd", []):
        db.add(
            JTBDStatementModel(
                item_id=normalized_item.id,
                situation=j["situation"],
                motivation=j["motivation"],
                outcome=j["outcome"],
            )
        )

    for c in final_state.get("competitor_mentions", []):
        db.add(
            CompetitorMention(
                item_id=normalized_item.id,
                competitor=c["competitor"],
                sentiment=c["sentiment"],
                quote=c["quote"],
            )
        )

    if final_state.get("pii_categories"):
        db.add(
            AuditLog(
                actor="ingestion_graph",
                action="pii_redaction",
                resource=f"normalized_item:{normalized_item.id}",
                pii_categories_redacted=final_state["pii_categories"],
            )
        )

    db.flush()
    get_embedding_store().upsert(db, normalized_item.id, final_state["redacted_text"])
    db.commit()

    logger.info(
        "item_ingested",
        item_id=normalized_item.id,
        topics=len(final_state.get("topics", [])),
        pain_points=len(final_state.get("pain_points", [])),
        feature_requests=len(final_state.get("feature_requests", [])),
    )
    return normalized_item
