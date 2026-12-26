import streamlit as st

from desk.db import BUILD_STEPS, read_sql
from ui.components import page_header, query, section

page_header("Data and SQL", "What the data contains, what was checked, and the SQL that builds the tables.")

with section("Data checks", "Counted from the tables each time the app starts. Sidebar filters do not apply here.", "checks"):
    checks = query("quality_checks").rename(columns={"check_name": "Check", "value": "Count"})
    st.dataframe(checks, hide_index=True, width="stretch")

with section("Limits of this data", "Read these before quoting a number.", "limits"):
    st.markdown(
        "- The log covers one company over about three months in 2016.\n"
        "- Ticket numbers in the period have gaps: about 28% of the numbers do not appear, so true volume was "
        "probably higher.\n"
        "- SLA targets are not published. The cut-offs here are inferred from the flag.\n"
        "- The automatic close rule and the March stoppage are read from the timestamps, not confirmed by the company.\n"
        "- Names of groups, categories and people were replaced with codes by the publishers."
    )

with section("How the tables are built", "Run in this order in DuckDB. The queries behind each chart are on its page.", "build"):
    for step in BUILD_STEPS:
        with st.expander(f"{step}.sql"):
            st.code(read_sql(step), language="sql")

st.caption("Data: Amaral, C., Fantinato, M., & Peres, S. (2018). Incident management process enriched event log. "
           "UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H. CC BY 4.0.")
