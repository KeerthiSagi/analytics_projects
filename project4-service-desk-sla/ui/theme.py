"""Midnight-blue design tokens, page CSS, and the Plotly template.

The native theme lives in .streamlit/config.toml. The CSS here only adds
what config cannot express (cards, typography, spacing) and repeats the
core colors so the look holds even if another config takes precedence.
"""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

# ------------------------------------------------------------------
# Tokens
# ------------------------------------------------------------------

BACKGROUND = "#080F20"
SIDEBAR = "#0D1930"
CARD = "#142440"
CARD_RAISED = "#1A2D4F"
BORDER = "#253B5B"
ACCENT = "#4F8CFF"
POSITIVE = "#34D399"
NEGATIVE = "#FB7185"
WARNING = "#FBBF24"
TEXT = "#F1F5F9"
TEXT_SECONDARY = "#94A3B8"
TEXT_MUTED = "#7C8DA6"
GRID = "rgba(148, 163, 184, 0.12)"

# Fixed categorical order (validated dark steps from the dataviz reference
# palette; slot 1 is the brand accent). Assign in order, never cycle.
CATEGORICAL = [ACCENT, "#d95926", "#199e70", "#c98500", "#d55181", "#008300", "#9085e9", "#e66767"]

# Neutral for "comparison period" / totals in charts.
NEUTRAL = "#64748B"

FONT_STACK = (
    '"Inter", "Source Sans 3", -apple-system, BlinkMacSystemFont, "Segoe UI", '
    "Roboto, Helvetica, Arial, sans-serif"
)

# ------------------------------------------------------------------
# Plotly
# ------------------------------------------------------------------

TEMPLATE_NAME = "desk_dark"


def _build_template() -> go.layout.Template:
    axis = dict(
        gridcolor=GRID,
        zerolinecolor=BORDER,
        linecolor=BORDER,
        tickcolor=BORDER,
        tickfont=dict(color=TEXT_SECONDARY, size=12),
        title=dict(font=dict(color=TEXT_SECONDARY, size=12)),
        automargin=True,
    )
    return go.layout.Template(
        layout=dict(
            # Explicit card colour: Streamlit fills transparent chart
            # backgrounds with its own theme colours.
            paper_bgcolor=CARD,
            plot_bgcolor=CARD,
            font=dict(family=FONT_STACK, color=TEXT, size=13),
            title=dict(font=dict(size=15, color=TEXT), x=0, xanchor="left"),
            colorway=CATEGORICAL,
            xaxis={**axis, "showgrid": False},
            yaxis={**axis, "showgrid": True},
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font=dict(color=TEXT_SECONDARY, size=12),
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
            ),
            hoverlabel=dict(
                bgcolor=SIDEBAR,
                bordercolor=BORDER,
                font=dict(color=TEXT, family=FONT_STACK, size=12),
            ),
            hovermode="x unified",
            margin=dict(l=8, r=8, t=40, b=8),
            bargap=0.35,
        )
    )


pio.templates[TEMPLATE_NAME] = _build_template()


def style_figure(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply the RESOLVE template and standard sizing to a figure.

    Backgrounds are also set directly on the figure: Streamlit fills in any
    background the figure itself leaves unset, ignoring template values.
    """
    fig.update_layout(template=TEMPLATE_NAME, height=height, paper_bgcolor=CARD, plot_bgcolor=CARD)
    return fig


# Passed to st.plotly_chart: hide the Plotly logo and keep the toolbar lean.
PLOTLY_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "toggleSpikelines"],
}


# ------------------------------------------------------------------
# Page CSS
# ------------------------------------------------------------------

CSS = f"""
<style>
:root {{
  --desk-bg: {BACKGROUND};
  --desk-sidebar: {SIDEBAR};
  --desk-card: {CARD};
  --desk-card-raised: {CARD_RAISED};
  --desk-border: {BORDER};
  --desk-accent: {ACCENT};
  --desk-positive: {POSITIVE};
  --desk-negative: {NEGATIVE};
  --desk-warning: {WARNING};
  --desk-text: {TEXT};
  --desk-text-2: {TEXT_SECONDARY};
  --desk-text-3: {TEXT_MUTED};
}}

/* ---------- Surfaces ---------- */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
  background: var(--desk-bg);
  color: var(--desk-text);
}}
[data-testid="stSidebar"] {{
  background: var(--desk-sidebar);
  border-right: 1px solid var(--desk-border);
}}
.block-container {{
  padding-top: 3.5rem;
  padding-bottom: 3rem;
  max-width: 1400px;
}}

/* ---------- Typography ---------- */
h1, h2, h3, h4 {{ color: var(--desk-text); letter-spacing: -0.01em; }}
[data-testid="stCaptionContainer"], .stCaption {{ color: var(--desk-text-2); opacity: 1; }}
[data-testid="stCaptionContainer"] p {{ color: var(--desk-text-2); }}

/* ---------- Section cards (containers created by components.section) ---------- */
[class*="st-key-desk-section"] {{
  background: var(--desk-card);
  border-color: var(--desk-border) !important;
  border-radius: 12px;
  padding: 1.1rem 1.2rem 0.6rem 1.2rem;
}}

/* ---------- Inputs (backup for the native theme) ---------- */
[data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-baseweb="base-input"] {{
  background-color: var(--desk-card);
  border-color: var(--desk-border);
}}
[data-baseweb="popover"] ul, [data-baseweb="menu"] {{
  background-color: var(--desk-card-raised);
}}
[data-baseweb="tag"] {{
  background-color: rgba(79, 140, 255, 0.18) !important;
  color: var(--desk-text) !important;
}}
[data-baseweb="tag"] span {{ color: var(--desk-text) !important; }}

/* ---------- Expander ---------- */
[data-testid="stExpander"] details {{
  background: var(--desk-card);
  border-color: var(--desk-border);
}}

/* ---------- Custom components ---------- */
.desk-eyebrow {{
  color: var(--desk-accent);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin-bottom: 0.25rem;
}}
.desk-title {{
  font-size: 1.85rem;
  font-weight: 700;
  line-height: 1.2;
  margin: 0 0 0.35rem 0;
  color: var(--desk-text);
}}
.desk-subtitle {{
  color: var(--desk-text-2);
  font-size: 0.98rem;
  max-width: 62rem;
  margin: 0;
}}
.desk-header {{ margin-bottom: 1.25rem; }}

.desk-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 0.9rem;
  margin: 0.25rem 0 1rem 0;
}}
.desk-card {{
  background: var(--desk-card);
  border: 1px solid var(--desk-border);
  border-radius: 12px;
  padding: 1rem 1.1rem;
  min-width: 0;
}}
.desk-kpi-label {{
  color: var(--desk-text-2);
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}}
.desk-kpi-value {{
  color: var(--desk-text);
  font-size: 1.7rem;
  font-weight: 700;
  line-height: 1.25;
  margin-top: 0.3rem;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}}
.desk-kpi-delta {{
  font-size: 0.86rem;
  margin-top: 0.35rem;
  font-variant-numeric: tabular-nums;
}}
.desk-kpi-foot {{
  color: var(--desk-text-3);
  font-size: 0.78rem;
  margin-top: 0.3rem;
}}
.desk-tone-positive {{ color: var(--desk-positive); }}
.desk-tone-negative {{ color: var(--desk-negative); }}
.desk-tone-neutral  {{ color: var(--desk-text-2); }}
.desk-tone-caution  {{ color: var(--desk-warning); }}

.desk-card.desk-flag {{ border-color: rgba(251, 191, 36, 0.55); }}
.desk-badge {{
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  padding: 0.1rem 0.45rem;
  border-radius: 999px;
  margin-left: 0.4rem;
  vertical-align: middle;
  background: rgba(251, 191, 36, 0.14);
  color: var(--desk-warning);
}}

.desk-callout {{
  background: var(--desk-card);
  border: 1px solid var(--desk-border);
  border-left: 3px solid var(--desk-accent);
  border-radius: 10px;
  padding: 0.85rem 1rem;
  margin: 0.5rem 0;
}}
.desk-callout.positive {{ border-left-color: var(--desk-positive); }}
.desk-callout.negative {{ border-left-color: var(--desk-negative); }}
.desk-callout.caution  {{ border-left-color: var(--desk-warning); }}
.desk-callout-title {{ font-weight: 600; color: var(--desk-text); margin-bottom: 0.2rem; }}
.desk-callout-body  {{ color: var(--desk-text-2); font-size: 0.93rem; line-height: 1.5; }}

.desk-empty {{
  background: var(--desk-card);
  border: 1px dashed var(--desk-border);
  border-radius: 12px;
  padding: 2rem 1.5rem;
  text-align: center;
}}
.desk-empty-title {{ font-weight: 600; font-size: 1.05rem; color: var(--desk-text); }}
.desk-empty-body  {{ color: var(--desk-text-2); margin-top: 0.35rem; font-size: 0.93rem; }}

.desk-chips {{ display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0.15rem 0 1rem 0; }}
.desk-chip {{
  background: var(--desk-card);
  border: 1px solid var(--desk-border);
  border-radius: 999px;
  padding: 0.22rem 0.7rem;
  font-size: 0.8rem;
  color: var(--desk-text-2);
  white-space: nowrap;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.desk-chip b {{ color: var(--desk-text); font-weight: 600; }}
.desk-chip.period b {{ color: var(--desk-accent); }}

.desk-brand {{
  display: flex; align-items: baseline; gap: 0.5rem;
  margin: 0.1rem 0 0.2rem 0;
}}
.desk-brand-name {{ font-weight: 800; font-size: 1.15rem; letter-spacing: 0.12em; color: var(--desk-text); }}
.desk-brand-tag {{ color: var(--desk-text-2); font-size: 0.78rem; }}
.desk-side-label {{
  color: var(--desk-text-2);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin: 0.9rem 0 0.25rem 0;
}}
.desk-side-meta {{ color: var(--desk-text-3); font-size: 0.76rem; line-height: 1.45; }}

@media (max-width: 640px) {{
  .desk-title {{ font-size: 1.45rem; }}
  .desk-kpi-value {{ font-size: 1.4rem; }}
  .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
}}
</style>
"""
