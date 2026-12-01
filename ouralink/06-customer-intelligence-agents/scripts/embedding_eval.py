#!/usr/bin/env python
"""Offline embedding-quality experimentation using FAISS — no Postgres required. This is the
one place FAISS is used in this repo (see docs/adr/0001-pgvector-over-chroma.md): comparing
candidate embedding models against a small labeled corpus before committing to one in
production, where pgvector remains the only production vector store.

Usage:
    python scripts/embedding_eval.py --corpus real_feedback_sample.txt --query "bedtime routine"
"""

import argparse

import faiss
import numpy as np
from src.embeddings.embedder import embed_texts


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--corpus", required=True, help="path to a text file, one item per line")
    parser.add_argument("--query", required=True)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    with open(args.corpus, encoding="utf-8") as f:
        texts = [line.strip() for line in f if line.strip()]
    if not texts:
        raise SystemExit(f"No non-empty lines found in {args.corpus}")

    vectors = np.array(embed_texts(texts), dtype="float32")
    index = faiss.IndexFlatIP(
        vectors.shape[1]
    )  # cosine similarity, since embeddings are normalized
    index.add(vectors)

    query_vector = np.array(embed_texts([args.query]), dtype="float32")
    scores, indices = index.search(query_vector, min(args.top_k, len(texts)))

    print(f"Query: {args.query}\n")
    for rank, (idx, score) in enumerate(zip(indices[0], scores[0], strict=True), start=1):
        print(f"{rank}. ({score:.4f}) {texts[idx]}")


if __name__ == "__main__":
    main()
