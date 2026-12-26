"""Every page runs, unfiltered and with filters that leave few or no tickets."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app_service_desk.py")
PAGES = ["overview", "sla_clock", "handling", "support_groups", "data_sql"]
FILTERS = {
    "all": {},
    "critical": {"f_priority": ["1 - Critical"]},
    "one small group": {"f_priority": ["4 - Low"], "f_month": ["2016-02"]},
    "nothing": {"f_priority": ["1 - Critical"], "f_month": ["2016-02"], "f_group": ["Group 12"]},
}


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("filters", FILTERS.values(), ids=FILTERS.keys())
def test_page_runs(page, filters):
    at = AppTest.from_file(APP, default_timeout=60)
    for key, value in filters.items():
        at.session_state[key] = value
    at.run()
    at.switch_page(f"views/{page}.py").run()
    assert not at.exception
    assert any("desk-title" in m.value or "No tickets match" in m.value for m in at.markdown)
