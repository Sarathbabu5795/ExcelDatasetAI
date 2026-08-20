import pandas as pd

from src.chunking import chunk_dataframe


def test_chunk_dataframe_preserves_metadata():
    df = pd.DataFrame({"a": range(45), "b": range(45)})
    chunks = chunk_dataframe(df, "report.xlsx", "Sheet1")

    assert len(chunks) == 3  # 45 rows / 20 per chunk -> 3 chunks
    for i, chunk in enumerate(chunks, start=1):
        assert chunk.document_name == "report.xlsx"
        assert chunk.sheet_name == "Sheet1"
        assert chunk.page_number == i
        assert chunk.chunk_id == f"report.xlsx::Sheet1::chunk-{i}"
        assert "a, b" in chunk.text


def test_chunk_dataframe_empty_returns_no_chunks():
    df = pd.DataFrame()
    assert chunk_dataframe(df, "empty.xlsx", "Sheet1") == []
