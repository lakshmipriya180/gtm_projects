# RAG Architecture

## Embedding

`src/embeddings/embedder.py` — `sentence-transformers/all-MiniLM-L6-v2` by default
(`EMBEDDING_MODEL` env var), loaded lazily on first use (not at import time). 384-dim,
normalized vectors (`normalize_embeddings=True`) so cosine similarity ≡ dot product.

## Storage

`src/embeddings/store.py` — `EmbeddingStore` ABC with one production implementation,
`PgVectorStore`, backed by the `embeddings` table (pgvector column, `ivfflat` cosine-distance
index — see `docs/database-schema.md`). See `docs/adr/0001-pgvector-over-chroma.md` for why
there's no separate Chroma/FAISS service. Nothing outside `src/embeddings/` should import
`sentence_transformers` or reason about pgvector directly — go through this interface.

## Retrieval

`src/rag/search.py::semantic_search(db, query, top_k)` — embeds the query, calls
`EmbeddingStore.search`, joins back to `NormalizedItem`/`Source` for display metadata, returns
`{item_id, snippet, score, source_type, url}` dicts. This is both:
- the implementation behind `GET /search`, and
- the retrieval step of the Research Chat graph.

One retrieval path, not a separate "knowledge base" package duplicating it — see
`docs/repo-structure.md`.

## Chat synthesis

`src/rag/chat.py::answer_question(db, question, top_k)`:
1. `semantic_search` for the top-k most relevant redacted items.
2. If nothing matches, return a plain "no matching feedback" answer — no hallucinated synthesis
   over an empty context.
3. Otherwise render `src/prompts/research_chat.md` with the retrieved excerpts and call
   `src/core/llm_client.py::complete`.
4. Return the answer plus the citation list (so the dashboard/API caller can show sources).

The prompt explicitly instructs the model to answer only from the retrieved excerpts and to say
so plainly when they don't support an answer — this is a grounding instruction, not a
guarantee; treat chat answers as a starting point for investigation, not a final citation.

## Extending retrieval quality

Not built, but the natural next steps if MVP retrieval quality is insufficient: hybrid
search (combine pgvector cosine similarity with Postgres full-text search), re-ranking a larger
candidate set with a cross-encoder, or chunking `normalized_items` at a finer granularity than
one row per feedback item (already true for transcripts, which are paragraph-chunked at
ingestion — see `src/ingestion/connectors/transcript.py`).
