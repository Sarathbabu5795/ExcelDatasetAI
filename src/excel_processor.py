"""Excel Processor Agent: validates uploaded files and extracts sheet content + metadata."""
from dataclasses import dataclass, field
from pathlib import Path
from typing import BinaryIO

import pandas as pd

from src.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES


class ExcelValidationError(Exception):
    """Raised when an uploaded file fails validation."""


@dataclass
class SheetData:
    document_name: str
    sheet_name: str
    dataframe: pd.DataFrame


@dataclass
class ExtractionResult:
    document_name: str
    sheets: list[SheetData] = field(default_factory=list)


def validate_file(filename: str, size_bytes: int) -> None:
    """Validate file extension and size before any parsing happens.

    Raises ExcelValidationError with a user-facing reason on failure.
    """
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ExcelValidationError(
            f"Unsupported file type '{ext}'. Only {', '.join(sorted(ALLOWED_EXTENSIONS))} are allowed."
        )
    if size_bytes <= 0:
        raise ExcelValidationError("File is empty.")
    if size_bytes > MAX_FILE_SIZE_BYTES:
        raise ExcelValidationError(
            f"File exceeds the {MAX_FILE_SIZE_BYTES // (1024 * 1024)}MB size limit."
        )


def extract_excel(file: BinaryIO, filename: str) -> ExtractionResult:
    """Extract every sheet of a validated Excel file into DataFrames with metadata.

    `file` must be a file-like object (e.g. Streamlit's UploadedFile) already validated
    via `validate_file`.
    """
    try:
        sheets = pd.read_excel(file, sheet_name=None, engine=None)
    except Exception as exc:  # malformed workbook, unreadable content, etc.
        raise ExcelValidationError(f"Could not read '{filename}': {exc}") from exc

    if not sheets:
        raise ExcelValidationError(f"'{filename}' contains no readable sheets.")

    result = ExtractionResult(document_name=filename)
    for sheet_name, df in sheets.items():
        if df.empty:
            continue
        result.sheets.append(SheetData(document_name=filename, sheet_name=sheet_name, dataframe=df))

    if not result.sheets:
        raise ExcelValidationError(f"'{filename}' has no non-empty sheets.")

    return result
