---
name: retrieval
description: Retrieve the top-k relevant chunks for a user question. Use when tuning top_k or debugging empty/irrelevant retrieval results in src/retrieval.py.
---

`retrieve()` in `src/retrieval.py` embeds the query via `embed_query()` and calls
`VectorStore.search()`, returning `[]` for a blank query or an empty store instead of erroring.

When debugging poor retrieval:
- Check chunk text quality first (see [[chunking]]) — bad chunk text is the most common cause of
  irrelevant results, not the retrieval code itself.
- `TOP_K_RETRIEVAL` in `src/config.py` controls how many chunks reach `answer_agent.py`; raising it
  gives the LLM more context but dilutes groundedness scoring in `src/governance.py`.
