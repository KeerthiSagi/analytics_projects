"""Plotly figures. Each takes analysis results and returns a figure."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from ui.theme import (
    CONTROL_COLOR, NEUTRAL, SURFACE, TEXT, TEXT_SECONDARY, TREATMENT_COLOR, style_figure,
)
from verdict.analysis import Analysis, estimates, interval, points
from verdict.stats import players_per_group

CONTROL_NAME, TREATMENT_NAME = "Gate at level 30", "Gate at level 40"


def _zero_line(fig: go.Figure) -> None:
    fig.add_vline(x=0, line=dict(color=TEXT_SECONDARY, width=1.5, dash="6px,4px"),
                  annotation_text="No difference", annotation_position="top",
                  annotation_font=dict(color=TEXT_SECONDARY, size=12))


def estimate_chart(a: Analysis) -> go.Figure:
    """Day-7 difference under each way of counting, with its interval."""
    names = [n.replace(" (", "<br>(").replace(", ", ",<br>") for n, _ in estimates(a)]
    results = [c for _, c in estimates(a)]
    x = [c.diff * 100 for c in results]
    fig = go.Figure(go.Scatter(
        x=x, y=names, mode="markers+text",
        text=[points(c.diff) for c in results], textposition="top center",
        textfont=dict(color=TEXT, size=13), cliponaxis=False,
        marker=dict(size=12, color=TREATMENT_COLOR, line=dict(color=SURFACE, width=2)),
        error_x=dict(type="data", symmetric=False, color=NEUTRAL, thickness=2, width=0,
                     array=[(c.high - c.diff) * 100 for c in results],
                     arrayminus=[(c.diff - c.low) * 100 for c in results]),
        customdata=[[interval(c), c.n_control, c.n_treatment] for c in results],
        hovertemplate="%{text}<br>Range %{customdata[0]}<br>%{customdata[1]:,} vs "
                      "%{customdata[2]:,} players<extra></extra>",
    ))
    _zero_line(fig)
    style_figure(fig, 400)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(title_text="Percentage points",
                     range=[min(-2.2, min(c.low for c in results) * 100 - .2),
                            max(0.7, max(c.high for c in results) * 100 + .2)])
    return fig


def retention_chart(a: Analysis) -> go.Figure:
    fig = go.Figure()
    for name, color, rate in (
        (CONTROL_NAME, CONTROL_COLOR, "rate_control"), (TREATMENT_NAME, TREATMENT_COLOR, "rate_treatment"),
    ):
        values = [getattr(c, rate) * 100 for c in (a.day1, a.day7)]
        fig.add_bar(name=name, x=["Day 1", "Day 7"], y=values, width=0.16, marker_color=color,
                    offset=-0.17 if rate == "rate_control" else 0.01,
                    text=[f"{v:.1f}%" for v in values], textposition="outside",
                    textfont=dict(color=TEXT), cliponaxis=False,
                    hovertemplate="%{x}: %{y:.2f}%<extra>" + name + "</extra>")
    style_figure(fig, 340)
    fig.update_yaxes(ticksuffix="%", range=[0, 52], title_text="Players who came back")
    fig.update_xaxes(range=[-0.5, 1.5])
    return fig


def band_chart(bands: pd.DataFrame) -> go.Figure:
    """Extra players in the level 40 group, by rounds played."""
    fig = go.Figure(go.Bar(
        x=bands["rounds"], y=bands["gap"], width=0.42,
        marker_color=[TREATMENT_COLOR if g > 0 else CONTROL_COLOR for g in bands["gap"]],
        text=[f"{g:+,}".replace("-", "−") for g in bands["gap"]], textposition="outside",
        textfont=dict(color=TEXT), cliponaxis=False,
        customdata=bands[["control", "treatment"]],
        hovertemplate="%{x} rounds<br>Gate at 30: %{customdata[0]:,} players<br>"
                      "Gate at 40: %{customdata[1]:,} players<extra></extra>",
    ))
    style_figure(fig, 360)
    fig.add_hline(y=0, line=dict(color=NEUTRAL, width=1))
    fig.update_xaxes(type="category", title_text="Rounds played in the first 14 days", showgrid=False)
    spread = max(abs(bands["gap"])) * 1.25
    fig.update_yaxes(title_text="Extra players in the level 40 group", range=[-spread, spread])
    return fig


def parts_chart(a: Analysis) -> go.Figure:
    parts = [
        (f"Lower retention among players<br>with {a.cutoff}+ rounds", a.parts["after"]),
        ("More early quitters in<br>the level 40 group", a.parts["mix"]),
        (f"Lower retention among players<br>under {a.cutoff} rounds", a.parts["before"]),
    ]
    fig = go.Figure(go.Bar(
        y=[p[0] for p in parts], x=[p[1] * 100 for p in parts], orientation="h", width=0.4,
        marker_color=[TREATMENT_COLOR, NEUTRAL, NEUTRAL],
        text=[points(p[1]) for p in parts], textposition="outside", textfont=dict(color=TEXT),
        cliponaxis=False, hovertemplate="%{text}<extra></extra>",
    ))
    style_figure(fig, 260)
    low = min(p[1] for p in parts) * 100
    fig.update_xaxes(range=[low * 1.3, max(0.02, max(p[1] for p in parts) * 130)],
                     title_text="Percentage points")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


def sample_size_chart(baseline: float, effect: float, power: float, alpha: float) -> go.Figure:
    """Players per group against the smallest change the test can detect."""
    sizes = np.geomspace(0.003, 0.03, 150)
    players = [players_per_group(baseline, s, power, alpha) for s in sizes]
    chosen = players_per_group(baseline, effect, power, alpha)
    fig = go.Figure(go.Scatter(
        x=sizes * 100, y=players, mode="lines", line=dict(color=CONTROL_COLOR, width=2),
        hovertemplate="%{x:.2f} pts: %{y:,.0f} per group<extra></extra>", showlegend=False))
    fig.add_scatter(x=[effect * 100], y=[chosen], mode="markers+text", text=[f"{chosen:,}"],
                    textposition="top right", textfont=dict(color=TEXT, size=14), showlegend=False,
                    marker=dict(size=12, color=CONTROL_COLOR, line=dict(color=SURFACE, width=2)),
                    hovertemplate="Your test: %{y:,.0f} per group<extra></extra>")
    style_figure(fig, 340)
    fig.update_xaxes(title_text="Smallest change to detect, in percentage points", showgrid=False)
    fig.update_yaxes(title_text="Players per group", rangemode="tozero", tickformat="~s")
    return fig
