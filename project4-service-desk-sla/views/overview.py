import plotly.graph_objects as go
import streamlit as st

from ui import theme
from ui.components import callout, current_scope, hours, kpi_row, page_header, query, section, show_chart, show_sql

scope = current_scope()
page_header("Service desk overview",
            "Ticket volume, resolution time and missed SLAs for incidents opened from 29 February to 31 May 2016.")

k = query("kpis", scope).iloc[0]
kpi_row([
    ("Incidents", f"{k.incidents:,.0f}", f"{k.reopened:,.0f} were reopened"),
    ("Missed SLA", f"{k.miss_rate:.1%}", f"{k.missed:,.0f} tickets"),
    ("Median time to resolve", hours(k.median_hours), f"{k.no_resolved_time:,.0f} tickets have no resolved time"),
    ("Slowest 10% take over", hours(k.p90_hours), f"Mean is {hours(k.mean_hours)}, pulled up by long tickets"),
])

what_if = query("sla_what_if", scope)
missed, in_time = int(what_if["missed"].sum()), int(what_if["missed_but_resolved_in_time"].sum())
if missed:
    callout(f"{in_time / missed:.0%} of Moderate and Low misses were fixed in time",
            "The SLA flag appears to count time until the ticket is closed, and most tickets wait five days to close "
            "after the fix. See Why SLAs are missed for the evidence.")

w = query("weekly_trend", scope)
charts = [
    ("incidents", "Incidents opened per week", "%{y:,} incidents", None),
    ("median_hours", "Median hours to resolve, by week opened", "%{y:.1f} hours", None),
    ("miss_rate", "Share of tickets that missed their SLA, by week opened", "%{y:.1%} missed", ".0%"),
]
with section("Weekly trend",
             "Weeks start on Monday. The last week covers only 30 and 31 May, so its volume is low.", "trend"):
    for column, title, hover, tickformat in charts:
        st.markdown(f"**{title}**")
        fig = go.Figure()
        style = dict(x=w["week"], y=w[column], hovertemplate="Week of %{x|%d %b}<br>" + hover + "<extra></extra>")
        if column == "incidents":
            fig.add_bar(**style, marker=dict(color=theme.ACCENT, cornerradius=4))
        else:
            fig.add_scatter(**style, mode="lines+markers", line=dict(color=theme.ACCENT, width=2), marker=dict(size=8))
        fig.update_layout(showlegend=False, hovermode="closest", margin=dict(t=8))
        fig.update_yaxes(rangemode="tozero", tickformat=tickformat)
        fig.update_xaxes(tickvals=w["week"].iloc[::2], tickformat="%d %b")
        show_chart(fig, key=f"trend-{column}", height=210)
    show_sql("weekly_trend")

a = query("arrivals", scope).pivot(index="weekday", columns="hour", values="incidents")
a = a.reindex(index=range(1, 8), columns=range(24)).fillna(0)
with section("When tickets arrive", "Incidents opened by weekday and hour, across the whole period.", "arrivals"):
    fig = go.Figure(go.Heatmap(
        z=a.to_numpy(), x=[f"{h:02d}:00" for h in a.columns],
        y=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], xgap=2, ygap=2,
        colorscale=[[0, "#1A2D4F"], [1, "#9EC5FF"]], colorbar=dict(title="Tickets", thickness=10, outlinewidth=0),
        hovertemplate="%{y} %{x}<br>%{z:,} incidents<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_layout(hovermode="closest", margin=dict(t=8))
    show_chart(fig, key="arrivals", height=290)
    show_sql("arrivals")
