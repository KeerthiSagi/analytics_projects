"""SQL checked two ways: a small hand-worked log, and pandas on the real log."""

import pandas as pd
import pytest

from desk.db import DATA_FILE, Scope, build, run

COLUMNS = pd.read_csv(DATA_FILE, nrows=0).columns.tolist()


def event(number, state, updated, mod, made="true", resolved="?", closed="?", **extra):
    row = dict.fromkeys(COLUMNS, "?")
    row.update(number=number, incident_state=state, active="true", reassignment_count="0", reopen_count="0",
               sys_mod_count=str(mod), made_sla=made, opened_at="4/3/2016 09:00", sys_updated_at=updated,
               contact_type="Phone", priority="3 - Moderate", assignment_group="Group 1",
               resolved_at=resolved, closed_at=closed)
    row.update(extra)
    return row


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    a = dict(resolved="7/3/2016 09:00", closed="12/3/2016 09:00")  # Fri to Mon, closed Saturday
    b = dict(closed="4/3/2016 10:00", priority="1 - Critical", assignment_group="?")
    rows = [
        event("A", "New", "4/3/2016 09:00", 0, **a),
        event("A", "Active", "4/3/2016 11:00", 1, **a),
        event("A", "Resolved", "7/3/2016 09:00", 2, **a),
        event("A", "Closed", "12/3/2016 09:00", 3, made="false", **a),
        event("B", "-100", "4/3/2016 09:00", 0, **b),
        event("B", "Closed", "4/3/2016 10:00", 1, **b),
        event("LATE", "Closed", "2/7/2016 10:00", 0, **{**b, "opened_at": "1/7/2016 09:00"}),
    ]
    path = tmp_path_factory.mktemp("log") / "small.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return build(path)


def test_incident_values_by_hand(small):
    t = small.execute("SELECT * FROM incidents ORDER BY incident_id").df().set_index("incident_id")
    assert list(t.index) == ["A", "B"]  # LATE was opened after May
    assert t.loc["A", "missed_sla"] and not t.loc["B", "missed_sla"]
    assert t.loc["A", "hours_to_resolve"] == 72
    assert t.loc["A", "hours_resolved_to_closed"] == 120
    assert t.loc["A", "weekdays_to_resolve"] == 1  # only Friday counts
    assert t.loc["A", "weekdays_to_close"] == 6    # Friday, then Monday to Friday
    assert pd.isna(t.loc["B", "hours_to_resolve"])
    assert t.loc["B", "assignment_group"] == "Not recorded"


def test_state_time_by_hand(small):
    t = small.execute("SELECT * FROM state_time WHERE incident_id = 'A'").df().set_index("state")["hours"]
    assert t.to_dict() == {"New": 2, "Active": 70, "Resolved": 120}


@pytest.fixture(scope="module")
def con():
    return build()


@pytest.fixture(scope="module")
def reference():
    """The same incident table, worked out independently in pandas."""
    df = pd.read_csv(DATA_FILE, dtype=str, keep_default_na=False)
    last = df.groupby("number").tail(1).copy()  # the file lists each incident's events in order
    for c in ("opened_at", "resolved_at", "closed_at"):
        last[c] = pd.to_datetime(last[c].replace("?", None), format="%d/%m/%Y %H:%M")
    last = last[(last["opened_at"] >= "2016-02-29") & (last["opened_at"] < "2016-06-01")]
    last["missed"] = last["made_sla"] == "false"
    last["hours"] = (last["resolved_at"] - last["opened_at"]).dt.total_seconds() / 3600
    return last


def test_kpis_match_pandas(con, reference):
    k = run(con, "kpis", Scope()).iloc[0]
    assert k["incidents"] == len(reference) == 24644
    assert k["missed"] == reference["missed"].sum()
    assert k["median_hours"] == pytest.approx(reference["hours"].median())
    assert k["p90_hours"] == pytest.approx(reference["hours"].quantile(0.9))


def test_filters_match_pandas(con, reference):
    scope = Scope(priorities=("3 - Moderate",), months=("2016-04",), groups=("Group 70",))
    want = reference[(reference["priority"] == "3 - Moderate") & (reference["opened_at"].dt.month == 4)
                     & (reference["assignment_group"] == "Group 70")]
    k = run(con, "kpis", scope).iloc[0]
    assert (k["incidents"], k["missed"]) == (len(want), want["missed"].sum())


@pytest.mark.parametrize("name", ["weekly_trend", "arrivals", "by_priority", "reassignments"])
def test_breakdowns_add_up(con, name):
    assert run(con, name, Scope())["incidents"].sum() == 24644


def test_every_incident_ends_closed(con):
    states = con.execute(
        "SELECT DISTINCT arg_max(state, (updated_at, update_no, event_id)) FROM events GROUP BY incident_id"
    ).fetchall()
    assert states == [("Closed",)]


def test_state_shares_total_one(con):
    assert run(con, "state_share", Scope())["share"].sum() == pytest.approx(1)


def test_expected_misses_balance(con):
    g = run(con, "groups", Scope(), min_incidents=1)
    assert g["incidents"].sum() == 24644
    assert g["extra_misses"].sum() == pytest.approx(0, abs=1e-6)


def test_closing_clock_explains_the_flag(con):
    c = run(con, "sla_clock", Scope(priorities=("3 - Moderate",)))
    best = c.loc[c.groupby("clock")["agreement"].idxmax()].set_index("clock")
    assert best.loc["Opened to closed", "cutoff"] == 6
    assert best.loc["Opened to closed", "agreement"] > 0.98
    assert best.loc["Opened to resolved", "agreement"] < 0.91


def test_what_if_matches_pandas(con, reference):
    import numpy as np
    m = reference[(reference["priority"] == "3 - Moderate") & reference["resolved_at"].notna() & reference["missed"]]
    days = np.busday_count(m["opened_at"].to_numpy("M8[D]"), m["resolved_at"].to_numpy("M8[D]"))
    row = run(con, "sla_what_if", Scope()).set_index("priority").loc["3 - Moderate"]
    assert row["missed"] == len(m)
    assert row["missed_but_resolved_in_time"] == (days <= 6).sum()
