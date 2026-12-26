"""PROOF: ask the complaints data (Streamlit entry point).

Run from this folder:         streamlit run app_ask.py
Or from the repository root:  streamlit run project8-ask-complaints/app_ask.py
"""

import sys
from pathlib import Path

# Make proof/ importable however the app is launched.
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import streamlit as st  # noqa: E402

from proof.ui import CSS  # noqa: E402

st.set_page_config(page_title="PROOF · Ask the complaints data", page_icon=":material/fact_check:", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

VIEWS = APP_DIR / "views"
st.navigation({"PROOF": [
    st.Page(VIEWS / "ask.py", title="Ask a question", icon=":material/forum:", default=True),
    st.Page(VIEWS / "accuracy.py", title="How often is it right?", icon=":material/rule:", url_path="accuracy"),
    st.Page(VIEWS / "about.py", title="About the data", icon=":material/database:", url_path="about"),
]}).run()
