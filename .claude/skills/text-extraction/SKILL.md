---
name: text-extraction
description: Extract sheet content and metadata from a validated Excel file into DataFrames. Use when extending src/excel_processor.py to support new sheet layouts or metadata fields.
---

`extract_excel()` in `src/excel_processor.py` reads every sheet of a validated workbook via
`pandas.read_excel(file, sheet_name=None)`, skips empty sheets, and returns an `ExtractionResult`
of `SheetData(document_name, sheet_name, dataframe)`.

When extending extraction:
- Keep `document_name`/`sheet_name` attached to every `SheetData` — downstream chunking and
  citations depend on it.
- Raise `ExcelValidationError` (not a bare exception) for any unreadable/malformed workbook so the
  UI can show a clear error instead of crashing.
- Do not add support for reading embedded macros, external links, or formulas as executable code.
