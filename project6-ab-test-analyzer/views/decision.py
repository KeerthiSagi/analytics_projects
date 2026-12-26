from html import escape

import streamlit as st

from ui.charts import estimate_chart
from ui.state import current_analysis
from ui.theme import GO, PLOTLY_CONFIG, STOP
from verdict.analysis import memo, points

a = current_analysis()
d = a.decision

st.title("Should the first gate move from level 30 to level 40?")
st.markdown("Gates in Cookie Cats make players wait, or pay, before they can go on. The test moved the "
            "first gate ten levels later to see whether more players would keep playing.")

color, label = (GO, "Ship") if d.ship else (STOP, "Don't ship")
st.markdown(
    f'<div class="verdict-banner"><span class="verdict-pill" style="background:{color}">{escape(label)}</span>'
    f"<h2>{escape(d.headline.split(': ', 1)[1].capitalize())}</h2><p>{escape(d.reason)}</p></div>",
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
c1.metric("Day-7 retention, gate at 30", f"{a.day7.rate_control:.2%}")
c2.metric("Day-7 retention, gate at 40", f"{a.day7.rate_treatment:.2%}",
          f"{points(a.day7.diff)}".replace("−", "-"))
c3.metric("Chance that level 40 is worse", f"{a.prob_worse_after:.0%}",
          help=f"Bayesian estimate for players with {a.cutoff}+ rounds, starting from no prior opinion. "
               f"Counting all players it is {a.prob_worse:.1%}, but that figure is affected by the uneven groups.")

with st.container(border=True, key="card-estimates"):
    st.subheader("Every way of counting points the same direction")
    st.caption(f"Each dot is the change in day-7 retention from moving the gate. Lines show the {a.confidence:.0%} "
               "range. A line that crosses zero means the test cannot rule out no change. The last row is a check: "
               "those players never met a gate, so it should sit at zero.")
    st.plotly_chart(estimate_chart(a), config=PLOTLY_CONFIG, width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("Why not ship it anyway?")
    st.markdown(
        "The change was meant to keep more players. None of these estimates shows a gain, so there is nothing "
        "to set against the risk of losing them."
    )
    installs = st.number_input("New players per month", 1_000, 5_000_000, 100_000, step=10_000)
    low, high = sorted(-round(installs * change) for change in (a.parts["after"], a.day7.diff))
    st.markdown(f"At that volume, the best estimate is **{low:,} to {high:,} fewer players** back on day 7 each month. "
                "The lower figure counts only players who could have reached the gate. The true effect could be "
                "smaller, or none.")
with right:
    st.subheader("What would change this decision?")
    st.markdown(
        "- A repeat test with an even split that shows day-7 retention going up.\n"
        "- Purchase data showing that a later gate earns more. This data has no purchases, so revenue is unknown."
    )
    st.download_button("Download the decision memo", memo(a), "gate_test_decision_memo.md", "text/markdown",
                       icon=":material/download:")
