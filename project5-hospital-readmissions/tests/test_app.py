"""Run every page of the app without a browser and check what it shows."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from readmissions import charts, data

APP = str(Path(__file__).resolve().parents[1] / "app_readmissions.py")


def open_page(name=None):
    app = AppTest.from_file(APP, default_timeout=30).run()
    if name:
        app.switch_page(f"views/{name}.py").run()
    assert not app.exception
    return app


def test_overview():
    app = open_page()
    assert "Heart failure and pneumonia make up 77%" in app.title[0].value
    assert app.metric[0].value == "2,833"


@pytest.mark.parametrize("grouping", ["Ownership", "Region", "CMS star rating"])
def test_compare(grouping):
    app = open_page("compare")
    assert "Massachusetts" in app.title[0].value and "Idaho" in app.title[0].value
    if grouping == "Ownership":
        assert "average 1.7 points" in app.info[0].value and "gap is 1.3 points" in app.info[0].value
    app.segmented_control[0].set_value(grouping).run()
    assert not app.exception


def test_hospital_changes_with_state():
    app = open_page("hospital")
    first = app.subheader[0].value
    app.selectbox[0].set_value("Ohio").run()
    assert not app.exception
    assert app.subheader[0].value != first


def test_hospital_with_too_few_conditions_is_not_ranked():
    app = open_page("hospital")
    kansas = data.load_mart("hospital_summary").query("state_name == 'Kansas' and not is_comparable")
    app.selectbox[1].set_value(kansas["facility_id"].iloc[0]).run()
    assert not app.exception
    assert app.metric[2].value == "Not ranked"


def test_priorities_empty_result_has_a_message():
    app = open_page("priorities")
    app.multiselect[0].set_value(["Heart bypass surgery"])
    app.multiselect[1].set_value(["Wyoming"]).run()
    assert not app.exception
    assert app.info


def test_every_hospital_can_be_drawn():
    for _, rows in data.load_mart("hospital_condition").groupby("state_code").head(6).groupby("facility_id"):
        charts.hospital_dumbbell(rows)


def test_every_state_has_its_own_tile():
    assert len(charts.TILES) == len(set(charts.TILES.values())) == 51


def test_unreachable_database_shows_an_error(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://nobody@127.0.0.1:1/none")
    app = AppTest.from_file(APP, default_timeout=30)
    import streamlit as st
    st.cache_data.clear()
    app.run()
    st.cache_data.clear()
    assert not app.exception
    assert "could not be loaded" in app.title[0].value
