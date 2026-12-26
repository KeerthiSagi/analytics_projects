import streamlit as st

from readmissions.data import priority_list

rows = st.session_state["marts"]["hospital_condition"]

st.title("Where to start")
st.write("Each row is one condition at one hospital, ordered by how many readmissions it had above "
         "expected over three years. Large hospitals rank higher because they treat more patients.")
columns = st.columns(3)
conditions = columns[0].multiselect("Condition", rows.sort_values("condition_id")["condition_name"].unique(),
                                    placeholder="All conditions")
states = columns[1].multiselect("State", sorted(rows["state_name"].unique()), placeholder="All states")
ownership = columns[2].multiselect("Ownership", sorted(rows["ownership_group"].unique()),
                                   placeholder="All types")

found = priority_list(rows, conditions, states, ownership)
if found.empty:
    st.info("No published result is above expected for these filters. Try a wider selection.")
    st.stop()

total = found["excess_readmissions"].sum()
first = found.head(100)["excess_readmissions"].sum()
message = f"**{len(found):,}** results, **{total:,.0f}** readmissions above expected."
if len(found) > 100:
    message += f" The first 100 rows account for {first / total:.0%} of them."
st.markdown(message)

table = found[["hospital_name", "state_code", "condition_name", "excess_readmissions", "excess_ratio",
               "discharges", "predicted_rate", "expected_rate", "ownership_group"]].rename(columns={
    "hospital_name": "Hospital", "state_code": "State", "condition_name": "Condition",
    "ownership_group": "Ownership", "discharges": "Discharges", "predicted_rate": "Predicted rate %",
    "expected_rate": "Expected rate %", "excess_ratio": "Ratio",
    "excess_readmissions": "Above expected"})
st.dataframe(table, hide_index=True, height=520, column_config={
    "Above expected": st.column_config.NumberColumn(format="%.1f"),
    "Ratio": st.column_config.NumberColumn(format="%.3f"),
    "Predicted rate %": st.column_config.NumberColumn(format="%.1f"),
    "Expected rate %": st.column_config.NumberColumn(format="%.1f")})
st.download_button("Download this list as CSV", table.to_csv(index=False).encode("utf-8"),
                   "readmission_priorities.csv", "text/csv", icon=":material/download:")
