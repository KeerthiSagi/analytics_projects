"""Cached data and the sidebar settings shared by every page."""

from __future__ import annotations

import streamlit as st

from verdict.analysis import Analysis, analyse
from verdict.data import load_data


@st.cache_data(show_spinner="Loading the experiment…")
def get_data():
    return load_data()


@st.cache_data(show_spinner=False)
def get_analysis(confidence: float, remove_outlier: bool) -> Analysis:
    return analyse(get_data(), confidence=confidence, remove_outlier=remove_outlier)


def current_analysis() -> Analysis:
    return get_analysis(st.session_state.get("confidence", 0.95),
                        st.session_state.get("remove_outlier", False))


def render_sidebar() -> None:
    with st.sidebar:
        st.selectbox("Confidence level", [0.90, 0.95, 0.99], index=1, key="confidence",
                     format_func=lambda v: f"{v:.0%}")
        st.toggle("Leave out the extreme player", key="remove_outlier",
                  help="One player is recorded with 49,854 rounds in 14 days. The next highest has 2,961.")
        st.caption("Data: a real test on 90,189 players of the mobile game Cookie Cats.")
