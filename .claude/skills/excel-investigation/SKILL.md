---
name: excel-investigation
description: Investigate an uploaded Excel file's structure (sheets, columns, dtypes, size) before processing. Use when debugging a file that fails validation/extraction, or when deciding how a new file's data should be cleaned.
---

Read `src/excel_processor.py` (validation + extraction) and `src/data_cleaning.py` (cleaning
report) first. To investigate a specific `.xlsx`/`.xls` file:

1. Check size/extension against `ALLOWED_EXTENSIONS`/`MAX_FILE_SIZE_BYTES` in `src/config.py`.
2. Load it with `pandas.read_excel(path, sheet_name=None)` to list every sheet and its shape.
3. For each sheet, inspect `df.dtypes`, `df.isna().sum()`, and `df.duplicated().sum()` to predict
   what `clean_sheet()` will change.
4. Never execute macros/formulas embedded in the file — pandas/openpyxl read values only, which
   this project relies on for safety.
