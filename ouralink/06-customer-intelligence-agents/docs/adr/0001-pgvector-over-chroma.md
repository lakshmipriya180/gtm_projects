# ADR 0001: pgvector on Postgres, not a separate ChromaDB/FAISS service

## Status
Accepted

## Context
The original spec listed ChromaDB and FAISS as the vector-store stack. Supabase (and plain
Postgres) support the `vector` extension natively.

## Decision
Use pgvector on the same Postgres instance that holds relational data, for MVP and for the
foreseeable production deployment. `src/embeddings/store.py::EmbeddingStore` is an abstract
interface with `PgVectorStore` as the only production implementation.

FAISS is used exactly once in this repo: `scripts/embedding_eval.py`, an offline tool for
comparing candidate embedding models against a small corpus before committing to one in
production. It is never a running service. Chroma is not used at all — documented here as the
swappable alternative if `EmbeddingStore` ever needs a different backend.

## Consequences
- One database to run, back up, and monitor for MVP — no separate vector service.
- Transactional consistency between relational metadata and vectors (an item and its embedding
  can be written in the same transaction).
- If retrieval-at-scale performance ever exceeds what an `ivfflat` pgvector index handles well,
  revisit this ADR — `EmbeddingStore` is the seam to swap in a dedicated vector DB without
  touching `src/rag/` or `src/pipelines/`.
