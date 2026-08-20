"""AI-assisted chart generation: infers chart specs from cleaned data and renders with Plotly.

Palette follows the project's data-viz skill: fixed categorical hue order (never cycled),
single-hue sequential ramp for magnitude, one axis per chart.
"""
from dataclasses import dataclass

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

CATEGORICAL_PALETTE = [
    "#2a78d6",  # blue
    "#eb6834",  # orange
    "#1baf7a",  # aqua
    "#eda100",  # yellow
    "#e87ba4",  # magenta
    "#008300",  # green
    "#4a3aa7",  # violet
    "#e34948",  # red
]
SEQUENTIAL_BLUE = ["#cde2fb", "#86b6ef", "#3987e5", "#256abf", "#104281"]

CHART_LAYOUT_DEFAULTS = dict(
    plot_bgcolor="#fcfcfb",
    paper_bgcolor="#fcfcfb",
    font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", color="#0b0b0b"),
    margin=dict(l=40, r=20, t=50, b=40),
)


@dataclass
class ChartSpec:
    title: str
    kind: str  # "bar" | "pie" | "line" | "histogram"
    x_col: str
    y_col: str | None


def infer_chart_specs(df: pd.DataFrame, max_charts: int = 4) -> list[ChartSpec]:
    """Inspect column dtypes/cardinality to propose a small set of sensible charts."""
    specs: list[ChartSpec] = []
    numeric_cols = list(df.select_dtypes(include="number").columns)
    categorical_cols = [
        c
        for c in df.columns
        if (pd.api.types.is_object_dtype(df[c]) or pd.api.types.is_string_dtype(df[c]))
        and df[c].nunique() <= 30
    ]
    date_cols = [c for c in df.columns if "date" in str(c).lower() or "time" in str(c).lower()]

    for cat_col in categorical_cols:
        if numeric_cols:
            specs.append(ChartSpec(f"{numeric_cols[0]} by {cat_col}", "bar", cat_col, numeric_cols[0]))
        if df[cat_col].nunique() <= 8:
            specs.append(ChartSpec(f"Distribution of {cat_col}", "pie", cat_col, None))
        if len(specs) >= max_charts:
            break

    if date_cols and numeric_cols and len(specs) < max_charts:
        specs.append(ChartSpec(f"{numeric_cols[0]} over {date_cols[0]}", "line", date_cols[0], numeric_cols[0]))

    if not specs and numeric_cols:
        specs.append(ChartSpec(f"Distribution of {numeric_cols[0]}", "histogram", numeric_cols[0], None))

    return specs[:max_charts]


def render_chart(df: pd.DataFrame, spec: ChartSpec) -> go.Figure:
    """Render a ChartSpec into a Plotly figure using the project's fixed palette."""
    if spec.kind == "bar":
        grouped = df.groupby(spec.x_col, as_index=False)[spec.y_col].sum()
        fig = px.bar(
            grouped, x=spec.x_col, y=spec.y_col, title=spec.title,
            color_discrete_sequence=[CATEGORICAL_PALETTE[0]],
        )
    elif spec.kind == "pie":
        counts = df[spec.x_col].value_counts().reset_index()
        counts.columns = [spec.x_col, "count"]
        fig = px.pie(
            counts, names=spec.x_col, values="count", title=spec.title,
            color_discrete_sequence=CATEGORICAL_PALETTE,
        )
    elif spec.kind == "line":
        sorted_df = df.sort_values(spec.x_col)
        fig = px.line(
            sorted_df, x=spec.x_col, y=spec.y_col, title=spec.title,
            color_discrete_sequence=[CATEGORICAL_PALETTE[0]],
        )
    else:  # histogram
        fig = px.histogram(
            df, x=spec.x_col, title=spec.title,
            color_discrete_sequence=[CATEGORICAL_PALETTE[0]],
        )

    fig.update_layout(**CHART_LAYOUT_DEFAULTS)
    return fig
