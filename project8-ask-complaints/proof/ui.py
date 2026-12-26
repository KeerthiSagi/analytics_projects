"""Page styling, charts and the shared engine."""

from __future__ import annotations

import datetime as dt
import json
import threading
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import data
from .answer import Answer, Engine, caveats
from .llm import LLM

ROOT = Path(__file__).resolve().parent.parent
SURFACE, BORDER, GRID = "#FFFFFF", "#E2E8F0", "#EEF2F6"
TEXT, TEXT_SECONDARY, ACCENT = "#0F172A", "#475569", "#0F766E"
PER_VISITOR = 8        # new questions one visitor can ask
PER_DAY = 45           # new questions for everyone together; the free plan allows about 100 AI calls a day

CSS = f"""
<style>
.block-container {{ padding-top: 2.5rem; max-width: 1080px; }}
.proof-reading {{ color: {TEXT_SECONDARY}; font-size: 1.05rem; margin: 0 0 0.75rem 0; }}
.proof-quote {{
  background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px; padding: 0.9rem 1.1rem; margin-bottom: 0.7rem;
}}
.proof-quote q {{ font-size: 1.05rem; line-height: 1.5; color: {TEXT}; }}
.proof-quote div {{ color: {TEXT_SECONDARY}; font-size: 0.9rem; margin-top: 0.4rem; }}
[data-testid="stMetric"] {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px; padding: 0.9rem 1rem; }}
</style>
"""


@st.cache_resource(show_spinner="Loading 46,230 complaints…")
def engine() -> Engine:
    return Engine()


def llm() -> LLM:
    def secret(name: str) -> str:
        try:
            return str(st.secrets.get(name, ""))
        except FileNotFoundError:       # no secrets file at all
            return ""
    return LLM(secret("LLM_API_KEY"), secret("LLM_BASE_URL"), secret("LLM_MODEL"))


class Shared:
    """Answers already given and today's count, shared by all visitors."""

    def __init__(self):
        self.lock = threading.Lock()
        self.answers: dict[str, Answer] = {}
        self.day, self.used = None, 0

    def take_one(self) -> bool:
        with self.lock:
            today = dt.datetime.now(dt.timezone.utc).date()
            if today != self.day:
                self.day, self.used = today, 0
            if self.used >= PER_DAY:
                return False
            self.used += 1
            return True

    def keep(self, key: str, answer: Answer) -> None:
        with self.lock:
            if len(self.answers) >= 300:
                self.answers.pop(next(iter(self.answers)))
            self.answers[key] = answer


@st.cache_resource
def shared() -> Shared:
    return Shared()


@st.cache_data
def saved_examples() -> list[dict]:
    return json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))


def replay(example: dict) -> Answer:
    """A saved example: the AI's own SQL or summary, with the numbers worked out again now."""
    e = engine()
    if example["kind"] == "numbers":
        table = data.run_sql(e.con, example["sql"])
        return Answer(example["question"], "numbers", example["reading"], example["sql"], table,
                      warnings=caveats(example["question"], example["sql"], table))
    if example["kind"] == "stories":
        rows = e.con.cursor().execute("SELECT * FROM complaints WHERE complaint_id IN (SELECT unnest(?))",
                                      [example["sources"]]).df()
        rows = rows.set_index("complaint_id").loc[example["sources"]].reset_index()
        return Answer(example["question"], "stories", example["reading"], summary=example["summary"],
                      points=example["points"], sources=rows, dropped_quotes=example["dropped_quotes"])
    return Answer(example["question"], "cannot_answer", example["reading"])


def nice(name: str) -> str:
    text = str(name).replace("_pct", " (%)").replace("_", " ").strip()
    return text[:1].upper() + text[1:]


def chart(table: pd.DataFrame) -> go.Figure | None:
    """A bar or line when the result is a list of names or dates with one number. Otherwise nothing."""
    if not 2 <= len(table) <= 100 or len(table.columns) != 2:
        return None
    label, value = table.columns
    if not pd.api.types.is_numeric_dtype(table[value]) or table[value].isna().any() or table[label].duplicated().any():
        return None
    if pd.api.types.is_datetime64_any_dtype(table[label]):
        ordered = table.sort_values(label)
        fig = go.Figure(go.Scatter(x=ordered[label], y=ordered[value], mode="lines+markers",
                                   line=dict(color=ACCENT, width=2), marker=dict(size=7),
                                   hovertemplate="%{x|%d %b %Y}<br><b>%{y:,}</b><extra></extra>"))
        fig.update_yaxes(rangemode="tozero")
        height = 320
    elif not pd.api.types.is_numeric_dtype(table[label]) and len(table) <= 20:
        names = [t if len(t) <= 48 else t[:47] + "…" for t in table[label].fillna("(unknown)").astype(str)]
        if len(set(names)) < len(names):
            return None
        fig = go.Figure(go.Bar(x=table[value], y=names, orientation="h", marker_color=ACCENT,
                               text=[f"{v:,.10g}" for v in table[value]], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}<br><b>%{x:,}</b><extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(visible=False)
        height = 70 + 38 * len(table)
    else:
        return None
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=TEXT, size=14), margin=dict(l=8, r=60, t=30, b=8), barcornerradius=4,
                      title=dict(text=nice(value), font=dict(size=14, color=TEXT_SECONDARY)), bargap=0.35)
    fig.update_xaxes(gridcolor=GRID, automargin=True, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, automargin=True, zeroline=False, showgrid=pd.api.types.is_datetime64_any_dtype(table[label]))
    return fig
