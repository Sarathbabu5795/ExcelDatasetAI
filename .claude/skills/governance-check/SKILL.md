---
name: governance-check
description: Run groundedness, prompt-injection, sensitive-data, and unsafe-response checks on a generated answer. Use when adding a new governance dimension or tuning thresholds in src/governance.py.
---

`evaluate_answer()` in `src/governance.py` returns a `GovernanceResult` covering: groundedness
score (word-overlap between answer and retrieved context), source attribution, hallucination risk
bucket, prompt-injection detection (question + every retrieved chunk), sensitive-data pattern
scan, and unsafe-response keyword check. `GovernanceResult.passed` gates the UI's pass/fail badge.

Rules:
- Regex patterns for injection/sensitive-data live in `src/config.py`
  (`PROMPT_INJECTION_PATTERNS`, `SENSITIVE_DATA_PATTERNS`) — extend there, not inline in
  `governance.py`.
- Every query must be logged via `src/logging_utils.py.log_query()` with its governance result —
  never skip logging even when a check fails.
- See [[rag-evaluation]] for how governance results feed into overall answer quality scoring.
