from dataclasses import replace

import plotly.graph_objects as go
import streamlit as st

from ui import theme
from ui.components import callout, current_scope, page_header, query, section, show_chart, show_sql

RESOLVED, CLOSED = "Opened to resolved", "Opened to closed"
COLORS = {RESOLVED: theme.CATEGORICAL[0], CLOSED: theme.CATEGORICAL[1]}

scope = current_scope()
page_header("Why SLAs are missed",
            "The SLA flag in this log follows the time until a ticket is closed, not the time until it is fixed. "
            "Resolved tickets normally wait five days before they close.")

wait = query("close_wait", scope).iloc[0]
what_if = query("sla_what_if", scope)
missed, in_time = int(what_if["missed"].sum()), int(what_if["missed_but_resolved_in_time"].sum())
if wait.incidents:
    callout("Most tickets sit for five days after the fix",
            f"{wait.five_day_share:.0%} of resolved tickets were closed 120 to 121 hours after they were resolved, "
            "which looks like an automatic close rule.")
if missed:
    callout(f"{in_time:,} of {missed:,} Moderate and Low misses ({in_time / missed:.0%}) were resolved in time",
            "They would pass if the clock stopped at resolution with the same cut-off. "
            "The cut-offs are inferred from the data; the source does not publish the real targets.", "caution")

# Targets differ by priority, so mixing them blurs the step. Default to Moderate, 94% of tickets.
step_scope = scope if scope.priorities else replace(scope, priorities=("3 - Moderate",))
days = query("miss_by_days", step_scope)
with section("Miss rate by elapsed weekdays",
             "The same tickets timed two ways; 20 means 20 or more. A clean step from 0% to 100% shows which clock "
             f"decides the SLA. Priority shown: {', '.join(step_scope.priorities)}.", "step"):
    fig = go.Figure()
    for clock, d in days.groupby("clock", sort=False):
        fig.add_scatter(x=d["days"], y=d["miss_rate"], name=clock, mode="lines+markers", customdata=d["incidents"],
                        line=dict(color=COLORS[clock], width=2), marker=dict(size=8),
                        hovertemplate="%{y:.1%} missed, %{customdata:,} tickets")
    fig.update_yaxes(tickformat=".0%", range=[-0.03, 1.05], title="Missed SLA")
    fig.update_xaxes(title="Weekdays elapsed")
    show_chart(fig, key="step", height=340)
    show_sql("miss_by_days")

clock = query("sla_clock", scope)
with section("How well each clock explains the flag",
             "Agreement between the SLA flag and the best single cut-off, for tickets with a resolved time.", "fit"):
    if clock.empty:
        st.write("No tickets with a resolved time match these filters.")
    else:
        best = clock.loc[clock.groupby(["priority", "clock"])["agreement"].idxmax()]
        table = best.pivot(index="priority", columns="clock", values="agreement")[[RESOLVED, CLOSED]] * 100
        table.insert(0, "Tickets", best.groupby("priority")["incidents"].first())
        st.dataframe(table.reset_index().rename(columns={"priority": "Priority"}), hide_index=True, width="stretch",
                     column_config={c: st.column_config.NumberColumn(format="%.1f%%") for c in (RESOLVED, CLOSED)})
        st.caption("Nearly every Critical and High ticket missed, so a cut-off of zero fits them and says little "
                   "about their real target.")
    show_sql("sla_clock")

p = query("by_priority", scope)
with section("Fast fixes that still missed", "Tickets resolved within 24 hours, by priority.", "fast"):
    t = p[["priority", "incidents", "miss_rate", "resolved_in_day", "resolved_in_day_missed"]].copy()
    t["miss_rate"] *= 100
    t["share"] = t["resolved_in_day_missed"] / t["resolved_in_day"].where(t["resolved_in_day"] > 0) * 100
    t.columns = ["Priority", "Incidents", "Missed SLA", "Resolved within a day", "Of those, missed", "Share missed"]
    st.dataframe(t, hide_index=True, width="stretch", column_config={
        c: st.column_config.NumberColumn(format="%.1f%%") for c in ("Missed SLA", "Share missed")})
    show_sql("by_priority")

closures = query("closures_per_day", scope)
with section("Closing stopped for two weeks in March",
             "Tickets closed per day. Across the desk, almost nothing closed from 10 to 23 March, then thousands closed on 24 March. "
             "Tickets opened in early March were flagged as missed at that point, which explains much of the March peak.",
             "closures"):
    fig = go.Figure(go.Bar(x=closures["day"], y=closures["incidents"], marker=dict(color=theme.ACCENT, cornerradius=4),
                           hovertemplate="%{x|%a %d %b}<br>%{y:,} closed<extra></extra>"))
    fig.update_layout(showlegend=False, hovermode="closest", margin=dict(t=8))
    fig.update_yaxes(title="Tickets closed")
    fig.update_xaxes(tickformat="%d %b")
    show_chart(fig, key="closures", height=300)
    show_sql("closures_per_day")
