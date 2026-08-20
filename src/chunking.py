"""Chunk cleaned table data into retrievable text blocks, preserving source metadata."""
from dataclasses import dataclass

import pandas as pd

from src.config import CHUNK_ROW_SIZE


@dataclass
class Chunk:
    chunk_id: str
    document_name: str
    sheet_name: str
    page_number: int  # 1-indexed row-block number within the sheet, PDF-style pagination
    text: str


def _rows_to_text(df: pd.DataFrame, start: int, end: int) -> str:
    block = df.iloc[start:end]
    lines = [", ".join(str(c) for c in df.columns)]
    for _, row in block.iterrows():
        lines.append(", ".join(str(v) for v in row.tolist()))
    return "\n".join(lines)


def chunk_dataframe(df: pd.DataFrame, document_name: str, sheet_name: str) -> list[Chunk]:
    """Split a DataFrame into fixed-size row blocks, each becoming one retrievable chunk."""
    chunks: list[Chunk] = []
    n_rows = len(df)
    if n_rows == 0:
        return chunks

    for i, start in enumerate(range(0, n_rows, CHUNK_ROW_SIZE), start=1):
        end = min(start + CHUNK_ROW_SIZE, n_rows)
        text = _rows_to_text(df, start, end)
        chunk_id = f"{document_name}::{sheet_name}::chunk-{i}"
        chunks.append(
            Chunk(
                chunk_id=chunk_id,
                document_name=document_name,
                sheet_name=sheet_name,
                page_number=i,
                text=text,
            )
        )
    return chunks
