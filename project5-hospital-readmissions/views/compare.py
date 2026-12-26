import streamlit as st

from readmissions import charts
from readmissions.data import ratio_as_percent

marts = st.session_state["marts"]
states, groups = marts["state_summary"], marts["group_summary"]
ranked = states[states["enough_hospitals"]].sort_values("mean_ratio", ascending=False)
worst, best = ranked.iloc[0], ranked.iloc[-1]

st.title(f"{worst['state_name']} is furthest above expected, {best['state_name']} furthest below")
st.write(f"The average {worst['state_name']} hospital is {ratio_as_percent(worst['mean_ratio'])}. "
         f"In {best['state_name']} it is {ratio_as_percent(best['mean_ratio'])}.")
st.plotly_chart(charts.state_tiles(states), config=charts.CONFIG)
st.caption("Each tile is a state. Outlined states have fewer than 10 comparable hospitals, "
           "so they are not colored.")

st.subheader("Compare types of hospital")
grouping = st.segmented_control("Compare by", ["Ownership", "Region", "CMS star rating"],
                                default="Ownership") or "Ownership"
chosen = groups[groups["grouping"] == grouping].sort_values(
    "group_name" if grouping == "CMS star rating" else "mean_ratio",
    ascending=grouping == "CMS star rating")
st.plotly_chart(charts.group_dots(chosen), config=charts.CONFIG)
st.caption("The line through each dot is the 95% confidence interval of the average. "
           "Gray dots are not clearly different from expected.")

if grouping == "Ownership":
    rows = chosen.set_index("group_name")
    raw = (rows.at["For-profit", "mean_ratio"] - rows.at["Non-profit", "mean_ratio"]) * 100
    within = (rows.at["For-profit", "mean_ratio_vs_state"]
              - rows.at["Non-profit", "mean_ratio_vs_state"]) * 100
    st.info(f"For-profit hospitals average {raw:.1f} points higher than non-profits. Comparing only "
            f"hospitals in the same state, the gap is {within:.1f} points, so location explains "
            "part of it but not all.")
elif grouping == "CMS star rating":
    st.info("Part of this pattern is built in: readmissions are one of the inputs to the star "
            "rating, so the two are not independent.")

with st.expander("Table: all states"):
    st.dataframe(states.sort_values("mean_ratio", ascending=False)[
        ["state_name", "region", "hospitals", "mean_ratio", "pct_above_expected"]].rename(columns={
            "state_name": "State", "region": "Region", "hospitals": "Hospitals",
            "mean_ratio": "Average ratio", "pct_above_expected": "Hospitals above expected %"}),
        hide_index=True)
