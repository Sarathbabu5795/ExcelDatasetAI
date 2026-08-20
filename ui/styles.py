"""Injected CSS for a clean white/light corporate theme with blue accents."""

CUSTOM_CSS = """
<style>
:root {
    --accent: #2a78d6;
    --accent-dark: #184f95;
    --surface: #ffffff;
    --page: #f9f9f7;
    --border: rgba(11,11,11,0.08);
    --text-primary: #0b0b0b;
    --text-secondary: #52514e;
}

.stApp { background-color: var(--page); }

.app-header {
    background: linear-gradient(90deg, var(--accent) 0%, var(--accent-dark) 100%);
    padding: 1.1rem 1.6rem;
    border-radius: 14px;
    color: white;
    margin-bottom: 1.4rem;
    box-shadow: 0 4px 14px rgba(24,79,149,0.18);
}
.app-header h1 { margin: 0; font-size: 1.5rem; font-weight: 700; }
.app-header p { margin: 0.2rem 0 0 0; opacity: 0.9; font-size: 0.92rem; }

.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.1rem 1.3rem;
    box-shadow: 0 1px 3px rgba(11,11,11,0.05);
    margin-bottom: 1rem;
}

.status-badge {
    display: inline-block;
    padding: 0.15rem 0.6rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
}
.status-ok { background: #e6f6ec; color: #0ca30c; }
.status-error { background: #fdeceb; color: #d03b3b; }
.status-pending { background: #eaf1fb; color: var(--accent); }

.citation-chip {
    display: inline-block;
    background: #eaf1fb;
    color: var(--accent-dark);
    border-radius: 8px;
    padding: 0.15rem 0.55rem;
    font-size: 0.78rem;
    margin: 0.15rem 0.25rem 0.15rem 0;
}
</style>
"""


def inject_css(st) -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header(st, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="app-header"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
