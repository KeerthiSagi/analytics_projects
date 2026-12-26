import plotly.graph_objects as go

from ui import theme
from ui.components import current_scope, page_header, query, section, show_chart, show_sql

scope = current_scope()
page_header("Where time goes", "What tickets are doing while they are open, and what each handover goes with.")

s = query("state_share", scope).query("share >= 0.001").iloc[::-1]
with section("Open time by ticket state",
             "Share of all hours before resolution, summed over tickets. Long tickets weigh the most here.", "states"):
    fig = go.Figure(go.Bar(
        x=s["share"], y=s["state"], orientation="h", marker=dict(color=theme.ACCENT, cornerradius=4),
        text=[f"{v:.0%}" if v >= 0.01 else "<1%" for v in s["share"]], textposition="outside", cliponaxis=False,
        customdata=s[["incidents", "median_hours"]].to_numpy(),
        hovertemplate="%{y}<br>%{x:.1%} of open time<br>%{customdata[0]:,} tickets, median %{customdata[1]:.1f} h"
                      "<extra></extra>"))
    fig.update_layout(showlegend=False, hovermode="closest", margin=dict(t=8, r=40))
    fig.update_xaxes(tickformat=".0%", showgrid=True)
    fig.update_yaxes(showgrid=False)
    show_chart(fig, key="states", height=280)
    show_sql("state_share")

r = query("reassignments", scope)
with section("Reassignments",
             "Tickets that change hands more often take longer and miss more. This is an association: harder tickets "
             "are also the ones that get passed around.", "reassign"):
    for column, title, fmt in (("miss_rate", "Missed SLA", ".0%"), ("median_hours", "Median hours to resolve", ",.1f")):
        fig = go.Figure(go.Bar(
            x=r["reassignments"], y=r[column], marker=dict(color=theme.ACCENT, cornerradius=4),
            text=[format(v, fmt) for v in r[column]], textposition="outside", cliponaxis=False,
            customdata=r["incidents"],
            hovertemplate="%{x} reassignments<br>%{y:" + fmt + "}<br>%{customdata:,} tickets<extra></extra>"))
        fig.update_layout(showlegend=False, hovermode="closest", title=title)
        fig.update_yaxes(tickformat=fmt if "%" in fmt else None)
        fig.update_xaxes(type="category", title="Times reassigned")
        show_chart(fig, key=f"reassign-{column}", height=290)
    show_sql("reassignments")
