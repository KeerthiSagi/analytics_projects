import pandas as pd
import streamlit as st

from ui.charts import band_chart
from ui.state import current_analysis
from ui.theme import PLOTLY_CONFIG
from verdict.analysis import SRM_ALERT, p_text

a = current_analysis()

st.title("Can we trust the test?")
st.markdown("An A/B test is only fair if players were split at random. "
            "These checks look for signs that something went wrong before comparing results.")

if a.srm_p < SRM_ALERT:
    st.warning(
        f"**The groups are not evenly split.** The level 40 group has {a.missing_players:,} more players. A fair 50/50 "
        f"split would be this uneven about {a.srm_p:.1%} of the time.", icon=":material/warning:")

with st.container(border=True, key="card-bands"):
    st.subheader("The extra players quit before they could reach a gate")
    st.caption("How many more players the level 40 group has than the level 30 group, by rounds played. "
               "Negative bars mean more players in the level 30 group.")
    st.plotly_chart(band_chart(a.bands), config=PLOTLY_CONFIG, width="stretch")
    st.markdown(
        f"Until level 30 the game was the same for everyone, so both groups should have equal numbers of early "
        f"quitters. They don't: there are {a.day7_before.n_treatment - a.day7_before.n_control:,} more in the level 40 "
        f"group ({p_text(a.srm_p_before)}). Among players with {a.cutoff}+ rounds the split is even "
        f"({p_text(a.srm_p_after)}). That suggests a problem with how players were assigned or recorded, "
        "not an effect of the gate."
    )
    st.markdown("The bar at 30–39 rounds is different. More players stop there when the gate is at level 30, "
                "which is where that gate would hold them up.")

st.subheader("Checks")
st.dataframe(pd.DataFrame([
    ("Each player appears once", "Pass", "No duplicate player IDs"),
    ("No missing values", "Pass", "All five columns are complete"),
    ("Groups split 50/50", "Fail" if a.srm_p < SRM_ALERT else "Pass",
     f"{a.day7.n_control:,} and {a.day7.n_treatment:,} players, {p_text(a.srm_p)}"),
    ("Extreme values", "Note", "Left out of this analysis" if a.outlier_removed
     else "One player has 49,854 rounds; leaving them out does not change the decision"),
], columns=["Check", "Result", "Detail"]), hide_index=True, width="stretch")

st.subheader("What this data cannot tell us")
st.markdown(
    "- **Who actually met a gate.** The data records rounds played, not levels reached. Clearing 29 levels takes at "
    "least 29 rounds, so low counts rule players out, but high counts do not prove they got there.\n"
    "- **Revenue.** There are no purchases in the data.\n"
    "- **The original plan.** The file does not say which measure or sample size the game team chose in advance. "
    "The decision rule here was written for this project, after the data was public."
)
