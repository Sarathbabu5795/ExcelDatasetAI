---
name: vector-indexing
description: Build and query the FAISS index over chunk embeddings. Use when debugging src/vector_store.py or changing the FAISS index type.
---

`src/vector_store.py`'s `VectorStore` wraps `faiss.IndexFlatIP` over L2-normalized vectors
(cosine similarity). `add()` appends chunks + vectors in lockstep; `search()` returns
`SearchResult(chunk, score)` sorted by similarity.

When changing the index:
- Chunks and vectors must stay index-aligned — `self.chunks[i]` must correspond to row `i` in the
  FAISS index. Never add vectors without the matching chunk list.
- If switching to an approximate index (e.g. IVF) for scale, keep the same `add`/`search`
  interface so `src/retrieval.py` and `app.py` don't need to change.
