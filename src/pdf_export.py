"""Builds a downloadable PDF report (summary, charts, Q&A log) using PyMuPDF."""
import io

import pymupdf as fitz
import plotly.graph_objects as go

PAGE_WIDTH, PAGE_HEIGHT = 595, 842  # A4 in points
MARGIN = 50


def _new_page(doc: fitz.Document) -> fitz.Page:
    return doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)


def _write_title(page: fitz.Page, text: str, y: float) -> float:
    page.insert_text((MARGIN, y), text, fontsize=18, fontname="helv", color=(0.16, 0.47, 0.84))
    return y + 28


def _write_body(page: fitz.Page, text: str, y: float, size: float = 11) -> float:
    rect = fitz.Rect(MARGIN, y, PAGE_WIDTH - MARGIN, PAGE_HEIGHT - MARGIN)
    page.insert_textbox(rect, text, fontsize=size, fontname="helv", color=(0.04, 0.04, 0.04))
    return y + size * 1.4 * (text.count("\n") + 2)


def build_report(
    document_names: list[str],
    cleaning_summary: str,
    figures: list[go.Figure],
    qa_log: list[dict],
) -> bytes:
    """Assemble the full PDF report and return its bytes."""
    doc = fitz.open()

    page = _new_page(doc)
    y = MARGIN
    y = _write_title(page, "Excel Analysis AI — Report", y)
    y = _write_body(page, "Source files:\n" + "\n".join(f"- {n}" for n in document_names), y)
    y = _write_body(page, "Data cleaning summary:\n" + cleaning_summary, y + 10)

    for fig in figures:
        png_bytes = fig.to_image(format="png", width=700, height=420, scale=2)
        page = _new_page(doc)
        y = _write_title(page, fig.layout.title.text or "Chart", MARGIN)
        img_rect = fitz.Rect(MARGIN, y, PAGE_WIDTH - MARGIN, y + 360)
        page.insert_image(img_rect, stream=png_bytes)

    if qa_log:
        page = _new_page(doc)
        y = _write_title(page, "Ask AI — Session Log", MARGIN)
        for entry in qa_log:
            block = (
                f"Q: {entry['query']}\n"
                f"A: {entry['answer']}\n"
                f"Sources: {', '.join(entry.get('sources', [])) or 'none'}\n"
                f"Groundedness: {entry.get('governance', {}).get('groundedness_score', 'n/a')}"
            )
            y = _write_body(page, block, y, size=10)
            if y > PAGE_HEIGHT - MARGIN - 60:
                page = _new_page(doc)
                y = MARGIN

    buffer = io.BytesIO()
    doc.save(buffer)
    doc.close()
    return buffer.getvalue()
