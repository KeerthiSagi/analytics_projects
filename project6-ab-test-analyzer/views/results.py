import pandas as pd
import streamlit as st

from ui.charts import parts_chart, retention_chart
from ui.state import current_analysis
from ui.theme import PLOTLY_CONFIG
from verdict.analysis import estimates, interval, p_text, points

a = current_analysis()
day7_p, day1_p = a.adjusted_p

st.title("Results")
st.markdown("Day-7 retention is the main measure, because it shows whether players form a habit. "
            "Day-1 retention is a supporting measure: most players have not reached a gate by then.")

with st.container(border=True, key="card-retention"):
    st.subheader("Fewer players came back with the later gate")
    st.plotly_chart(retention_chart(a), config=PLOTLY_CONFIG, width="stretch")
    st.markdown(
        f"Day 7 was lower by {abs(a.day7.diff) * 100:.2f} points ({p_text(day7_p)}) and day 1 by "
        f"{abs(a.day1.diff) * 100:.2f} points ({p_text(day1_p)}). Both p-values are adjusted for testing two measures."
    )

with st.container(border=True, key="card-parts"):
    st.subheader("Only part of the drop can come from the gate")
    st.plotly_chart(parts_chart(a), config=PLOTLY_CONFIG, width="stretch")
    share = a.parts["after"] / a.day7.diff
    st.markdown(
        f"Players under {a.cutoff} rounds could not have reached either gate, so the gate cannot explain the two "
        f"gray bars. About {share:.0%} of the drop comes from players who could have reached it. "
        "This is why the headline p-value on its own overstates how sure we can be."
    )

st.subheader("All day-7 estimates")
st.dataframe(pd.DataFrame([
    {"Players": name, "Gate at 30": f"{c.rate_control:.2%}", "Gate at 40": f"{c.rate_treatment:.2%}",
     "Difference": points(c.diff), f"{a.confidence:.0%} range": interval(c), "p-value": p_text(c.p_value)}
    for name, c in estimates(a)
]), hide_index=True, width="stretch")

st.markdown(f"**Rounds played.** The typical (median) player played {a.median_control:.0f} rounds with the gate at 30 "
            f"and {a.median_treatment:.0f} with the gate at 40 (Mann-Whitney test, {p_text(a.rounds_p)}).")

with st.expander("How the numbers are calculated"):
    st.markdown(
        "- **p-values** come from a two-sided z-test for two proportions; ranges use the normal approximation.\n"
        "- **Adjusted p-values** use the Holm method across day 7 and day 1.\n"
        "- **Evening out the groups** adds players to the smaller group until both are equal, and assumes "
        "none of the added players came back.\n"
        "- **The breakdown of the drop** uses average weights from the two groups, so its parts add up exactly."
    )
