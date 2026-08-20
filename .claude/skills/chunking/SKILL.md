---
name: chunking
description: Split a cleaned DataFrame into retrievable row-block chunks. Use when tuning chunk size or the text format fed to embeddings in src/chunking.py.
---

`chunk_dataframe()` in `src/chunking.py` splits a DataFrame into `CHUNK_ROW_SIZE`-row blocks
(`src/config.py`), rendering each block as a comma-joined text table with a header row. Each
chunk is a `Chunk(chunk_id, document_name, sheet_name, page_number, text)`.

When changing chunking strategy:
- `chunk_id` must stay unique and deterministic: `f"{document_name}::{sheet_name}::chunk-{i}"`.
- `page_number` is the 1-indexed block number within the sheet — it's what citations show to the
  user, so keep it human-readable.
- Larger chunks reduce retrieval precision but give the LLM more row context; tune
  `CHUNK_ROW_SIZE` rather than hardcoding a new value here.
