import streamlit as st

from ui.charts import sample_size_chart
from ui.state import current_analysis
from ui.theme import PLOTLY_CONFIG
from verdict.stats import players_per_group

a = current_analysis()

st.title("Plan the next test")
st.markdown("How many players would a repeat test need? Smaller changes take many more players to detect.")

audience = st.radio("Who to compare", ["All new players", "Only players who reach the gate"], horizontal=True,
                    help=f"The second option uses players with {a.cutoff}+ rounds as a stand-in for reaching the gate.")
reached_only = audience != "All new players"
source = a.day7_after if reached_only else a.day7
reach = (a.day7_after.n_control + a.day7_after.n_treatment) / a.n_players

c1, c2, c3 = st.columns(3)
effect = c1.slider("Smallest change worth detecting (points)", 0.3, 3.0, 1.0, 0.1) / 100
power = c2.select_slider("Chance of detecting it", [0.7, 0.8, 0.9, 0.95], 0.8, format_func=lambda v: f"{v:.0%}")
daily = c3.number_input("New players per day", 100, 1_000_000, 5_000, step=500)

per_group = players_per_group(source.rate_control, effect, power, 1 - a.confidence)
installs = 2 * per_group / (reach if reached_only else 1)
days = -(-installs // daily)

m1, m2, m3 = st.columns(3)
m1.metric("Players to compare, per group", f"{per_group:,}")
m2.metric("New players needed in total", f"{installs:,.0f}")
m3.metric("Days to recruit them", f"{days:,.0f}", help="Add 7 days after the last player joins to measure day-7 retention.")

with st.container(border=True, key="card-size"):
    st.subheader("Players needed for each size of change")
    st.plotly_chart(sample_size_chart(source.rate_control, effect, power, 1 - a.confidence),
                    config=PLOTLY_CONFIG, width="stretch")
    st.caption(f"Starts from today's day-7 retention of {source.rate_control:.1%} in the chosen audience.")

st.subheader("Before running it")
st.markdown(
    "1. Find out why the last split was uneven. Send players to two identical versions first and check that the "
    "groups match.\n"
    "2. Record the moment each player reaches the gate, and compare only those players.\n"
    "3. Record purchases, so the decision can weigh retention against revenue.\n"
    "4. Write down the main measure, sample size and decision rule before the test starts."
)
