"""Plotly figures. Blue is better than expected, red is worse, everywhere."""

import pandas as pd
import plotly.graph_objects as go

BLUE, RED, MIDDLE = "#4F8CFF", "#EB6263", "#3A4556"
INK, MUTED, GRID, PAGE = "#F1F5F9", "#94A3B8", "#253B5B", "#080F20"
CONFIG = {"displayModeBar": False}

# Column, row of each state on a tile map: every state gets the same area, so
# small states stay readable.
TILES = {
    "AK": (0, 0), "ME": (10, 0), "VT": (9, 1), "NH": (10, 1),
    "WA": (0, 2), "ID": (1, 2), "MT": (2, 2), "ND": (3, 2), "MN": (4, 2), "IL": (5, 2),
    "WI": (6, 2), "MI": (7, 2), "NY": (8, 2), "RI": (9, 2), "MA": (10, 2),
    "OR": (0, 3), "NV": (1, 3), "WY": (2, 3), "SD": (3, 3), "IA": (4, 3), "IN": (5, 3),
    "OH": (6, 3), "PA": (7, 3), "NJ": (8, 3), "CT": (9, 3),
    "CA": (0, 4), "UT": (1, 4), "CO": (2, 4), "NE": (3, 4), "MO": (4, 4), "KY": (5, 4),
    "WV": (6, 4), "VA": (7, 4), "MD": (8, 4), "DE": (9, 4),
    "AZ": (1, 5), "NM": (2, 5), "KS": (3, 5), "AR": (4, 5), "TN": (5, 5), "NC": (6, 5),
    "SC": (7, 5), "DC": (8, 5),
    "OK": (3, 6), "LA": (4, 6), "MS": (5, 6), "AL": (6, 6), "GA": (7, 6),
    "HI": (0, 7), "TX": (3, 7), "FL": (8, 7),
}


def _style(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=24, t=16, b=8), showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=INK, size=13),
        hoverlabel=dict(bgcolor="#142440", bordercolor=GRID, font=dict(color=INK)))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=MUTED),
                     title_font=dict(color=MUTED), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True)
    return fig


def condition_bars(summary: pd.DataFrame) -> go.Figure:
    rows = summary.sort_values("readmissions_above_expected")
    fig = go.Figure(go.Bar(
        x=rows["readmissions_above_expected"], y=rows["condition_name"], orientation="h",
        marker=dict(color=BLUE, cornerradius=4), width=0.55,
        text=[f"{v:,.0f}" for v in rows["readmissions_above_expected"]],
        textposition="outside", textfont=dict(color=INK), cliponaxis=False,
        customdata=rows[["hospitals_scored", "pct_counts_hidden"]],
        hovertemplate="<b>%{y}</b><br>%{x:,.0f} readmissions above expected<br>"
                      "%{customdata[0]:,} hospitals scored, counts hidden for "
                      "%{customdata[1]}%<extra></extra>"))
    fig.update_yaxes(showgrid=False)
    fig.update_xaxes(title="Readmissions above expected, July 2021 to June 2024")
    return _style(fig, 330)


def state_tiles(states: pd.DataFrame) -> go.Figure:
    lookup = states.set_index("state_code")
    reach = 5  # colour scale runs from 5% below to 5% above expected
    fig = go.Figure()
    grid = [[None] * 11 for _ in range(8)]
    hover = [[""] * 11 for _ in range(8)]
    for code, (column, row) in TILES.items():
        shown = code in lookup.index and bool(lookup.at[code, "enough_hospitals"])
        if shown:
            state = lookup.loc[code]
            change = (state["mean_ratio"] - 1) * 100
            grid[row][column] = change
            hover[row][column] = (
                f"<b>{state['state_name']}</b><br>{change:+.1f}% against expected<br>"
                f"{state['hospitals']} hospitals, {state['pct_above_expected']:.0f}% above expected")
        else:
            fig.add_shape(type="rect", x0=column - .46, x1=column + .46, y0=row - .46,
                          y1=row + .46, line=dict(color=GRID, width=1), layer="below")
        fig.add_annotation(x=column, y=row, text=code, showarrow=False,
                           font=dict(color=INK if shown else MUTED, size=13))
    fig.add_trace(go.Heatmap(
        z=grid, x=list(range(11)), y=list(range(8)), customdata=hover, xgap=4, ygap=4,
        zmin=-reach, zmax=reach, zmid=0, hoverongaps=False,
        colorscale=[[0, BLUE], [.5, MIDDLE], [1, RED]],
        colorbar=dict(orientation="h", y=-0.02, yanchor="top", thickness=10, len=.6,
                      tickvals=[-5, 0, 5], tickfont=dict(color=MUTED), outlinewidth=0,
                      ticktext=["5% below", "As expected", "5% above"]),
        hovertemplate="%{customdata}<extra></extra>"))
    _style(fig, 460)
    fig.update_xaxes(visible=False, range=[-.55, 10.55], fixedrange=True)
    fig.update_yaxes(visible=False, range=[7.55, -.55], fixedrange=True)
    return fig


def group_dots(groups: pd.DataFrame) -> go.Figure:
    """Mean ratio and 95% interval, as percent against expected."""
    rows = groups.iloc[::-1]
    middle = (rows["mean_ratio"] - 1) * 100
    low, high = (rows["ci_low"] - 1) * 100, (rows["ci_high"] - 1) * 100
    fig = go.Figure(go.Scatter(
        x=middle, y=rows["group_name"], mode="markers",
        marker=dict(size=12, color=[
            RED if lo > 0 else BLUE if hi < 0 else MUTED for lo, hi in zip(low, high)]),
        error_x=dict(type="data", symmetric=False, array=high - middle,
                     arrayminus=middle - low, color=MUTED, thickness=2, width=0),
        customdata=list(zip(rows["hospitals"], low, high)),
        hovertemplate="<b>%{y}</b><br>%{x:+.1f}% against expected<br>95% interval "
                      "%{customdata[1]:+.1f}% to %{customdata[2]:+.1f}%<br>"
                      "%{customdata[0]:,} hospitals<extra></extra>"))
    fig.add_vline(x=0, line=dict(color=MUTED, width=1))
    fig.update_xaxes(title="Average readmissions against expected (0 = as expected)",
                     ticksuffix="%")
    fig.update_yaxes(showgrid=False)
    return _style(fig, 110 + 46 * len(rows))


def hospital_dumbbell(rows: pd.DataFrame) -> go.Figure:
    """Expected and predicted readmission rate for each condition at one hospital."""
    rows = rows.sort_values("condition_id", ascending=False)
    fig = go.Figure()
    for row in rows.itertuples():
        fig.add_trace(go.Scatter(
            x=[row.expected_rate, row.predicted_rate], y=[row.condition_name] * 2,
            mode="lines", hoverinfo="skip", showlegend=False,
            line=dict(color=RED if row.excess_ratio > 1 else BLUE, width=3)))
    fig.add_trace(go.Scatter(
        x=rows["expected_rate"], y=rows["condition_name"], mode="markers",
        name="Expected for its patients",
        marker=dict(size=12, color=PAGE, line=dict(color=MUTED, width=2)),
        hovertemplate="<b>%{y}</b><br>Expected %{x:.1f}%<extra></extra>"))
    # One trace per colour, so the legend shows what red and blue mean.
    for label, colour, part in (("This hospital, above expected", RED, rows[rows["excess_ratio"] > 1]),
                                ("This hospital, at or below", BLUE, rows[rows["excess_ratio"] <= 1])):
        if len(part):
            fig.add_trace(go.Scatter(
                x=part["predicted_rate"], y=part["condition_name"], mode="markers", name=label,
                marker=dict(size=12, color=colour),
                hovertemplate="<b>%{y}</b><br>This hospital %{x:.1f}%<extra></extra>"))
    _style(fig, 130 + 44 * len(rows))
    fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0))
    fig.update_xaxes(title="Patients readmitted within 30 days", ticksuffix="%")
    fig.update_yaxes(showgrid=False, categoryorder="array",
                     categoryarray=rows["condition_name"].tolist())
    return fig
