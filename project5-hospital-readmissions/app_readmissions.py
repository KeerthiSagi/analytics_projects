"""RETURN: hospital readmissions analysis (Streamlit entry point).

Run from this folder:   streamlit run app_readmissions.py
"""

import sys
from pathlib import Path

# Make readmissions/ and views/ importable however the app is launched.
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import streamlit as st  # noqa: E402

from readmissions import data  # noqa: E402

st.set_page_config(page_title="RETURN · Hospital Readmissions",
                   page_icon=":material/local_hospital:", layout="wide")


@st.cache_data(ttl=3600, show_spinner="Loading data")
def load_all() -> dict:
    return {name: data.load_mart(name) for name in data.MARTS}


VIEWS = APP_DIR / "views"
page = st.navigation([
    st.Page(VIEWS / "overview.py", title="Overview", icon=":material/monitoring:", default=True),
    st.Page(VIEWS / "compare.py", title="Compare states and groups", icon=":material/map:",
            url_path="compare"),
    st.Page(VIEWS / "hospital.py", title="Find a hospital", icon=":material/search:",
            url_path="hospital"),
    st.Page(VIEWS / "priorities.py", title="Priority list", icon=":material/format_list_numbered:",
            url_path="priorities"),
])

try:
    st.session_state["marts"] = load_all()
except Exception as exc:  # a missing file or an unreachable database
    st.title("The data could not be loaded")
    st.error(f"{type(exc).__name__} while reading the {data.source_name()}. "
             "Run `python pipeline.py build`, or unset DATABASE_URL to use the CSV snapshot.")
    st.stop()

with st.sidebar:
    st.markdown("### RETURN\nHospital readmissions analysis")
    st.caption(f"Data: CMS Hospital Readmissions Reduction Program, fiscal year 2026, "
               f"July 2021 to June 2024. Read from {data.source_name()}.")

page.run()

with st.expander("How to read these numbers"):
    st.markdown(
        """
- **Expected** is the 30-day readmission rate Medicare calculates for an average hospital with
  the same kind of patients. A hospital **3% above expected** has a ratio of 1.03.
- **Readmissions above expected** are discharges × (predicted rate − expected rate). Medicare hides
  the counts when a hospital had 10 or fewer readmissions, so totals leave those hospitals out.
- Group and state averages use hospitals scored on at least three of the six conditions.
- Above expected does not mean penalized. The payment rule compares hospitals with a peer group
  based on how many patients also have Medicaid, and that data is not in these files.
- These are differences between hospitals. They do not show what causes them.
""")
