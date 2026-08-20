"""Excel Analysis AI — Streamlit entrypoint.

Core RAG flow: Excel Upload -> Validate -> Extract -> Clean -> Chunk -> Embed -> FAISS Index
-> Data Sheet (AI charts) -> Ask AI (Retrieval -> Claude -> Answer -> Citation -> Governance
-> Evaluation, all logged) -> PDF (downloadable report).
"""
from datetime import datetime

import streamlit as st

from src.answer_agent import generate_answer
from src.chunking import chunk_dataframe
from src.config import OPENROUTER_API_KEY
from src.data_cleaning import clean_sheet
from src.charts import infer_chart_specs, render_chart
from src.embeddings import embed_texts
from src.evaluation import evaluate
from src.excel_processor import ExcelValidationError, extract_excel, validate_file
from src.governance import evaluate_answer
from src.llm_client import LLMConfigError
from src.logging_utils import log_query, read_log
from src.pdf_export import build_report
from src.retrieval import retrieve
from src.vector_store import VectorStore
from ui.components import render_citations, render_governance_badges, render_uploaded_files_panel
from ui.styles import inject_css, render_header

st.set_page_config(page_title="Excel Analysis AI", page_icon="📊", layout="wide")
inject_css(st)
render_header(
    st,
    "Excel Analysis AI",
    "Upload Excel files, clean and analyze the data, chat with an AI grounded in your data, and export a PDF report.",
)

if "files_status" not in st.session_state:
    st.session_state.files_status = []
if "sheets" not in st.session_state:
    st.session_state.sheets = []  # list of dicts: document_name, sheet_name, dataframe, report
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "qa_log" not in st.session_state:
    st.session_state.qa_log = []
if "processed" not in st.session_state:
    st.session_state.processed = False

st.markdown('<div class="card">', unsafe_allow_html=True)
uploaded_files = st.file_uploader(
    "Drag and drop Excel files here",
    type=["xlsx", "xls"],
    accept_multiple_files=True,
)
st.markdown("</div>", unsafe_allow_html=True)

if uploaded_files:
    files_status = []
    valid_files = []
    for f in uploaded_files:
        try:
            validate_file(f.name, f.size)
            files_status.append({"name": f.name, "status": "ok", "detail": ""})
            valid_files.append(f)
        except ExcelValidationError as exc:
            files_status.append({"name": f.name, "status": "error", "detail": str(exc)})
    st.session_state.files_status = files_status
    render_uploaded_files_panel(st, files_status)

    process_clicked = st.button("Process Data", type="primary", disabled=not valid_files)
    if process_clicked:
        with st.spinner("Validating, extracting, cleaning, chunking, embedding, and indexing..."):
            sheets_data = []
            all_chunks = []
            for f in valid_files:
                try:
                    f.seek(0)
                    extraction = extract_excel(f, f.name)
                except ExcelValidationError as exc:
                    st.error(str(exc))
                    continue
                for sheet in extraction.sheets:
                    cleaned_df, report = clean_sheet(sheet)
                    sheets_data.append(
                        {
                            "document_name": sheet.document_name,
                            "sheet_name": sheet.sheet_name,
                            "dataframe": cleaned_df,
                            "report": report,
                        }
                    )
                    chunks = chunk_dataframe(cleaned_df, sheet.document_name, sheet.sheet_name)
                    all_chunks.extend(chunks)

            if all_chunks:
                vectors = embed_texts([c.text for c in all_chunks])
                store = VectorStore(dimension=vectors.shape[1])
                store.add(all_chunks, vectors)
                st.session_state.vector_store = store

            st.session_state.sheets = sheets_data
            st.session_state.processed = True
        st.success(f"Processed {len(sheets_data)} sheet(s) across {len(valid_files)} file(s).")

tab_preview, tab_data_sheet, tab_ask, tab_governance, tab_pdf = st.tabs(
    ["Preview", "Data Sheet", "Ask AI", "Governance", "PDF"]
)

with tab_preview:
    if not st.session_state.sheets:
        st.info("Upload and process Excel files to see a preview here.")
    else:
        for s in st.session_state.sheets:
            st.markdown(f"**{s['document_name']} — {s['sheet_name']}**")
            st.dataframe(s["dataframe"], use_container_width=True)
            r = s["report"]
            st.caption(
                f"Rows {r.rows_before} → {r.rows_after} · "
                f"Duplicates dropped: {r.duplicate_rows_dropped} · "
                f"Empty columns dropped: {len(r.empty_columns_dropped)} · "
                f"Types coerced: {', '.join(r.columns_type_coerced) or 'none'}"
            )

with tab_data_sheet:
    if not st.session_state.sheets:
        st.info("Process your Excel files first to generate charts.")
    else:
        st.session_state.figures = []
        for s in st.session_state.sheets:
            st.markdown(f"**{s['document_name']} — {s['sheet_name']}**")
            specs = infer_chart_specs(s["dataframe"])
            if not specs:
                st.caption("No suitable columns found for automatic charting.")
                continue
            cols = st.columns(2)
            for i, spec in enumerate(specs):
                fig = render_chart(s["dataframe"], spec)
                st.session_state.figures.append(fig)
                with cols[i % 2]:
                    st.plotly_chart(fig, use_container_width=True)

with tab_ask:
    if not OPENROUTER_API_KEY:
        st.warning("OPENROUTER_API_KEY is not set. Add it to a .env file (see .env.example) to enable Ask AI.")
    elif not st.session_state.vector_store or st.session_state.vector_store.is_empty():
        st.info("Process your Excel files first to enable Q&A.")
    else:
        question = st.text_input("Ask a question about your uploaded data")
        if st.button("Ask", disabled=not question.strip()):
            with st.spinner("Retrieving context and generating a grounded answer..."):
                results = retrieve(question, st.session_state.vector_store)
                try:
                    answer = generate_answer(question, results)
                except LLMConfigError as exc:
                    st.error(str(exc))
                    answer = None
                if answer:
                    governance = evaluate_answer(question, answer.text, results)
                    evaluation = evaluate(question, answer.text, results, governance)
                    timestamp = datetime.now().isoformat()
                    log_query(timestamp, question, answer.citations, answer.text, governance, evaluation)
                    st.session_state.qa_log.append(
                        {
                            "timestamp": timestamp,
                            "query": question,
                            "answer": answer.text,
                            "sources": answer.citations,
                            "governance": governance,
                        }
                    )

        for entry in reversed(st.session_state.qa_log):
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f"**Q:** {entry['query']}")
            st.markdown(f"**A:** {entry['answer']}")
            render_citations(st, entry["sources"])
            render_governance_badges(st, entry["governance"])
            st.markdown("</div>", unsafe_allow_html=True)

with tab_governance:
    log_entries = read_log()
    if not log_entries:
        st.info("No queries logged yet. Ask a question in the Ask AI tab.")
    else:
        st.dataframe(
            [
                {
                    "timestamp": e["timestamp"],
                    "query": e["query"],
                    "groundedness": e["governance"]["groundedness_score"],
                    "hallucination_risk": e["governance"]["hallucination_risk"],
                    "injection_detected": e["governance"]["prompt_injection_detected"],
                    "sensitive_data": ", ".join(e["governance"]["sensitive_data_types_found"]) or "none",
                    "quality": e["evaluation"]["overall_quality"],
                }
                for e in log_entries
            ],
            use_container_width=True,
        )

with tab_pdf:
    if not st.session_state.sheets:
        st.info("Process your Excel files first to build a report.")
    else:
        if st.button("Generate PDF report", type="primary"):
            with st.spinner("Building PDF report..."):
                document_names = sorted({s["document_name"] for s in st.session_state.sheets})
                summary_lines = [
                    f"- {s['document_name']} / {s['sheet_name']}: {s['report'].rows_before} -> "
                    f"{s['report'].rows_after} rows, {s['report'].duplicate_rows_dropped} duplicates removed"
                    for s in st.session_state.sheets
                ]
                figures = st.session_state.get("figures", [])
                pdf_bytes = build_report(
                    document_names, "\n".join(summary_lines), figures, st.session_state.qa_log
                )
            st.success("PDF report ready.")
            st.download_button(
                "Download PDF",
                data=pdf_bytes,
                file_name="excel_analysis_report.pdf",
                mime="application/pdf",
            )
