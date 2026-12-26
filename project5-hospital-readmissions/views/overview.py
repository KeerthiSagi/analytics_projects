import streamlit as st

from readmissions import charts

marts = st.session_state["marts"]
conditions, hospitals = marts["condition_summary"], marts["hospital_summary"]
total = conditions["readmissions_above_expected"].sum()
top = conditions.nlargest(2, "readmissions_above_expected")
top_share = top["readmissions_above_expected"].sum() / total
names = " and ".join(n.lower() for n in top["condition_name"])

st.title(f"{names.capitalize()} make up {top_share:.0%} of readmissions above expected")
st.write("Medicare cuts payments to hospitals whose patients come back within 30 days more often "
         "than expected. This dashboard shows where those extra readmissions are.")

comparable = hospitals[hospitals["is_comparable"]]
every = (comparable["conditions_above_expected"] == comparable["conditions_scored"]).sum()
columns = st.columns(4)
columns[0].metric("Hospitals scored", f"{len(hospitals):,}")
columns[1].metric("Above on 1+ conditions",
                  f"{(hospitals['conditions_above_expected'] > 0).mean():.0%}",
                  help="Share of hospitals with a ratio above 1 on at least one scored condition.")
columns[2].metric("Above on all conditions", f"{every / len(comparable):.0%}",
                  help=f"{every:,} of {len(comparable):,} hospitals scored on three or more conditions.")
columns[3].metric("Above expected, total", f"{total:,.0f}",
                  help="Three-year total, only where Medicare publishes the counts.")

st.subheader("Where the extra readmissions are")
st.plotly_chart(charts.condition_bars(conditions), config=charts.CONFIG)
hidden = conditions.nlargest(1, "pct_counts_hidden").iloc[0]
st.caption(f"Surgical totals are understated: counts are hidden for {hidden['pct_counts_hidden']:.1f}% "
           f"of hospitals scored on {hidden['condition_name'].lower()}.")

pairs = marts["condition_correlation"].sort_values("correlation", ascending=False)
best, worst = pairs.iloc[0], pairs.iloc[-1]
st.subheader("Results vary by condition within the same hospital")
st.write(f"Scores on one condition say little about the others. The strongest link is between "
         f"{best['condition_a'].lower()} and {best['condition_b'].lower()} (correlation "
         f"{best['correlation']:.2f}), and the weakest is {worst['correlation']:.2f}. "
         "That suggests checking each condition separately before assuming a hospital-wide problem.")

with st.expander("Table: all six conditions"):
    st.dataframe(conditions.drop(columns=["condition_id"]).rename(columns={
        "condition_name": "Condition", "care_type": "Type", "hospitals_scored": "Hospitals",
        "avg_predicted_rate": "Average readmission rate %", "pct_above_expected": "Above expected %",
        "ratio_p10": "Ratio, 10th pct", "ratio_median": "Ratio, median", "ratio_p90": "Ratio, 90th pct",
        "reported_discharges": "Published discharges", "reported_readmissions": "Published readmissions",
        "readmissions_above_expected": "Above expected", "pct_counts_hidden": "Counts hidden %"}),
        hide_index=True)
