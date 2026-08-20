---
name: rag-evaluation
description: Score a Q&A turn's overall RAG quality (retrieval count, citation coverage, relevance). Use when adding a new evaluation metric or changing quality thresholds in src/evaluation.py.
---

`evaluate()` in `src/evaluation.py` takes the question, answer text, retrieved results, and the
`GovernanceResult` (see [[governance-check]]) and returns an `EvaluationResult` with
`retrieval_count`, `citation_coverage`, `answer_relevance`, and an `overall_quality` bucket
("good"/"fair"/"poor").

Rules:
- If `governance.passed` is False, `overall_quality` must be "poor" regardless of other scores —
  governance failures always dominate.
- Keep this dependency-free (no extra ML libraries) — it's a lightweight proxy, not a full RAG
  eval framework, unless the user explicitly asks to upgrade it.
- Every new metric added here should also appear in the Governance tab table in `app.py` and the
  logged entry in `src/logging_utils.py`.
