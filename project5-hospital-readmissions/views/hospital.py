import streamlit as st

from readmissions import charts
from readmissions.data import ratio_as_percent

NUMBERS = {"Predicted rate %": st.column_config.NumberColumn(format="%.1f"),
           "Expected rate %": st.column_config.NumberColumn(format="%.1f"),
           "Ratio": st.column_config.NumberColumn(format="%.3f"),
           "Against expected": st.column_config.NumberColumn(format="%+.1f")}

marts = st.session_state["marts"]
hospitals, detail = marts["hospital_summary"], marts["hospital_condition"]

st.title("Find a hospital")
left, right = st.columns([1, 2])
state_names = sorted(hospitals["state_name"].unique())
state = left.selectbox("State", state_names, index=state_names.index("Kansas"))
options = hospitals[hospitals["state_name"] == state].sort_values(["hospital_name", "facility_id"])
labels = {row.facility_id: row.hospital_name + (f", {row.city.title()}" if isinstance(row.city, str) else "")
          for row in options.itertuples()}
chosen = right.selectbox("Hospital", list(labels), format_func=labels.get)

summary = options.set_index("facility_id").loc[chosen]
rows = detail[detail["facility_id"] == chosen]

st.subheader(labels[chosen])
columns = st.columns(3)
columns[0].metric("Average across conditions", ratio_as_percent(summary["avg_ratio"]).replace(" expected", ""),
                  help="Average of the condition ratios, against what Medicare expects.")
columns[1].metric("Conditions above expected",
                  f"{summary['conditions_above_expected']} of {summary['conditions_scored']}")
if summary["is_comparable"]:
    columns[2].metric("National rank",
                      f"{summary['national_rank']:,.0f} of {hospitals['is_comparable'].sum():,}",
                      help="Rank 1 is furthest above expected.")
else:
    columns[2].metric("National rank", "Not ranked",
                      help="Ranking needs scores on at least three conditions.")

st.plotly_chart(charts.hospital_dumbbell(rows), config=charts.CONFIG)

furthest = rows.loc[rows["excess_ratio"].idxmax()]
if furthest["excess_ratio"] > 1:
    st.write(f"The largest gap is in **{furthest['condition_name'].lower()}**, "
             f"{ratio_as_percent(furthest['excess_ratio'])}. That is worse than "
             f"{furthest['worse_than_pct']:.0f}% of hospitals scored on it.")
else:
    st.write("This hospital is at or below expected on every condition it is scored on.")

st.dataframe(rows.sort_values("condition_id")[
    ["condition_name", "discharges", "readmissions", "predicted_rate", "expected_rate",
     "excess_ratio", "excess_readmissions"]].rename(columns={
        "condition_name": "Condition", "discharges": "Discharges", "readmissions": "Readmissions",
        "predicted_rate": "Predicted rate %", "expected_rate": "Expected rate %",
        "excess_ratio": "Ratio", "excess_readmissions": "Against expected"}), hide_index=True, column_config=NUMBERS)
if rows["count_suppressed"].any():
    st.caption("Missing counts are hidden by Medicare because there were 10 or fewer readmissions.")
