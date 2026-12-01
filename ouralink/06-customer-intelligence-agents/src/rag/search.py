"""Semantic search over the knowledge base. Used directly by the API's /search endpoint and
as the retrieval step for the Research Chat graph (src/rag/chat.py) — one retrieval path, not
two, since a separate 'knowledge base' package would just duplicate this."""

from sqlalchemy.orm import Session

from src.database.models import NormalizedItem, Source
from src.embeddings.store import get_embedding_store


def semantic_search(db: Session, query: str, top_k: int = 8) -> list[dict]:
    store = get_embedding_store()
    hits = store.search(db, query, top_k=top_k)

    results = []
    for item_id, score in hits:
        item = db.get(NormalizedItem, item_id)
        if item is None:
            continue
        source = db.get(Source, item.source_id)
        results.append(
            {
                "item_id": item.id,
                "snippet": item.redacted_text[:500],
                "score": round(score, 4),
                "source_type": source.connector_type if source else "unknown",
                "url": None,
            }
        )
    return results
