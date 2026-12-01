"""EmbeddingStore: the swappable interface over vector storage. pgvector-on-Postgres is the
only production implementation for MVP (see docs/adr/0001-pgvector-over-chroma.md) — one
database, no separate vector service to run/monitor. Swap the implementation here if that
changes; nothing above this module should know or care which backend is used.
"""

from abc import ABC, abstractmethod

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.config.settings import get_settings
from src.database.models import ItemEmbedding, NormalizedItem
from src.embeddings.embedder import embed_text


class EmbeddingStore(ABC):
    @abstractmethod
    def upsert(
        self, db: Session, item_id: str, text: str, embedding_type: str = "full_text"
    ) -> None: ...

    @abstractmethod
    def search(self, db: Session, query: str, top_k: int = 8) -> list[tuple[str, float]]:
        """Returns [(item_id, similarity_score), ...] ordered best-first."""
        ...


class PgVectorStore(EmbeddingStore):
    def upsert(
        self, db: Session, item_id: str, text: str, embedding_type: str = "full_text"
    ) -> None:
        vector = embed_text(text)
        existing = (
            db.query(ItemEmbedding)
            .filter_by(item_id=item_id, embedding_type=embedding_type)
            .first()
        )
        if existing:
            existing.vector = vector
        else:
            db.add(
                ItemEmbedding(
                    item_id=item_id,
                    embedding_type=embedding_type,
                    vector=vector,
                    model=get_settings().embedding_model,
                )
            )
        db.flush()

    def search(self, db: Session, query: str, top_k: int = 8) -> list[tuple[str, float]]:
        query_vector = embed_text(query)
        # cosine_distance: 0 = identical, 2 = opposite. Convert to a 0-1 similarity score.
        distance = ItemEmbedding.vector.cosine_distance(query_vector)
        stmt = (
            select(ItemEmbedding.item_id, distance.label("distance"))
            .join(NormalizedItem, NormalizedItem.id == ItemEmbedding.item_id)
            .where(ItemEmbedding.embedding_type == "full_text")
            .order_by(distance)
            .limit(top_k)
        )
        rows = db.execute(stmt).all()
        return [(item_id, 1 - dist / 2) for item_id, dist in rows]


def get_embedding_store() -> EmbeddingStore:
    return PgVectorStore()
