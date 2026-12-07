"""Shared helpers for the dashboard: data loading, filters and chart styling."""
import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "app" / "jobs_app.parquet"
META_FILE = ROOT / "data" / "app" / "meta.json"
TABLES_DIR = ROOT / "reports" / "tables"

EXP_ORDER = ["Internship", "Entry level", "Associate", "Mid-Senior level",
             "Director", "Executive", "Not specified"]

BLUE, TEAL, ORANGE, PURPLE, GREEN, ROSE = "#2878B5", "#35A79C", "#E09F3E", "#7A6FAC", "#3D9970", "#B56576"
TEMPLATE = "plotly_white"


# ------------------------------------------------------------------ loading
@st.cache_data(show_spinner="Loading data ...")
def load_data():
    if not DATA_FILE.exists():
        return None
    data = pd.read_parquet(DATA_FILE)
    data["salary_usd"] = data["salary_usd"].astype("float64")   # plain float64 draws reliably in every chart
    return data


@st.cache_data
def load_meta():
    return json.loads(META_FILE.read_text(encoding="utf-8"))


def read_table(name):
    """Read one of the summary tables written by notebook 02 (None if missing)."""
    path = TABLES_DIR / f"{name}.csv"
    return pd.read_csv(path) if path.exists() else None


def skill_columns(df):
    return [c for c in df.columns if c.startswith("skill_")]


def skill_name(col):
    return col[len("skill_"):]


# ------------------------------------------------------------------ filters
def apply_filters(df, f):
    mask = np.ones(len(df), dtype=bool)
    if f["families"]:
        mask &= df["job_family"].isin(f["families"]).to_numpy()
    if f["experience"]:
        mask &= df["experience"].isin(f["experience"]).to_numpy()
    if f["work_types"]:
        mask &= df["work_type"].isin(f["work_types"]).to_numpy()
    if f["states"]:
        mask &= df["state"].isin(f["states"]).to_numpy()
    if f["remote"] == "Remote allowed":
        mask &= (df["remote"] == 1).to_numpy()
    elif f["remote"] == "Not marked as remote":
        mask &= (df["remote"] == 0).to_numpy()
    if f["skills"]:
        flags = df[["skill_" + s for s in f["skills"]]].to_numpy() == 1
        mask &= flags.all(axis=1) if f["match"] == "All of them" else flags.any(axis=1)
    return df[mask]


# ------------------------------------------------------------------ formatting
def money(x):
    if x is None or pd.isna(x):
        return "n/a"
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def money_k(x):
    """Compact dollars: 52500 -> $52.5k, 125000 -> $125k."""
    if x is None or pd.isna(x):
        return "n/a"
    v = f"{x / 1000:,.1f}".rstrip("0").rstrip(".")
    return f"${v}k"


def ordered_experience(series_or_index):
    present = set(series_or_index)
    return [e for e in EXP_ORDER if e in present]


# ------------------------------------------------------------------ charts
_PLOTLY_HAS_WIDTH = "width" in inspect.signature(st.plotly_chart).parameters


def show(fig, **kwargs):
    """Show a Plotly figure at full column width on old and new Streamlit versions."""
    if _PLOTLY_HAS_WIDTH:
        st.plotly_chart(fig, width="stretch", **kwargs)
    else:
        st.plotly_chart(fig, use_container_width=True, **kwargs)


def style(fig, height=None):
    fig.update_layout(template=TEMPLATE, margin=dict(l=10, r=10, t=55, b=10),
                      title_font_size=17, legend_title_text="")
    if height:
        fig.update_layout(height=height)
    return fig


def hbar(series, title, xlabel="Number of postings", color=BLUE, fmt="%{text:,}"):
    """Horizontal bars for a Series (index = labels). The largest value ends up on top."""
    s = series.sort_values()
    fig = px.bar(x=s.to_numpy(), y=[str(i) for i in s.index], orientation="h",
                 title=title, labels={"x": xlabel, "y": ""}, text=s.to_numpy())
    fig.update_traces(marker_color=color, texttemplate=fmt, textposition="outside", cliponaxis=False)
    return style(fig, height=max(320, 30 * len(s) + 130))


def vbar(series, title, ylabel="Number of postings", color=BLUE, fmt="%{text:,}"):
    fig = px.bar(x=[str(i) for i in series.index], y=series.to_numpy(), title=title,
                 labels={"x": "", "y": ylabel}, text=series.to_numpy())
    fig.update_traces(marker_color=color, texttemplate=fmt, textposition="outside", cliponaxis=False)
    return style(fig, height=420)


def heatmap(matrix, title, scale="Blues", fmt=".0f", height=None):
    fig = px.imshow(matrix, text_auto=fmt, aspect="auto", color_continuous_scale=scale, title=title)
    fig.update_xaxes(side="bottom", tickangle=-40)
    return style(fig, height=height or max(380, 34 * len(matrix) + 160))


def jaccard_matrix(flags):
    """Pairwise Jaccard index for a DataFrame of 0/1 columns."""
    x = flags.to_numpy().astype(float)
    inter = x.T @ x
    counts = np.diag(inter)
    union = counts[:, None] + counts[None, :] - inter
    return pd.DataFrame(inter / np.where(union == 0, 1, union), index=flags.columns, columns=flags.columns), inter


def small_sample_note(n, minimum=30):
    if n < minimum:
        st.warning(f"Only {n:,} postings match the current filters, so results here are unreliable.")
        return True
    return False
