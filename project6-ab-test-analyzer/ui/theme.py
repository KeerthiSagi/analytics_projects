"""Colours, page CSS and shared Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go

SURFACE = "#FFFFFF"
BORDER = "#E2E8F0"
GRID = "#EEF2F6"
TEXT = "#0F172A"
TEXT_SECONDARY = "#475569"
CONTROL_COLOR = "#257DE0"     # gate at level 30, everywhere
TREATMENT_COLOR = "#F47230"   # gate at level 40, everywhere
NEUTRAL = "#64748B"
STOP = "#B42318"
GO = "#067647"

FONT = '"Source Sans 3", "Source Sans Pro", "Segoe UI", Helvetica, Arial, sans-serif'
PLOTLY_CONFIG = {"displayModeBar": False}


def style_figure(fig: go.Figure, height: int) -> go.Figure:
    axis = dict(gridcolor=GRID, zeroline=False, linecolor=BORDER, automargin=True,
                tickfont=dict(color=TEXT_SECONDARY, size=13),
                title=dict(font=dict(color=TEXT_SECONDARY, size=13)))
    fig.update_layout(
        height=height, paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, color=TEXT, size=13), margin=dict(l=8, r=16, t=36, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=TEXT_SECONDARY)),
        hoverlabel=dict(bgcolor=SURFACE, bordercolor=BORDER, font=dict(color=TEXT, size=13)),
        barcornerradius=4,
    )
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


CSS = f"""
<style>
.block-container {{ max-width: 1120px; padding-top: 3.25rem; padding-bottom: 3rem; }}
h1 {{ font-size: 2.1rem !important; line-height: 1.2 !important; }}
h3 {{ font-size: 1.4rem !important; }}
[class*="st-key-card"] {{ background: {SURFACE}; }}
.verdict-banner {{
  background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px;
  padding: 1.4rem 1.6rem; margin: 0.25rem 0 1rem 0;
}}
.verdict-pill {{
  display: inline-block; color: #FFFFFF; font-weight: 700; font-size: 0.9rem;
  padding: 0.2rem 0.75rem; border-radius: 6px; margin-bottom: 0.7rem;
}}
.verdict-banner h2 {{ font-size: 1.75rem; line-height: 1.25; padding: 0; margin: 0 0 0.5rem 0; color: {TEXT}; }}
.verdict-banner p {{ color: {TEXT_SECONDARY}; font-size: 1.05rem; line-height: 1.55; margin: 0; max-width: 46rem; }}
[data-testid="stMetric"] {{
  background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px; padding: 0.9rem 1rem;
}}
</style>
"""
