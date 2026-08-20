"""Reusable Streamlit UI components: status badges, file panel, governance badges."""


def status_badge(st, label: str, status: str) -> None:
    """status: 'ok' | 'error' | 'pending'"""
    css_class = {"ok": "status-ok", "error": "status-error", "pending": "status-pending"}[status]
    st.markdown(
        f'<span class="status-badge {css_class}">{label}</span>', unsafe_allow_html=True
    )


def render_uploaded_files_panel(st, files_status: list[dict]) -> None:
    """files_status: list of {"name": str, "status": "ok"|"error", "detail": str}"""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("**Uploaded files**")
    for f in files_status:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f["name"])
        with col2:
            status_badge(st, "Valid" if f["status"] == "ok" else "Error", f["status"])
        if f["status"] == "error":
            st.caption(f["detail"])
    st.markdown("</div>", unsafe_allow_html=True)


def render_citations(st, citations: list[str]) -> None:
    if not citations:
        st.caption("No sources available.")
        return
    chips = "".join(f'<span class="citation-chip">{c}</span>' for c in citations)
    st.markdown(chips, unsafe_allow_html=True)


def render_governance_badges(st, governance) -> None:
    ok = governance.passed
    status_badge(st, "Governance passed" if ok else "Governance flagged", "ok" if ok else "error")
    st.caption(
        f"Groundedness: {governance.groundedness_score} · "
        f"Hallucination risk: {governance.hallucination_risk} · "
        f"Injection detected: {governance.prompt_injection_detected} · "
        f"Sensitive data: {', '.join(governance.sensitive_data_types_found) or 'none'}"
    )
