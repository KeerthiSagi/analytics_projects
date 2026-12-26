"""VERDICT: game A/B test analyzer (Streamlit entry point).

Run from this folder:         streamlit run app_ab_test.py
Or from the repository root:  streamlit run project6-ab-test-analyzer/app_ab_test.py
"""

import sys
from pathlib import Path

# Make verdict/ and ui/ importable however the app is launched.
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import streamlit as st  # noqa: E402

from ui.state import render_sidebar  # noqa: E402
from ui.theme import CSS  # noqa: E402

st.set_page_config(page_title="VERDICT · Game A/B test", page_icon=":material/gavel:", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

VIEWS = APP_DIR / "views"
page = st.navigation({"VERDICT": [
    st.Page(VIEWS / "decision.py", title="Decision", icon=":material/gavel:", default=True),
    st.Page(VIEWS / "results.py", title="Results", icon=":material/bar_chart:", url_path="results"),
    st.Page(VIEWS / "health.py", title="Can we trust the test?", icon=":material/fact_check:", url_path="health"),
    st.Page(VIEWS / "next_test.py", title="Plan the next test", icon=":material/calculate:", url_path="next-test"),
]})
render_sidebar()
page.run()
