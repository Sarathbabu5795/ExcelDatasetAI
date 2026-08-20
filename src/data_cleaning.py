"""Data cleaning: dedupe, null handling, and type coercion with a human-readable report."""
from dataclasses import dataclass, field

import pandas as pd

from src.excel_processor import SheetData


@dataclass
class CleaningReport:
    sheet_name: str
    document_name: str
    rows_before: int
    rows_after: int
    duplicate_rows_dropped: int
    columns_type_coerced: list[str] = field(default_factory=list)
    empty_columns_dropped: list[str] = field(default_factory=list)
    null_cells_filled: int = 0


def clean_sheet(sheet: SheetData) -> tuple[pd.DataFrame, CleaningReport]:
    """Clean a single sheet's DataFrame: drop empty columns/dupes, coerce numeric-looking
    object columns, and fill remaining nulls with a neutral placeholder.
    """
    df = sheet.dataframe.copy()
    rows_before = len(df)

    empty_columns_dropped = [c for c in df.columns if df[c].isna().all()]
    if empty_columns_dropped:
        df = df.drop(columns=empty_columns_dropped)

    duplicate_rows_dropped = int(df.duplicated().sum())
    df = df.drop_duplicates()

    columns_type_coerced: list[str] = []
    for col in df.columns:
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            coerced = pd.to_numeric(df[col], errors="coerce")
            if coerced.notna().sum() >= 0.8 * df[col].notna().sum() and df[col].notna().any():
                df[col] = coerced
                columns_type_coerced.append(str(col))

    null_cells_before = int(df.isna().sum().sum())
    numeric_cols = df.select_dtypes(include="number").columns
    text_cols = df.columns.difference(numeric_cols)
    if len(numeric_cols):
        df[numeric_cols] = df[numeric_cols].fillna(0)
    if len(text_cols):
        df[text_cols] = df[text_cols].fillna("N/A")

    report = CleaningReport(
        sheet_name=sheet.sheet_name,
        document_name=sheet.document_name,
        rows_before=rows_before,
        rows_after=len(df),
        duplicate_rows_dropped=duplicate_rows_dropped,
        columns_type_coerced=columns_type_coerced,
        empty_columns_dropped=[str(c) for c in empty_columns_dropped],
        null_cells_filled=null_cells_before,
    )
    return df, report
