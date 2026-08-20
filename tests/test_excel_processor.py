import io

import pandas as pd
import pytest

from src.excel_processor import ExcelValidationError, extract_excel, validate_file


def _make_xlsx_bytes(df: pd.DataFrame) -> io.BytesIO:
    buf = io.BytesIO()
    df.to_excel(buf, index=False, sheet_name="Sheet1")
    buf.seek(0)
    return buf


def test_validate_file_rejects_bad_extension():
    with pytest.raises(ExcelValidationError):
        validate_file("data.csv", 100)


def test_validate_file_rejects_oversized_file():
    with pytest.raises(ExcelValidationError):
        validate_file("data.xlsx", 26 * 1024 * 1024)


def test_validate_file_accepts_valid_xlsx():
    validate_file("data.xlsx", 1024)  # should not raise


def test_extract_excel_reads_sheets_and_metadata():
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    buf = _make_xlsx_bytes(df)
    result = extract_excel(buf, "sample.xlsx")
    assert result.document_name == "sample.xlsx"
    assert len(result.sheets) == 1
    assert result.sheets[0].sheet_name == "Sheet1"
    assert list(result.sheets[0].dataframe.columns) == ["a", "b"]


def test_extract_excel_raises_on_all_empty_sheets():
    df = pd.DataFrame()
    buf = _make_xlsx_bytes(df)
    with pytest.raises(ExcelValidationError):
        extract_excel(buf, "empty.xlsx")
