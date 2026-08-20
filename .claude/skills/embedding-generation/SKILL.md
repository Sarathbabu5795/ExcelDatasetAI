---
name: embedding-generation
description: Generate normalized sentence-transformer embeddings for chunk text and queries. Use when swapping the embedding model or debugging vector dimension mismatches in src/embeddings.py.
---

`src/embeddings.py` wraps `sentence-transformers/all-MiniLM-L6-v2` (384-dim) via a cached
`SentenceTransformer` instance. `embed_texts()` batches; `embed_query()` embeds one string.

When changing the embedding model:
- Update `EMBEDDING_MODEL_NAME` in `src/config.py` — nothing else should hardcode the model name.
- Keep `normalize_embeddings=True` so `VectorStore`'s `IndexFlatIP` continues to behave as cosine
  similarity.
- A new model's output dimension must match what you pass to `VectorStore(dimension=...)` when
  building the index in `app.py`.
