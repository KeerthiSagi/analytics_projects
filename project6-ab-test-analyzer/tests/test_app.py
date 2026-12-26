from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("view", ["decision", "results", "health", "next_test"])
def test_page_renders(view):
    app = AppTest.from_file(str(ROOT / "views" / f"{view}.py"), default_timeout=60).run()
    assert not app.exception
    assert app.title


def test_full_app_shows_the_decision_and_reacts_to_settings():
    app = AppTest.from_file(str(ROOT / "app_ab_test.py"), default_timeout=60).run()
    assert not app.exception
    assert any("Don't ship" in m.value or "Don&#x27;t ship" in m.value for m in app.markdown)
    app.selectbox(key="confidence").set_value(0.99)
    app.toggle(key="remove_outlier").set_value(True).run()
    assert not app.exception


def test_planner_needs_more_players_for_smaller_changes():
    app = AppTest.from_file(str(ROOT / "views" / "next_test.py"), default_timeout=60).run()
    before = int(app.metric[0].value.replace(",", ""))
    app.slider[0].set_value(0.5).run()
    assert int(app.metric[0].value.replace(",", "")) > before
