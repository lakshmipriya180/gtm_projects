"""Sentence-transformers embedder. Model is loaded lazily on first use (not at import time) —
a multi-hundred-MB model shouldn't load just because a module was imported, e.g. during tests
that never call it."""

from functools import lru_cache

from src.config.settings import get_settings


@lru_cache
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(get_settings().embedding_model)


def embed_text(text: str) -> list[float]:
    return _model().encode(text, normalize_embeddings=True).tolist()


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    return _model().encode(texts, normalize_embeddings=True).tolist()
