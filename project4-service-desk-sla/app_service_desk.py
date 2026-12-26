"""RESOLVE: IT service desk SLA analysis (Streamlit entry point).

Run from this folder:  streamlit run app_service_desk.py
"""

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import streamlit as st  # noqa: E402

from ui import theme  # noqa: E402
from ui.components import callout, query, sidebar_scope  # noqa: E402

st.set_page_config(page_title="RESOLVE · Service Desk SLA Analysis",
                   page_icon=":material/support_agent:", layout="wide")
st.markdown(theme.CSS, unsafe_allow_html=True)

VIEWS = APP_DIR / "views"
st.sidebar.markdown(
    '<div class="desk-brand"><span class="desk-brand-name">RESOLVE</span>'
    '<span class="desk-brand-tag">Service desk SLAs</span></div>',
    unsafe_allow_html=True,
)
page = st.navigation([
    st.Page(VIEWS / "overview.py", title="Overview", icon=":material/monitoring:", default=True),
    st.Page(VIEWS / "sla_clock.py", title="Why SLAs are missed", icon=":material/timer:", url_path="sla-clock"),
    st.Page(VIEWS / "handling.py", title="Where time goes", icon=":material/swap_horiz:", url_path="handling"),
    st.Page(VIEWS / "support_groups.py", title="Support groups", icon=":material/groups:", url_path="groups"),
    st.Page(VIEWS / "data_sql.py", title="Data and SQL", icon=":material/database:", url_path="data"),
])

scope = sidebar_scope()
st.session_state["scope"] = scope
if int(query("kpis", scope)["incidents"].iloc[0]) == 0:
    callout("No tickets match these filters", "Remove a filter in the sidebar to see results.", "caution")
    st.stop()
page.run()
