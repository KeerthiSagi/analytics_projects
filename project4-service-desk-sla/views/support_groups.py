import plotly.graph_objects as go
import streamlit as st

from ui import theme
from ui.components import current_scope, page_header, query, section, show_chart, show_sql

scope = current_scope()
page_header("Support groups",
            "Groups compared with the desk-wide miss rate for the same priority and month, so that no group is "
            "judged on its mix of work.")

minimum = st.slider("Smallest group to include (tickets)", 20, 500, 100, step=20)
g = query("groups", scope, min_incidents=minimum)
if g.empty:
    st.info("No group has that many tickets with these filters. Lower the minimum.")
    st.stop()

named = g[g["assignment_group"] != "Not recorded"]
worst = named[named["extra_misses"] > 0].head(10).iloc[::-1]
with section("Groups with the most extra misses",
             "Actual misses minus expected misses. The group is the one holding the ticket at the end, so it can "
             "inherit delays from earlier groups. Tickets with no recorded group are in the table only.", "worst"):
    fig = go.Figure(go.Bar(
        x=worst["extra_misses"], y=worst["assignment_group"], orientation="h",
        marker=dict(color=theme.ACCENT, cornerradius=4), text=[f"{v:,.0f}" for v in worst["extra_misses"]],
        textposition="outside", cliponaxis=False, customdata=worst[["miss_rate", "expected_rate", "incidents"]].to_numpy(),
        hovertemplate="%{y}<br>%{x:,.0f} extra misses<br>Missed %{customdata[0]:.0%}, expected %{customdata[1]:.0%}"
                      "<br>%{customdata[2]:,} tickets<extra></extra>"))
    fig.update_layout(showlegend=False, hovermode="closest", margin=dict(t=8, r=40))
    fig.update_xaxes(showgrid=True, title="Extra misses")
    fig.update_yaxes(showgrid=False)
    show_chart(fig, key="worst", height=380)
    show_sql("groups")

with section("All groups", "Click a column to sort.", "table"):
    t = g.copy()
    t[["miss_rate", "expected_rate"]] *= 100
    t.columns = ["Group", "Incidents", "Missed", "Missed SLA", "Expected", "Extra misses", "Median hours", "Average reassignments"]
    st.dataframe(t, hide_index=True, width="stretch", column_config={
        "Missed SLA": st.column_config.NumberColumn(format="%.1f%%"),
        "Expected": st.column_config.NumberColumn(format="%.1f%%"),
        "Extra misses": st.column_config.NumberColumn(format="%.0f"),
        "Median hours": st.column_config.NumberColumn(format="%.1f"),
        "Average reassignments": st.column_config.NumberColumn(format="%.2f")})
    st.download_button("Download as CSV", g.to_csv(index=False), "support_groups.csv", "text/csv")
