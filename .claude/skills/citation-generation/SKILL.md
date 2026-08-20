---
name: citation-generation
description: Format source citations for a generated answer from the chunks actually retrieved. Use when changing citation format shown in the Ask AI tab or the PDF report.
---

Citations are built in `generate_answer()` (`src/answer_agent.py`) as
`f"{document_name} / {sheet_name} / block {page_number}"` — one per retrieved `SearchResult`, in
the same order the LLM was shown them (referenced as `[Source N]` in the answer text).

Rules:
- Never fabricate a citation for a source not present in `results` — this is a hard guardrail from
  CLAUDE.md ("Do not silently invent citations").
- The UI renders citations via `ui/components.py`'s `render_citations()`; the PDF report embeds
  them in the Q&A log section of `src/pdf_export.py`. Keep the format consistent across both.
