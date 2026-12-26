"""Shared page pieces: headers, cards, filters and charts."""

from __future__ import annotations

from contextlib import contextmanager
from html import escape

import plotly.graph_objects as go
import streamlit as st

from desk.db import Scope, build, run
from ui import theme

MONTHS = {"2016-02": "29 Feb 2016", "2016-03": "Mar 2016", "2016-04": "Apr 2016", "2016-05": "May 2016"}


@st.cache_resource(show_spinner="Loading the event log")
def database():
    return build()


@st.cache_data(show_spinner=False)
def query(name: str, scope: Scope | None = None, **params):
    return run(database(), name, scope, **params)


def _html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def page_header(title: str, subtitle: str) -> None:
    _html(
        '<div class="desk-header"><div class="desk-eyebrow">RESOLVE</div>'
        f'<h1 class="desk-title">{escape(title)}</h1>'
        f'<p class="desk-subtitle">{escape(subtitle)}</p></div>'
    )


@contextmanager
def section(title: str, caption: str, key: str):
    with st.container(border=True, key=f"desk-section-{key}"):
        st.markdown(f"#### {title}")
        st.caption(caption)
        yield


def kpi_row(cards: list[tuple[str, str, str]]) -> None:
    """Cards as (label, value, footnote)."""
    _html('<div class="desk-grid">' + "".join(
        f'<div class="desk-card"><div class="desk-kpi-label">{escape(label)}</div>'
        f'<div class="desk-kpi-value">{escape(value)}</div>'
        f'<div class="desk-kpi-foot">{escape(foot)}</div></div>'
        for label, value, foot in cards
    ) + "</div>")


def callout(title: str, body: str, tone: str = "neutral") -> None:
    _html(
        f'<div class="desk-callout {tone}"><div class="desk-callout-title">{escape(title)}</div>'
        f'<div class="desk-callout-body">{escape(body)}</div></div>'
    )


def show_chart(fig: go.Figure, key: str, height: int = 320) -> None:
    theme.style_figure(fig, height=height)
    st.plotly_chart(fig, theme=None, config=theme.PLOTLY_CONFIG, width="stretch", key=key)


def show_sql(name: str) -> None:
    from desk.db import read_sql
    with st.expander(f"SQL behind this: {name}.sql"):
        st.code(read_sql(name), language="sql")


def hours(value: float) -> str:
    """Readable duration: minutes, hours or days."""
    if value != value:
        return "n/a"
    if value < 1:
        return f"{value * 60:.0f} min"
    if value < 48:
        return f"{value:.1f} h"
    return f"{value / 24:.1f} days"


def sidebar_scope() -> Scope:
    options = database().cursor().execute(
        "SELECT assignment_group FROM incidents GROUP BY 1 ORDER BY count(*) DESC"
    ).df()["assignment_group"].tolist()
    with st.sidebar:
        _html('<div class="desk-side-label">Filters</div>')
        priorities = st.multiselect("Priority", ["1 - Critical", "2 - High", "3 - Moderate", "4 - Low"],
                                    placeholder="All", key="f_priority")
        months = st.multiselect("Month opened", list(MONTHS), format_func=MONTHS.get,
                                placeholder="All", key="f_month")
        groups = st.multiselect("Support group", options, placeholder="All", key="f_group")
        _html('<div class="desk-side-meta">Real ServiceNow incident log from an IT company, '
              'anonymised by its publishers. UCI Machine Learning Repository, CC BY 4.0.</div>')
    return Scope(tuple(sorted(priorities)), tuple(sorted(months)), tuple(sorted(groups)))


def current_scope() -> Scope:
    return st.session_state["scope"]
