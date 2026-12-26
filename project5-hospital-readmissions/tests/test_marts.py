"""Recompute the marts from the raw CMS files in pandas and compare with the SQL output."""

from pathlib import Path

import pandas as pd
import pytest

from readmissions import data

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


@pytest.fixture(scope="module")
def raw():
    frame = pd.read_csv(RAW / "hrrp_fy2026.csv", dtype=str, keep_default_na=False)
    for column in ("Number of Discharges", "Excess Readmission Ratio", "Predicted Readmission Rate",
                   "Expected Readmission Rate", "Number of Readmissions"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["excess"] = (frame["Number of Discharges"] * (
        frame["Predicted Readmission Rate"] - frame["Expected Readmission Rate"]) / 100)
    return frame[frame["Excess Readmission Ratio"].notna()]


@pytest.fixture(scope="module")
def marts():
    return {name: data.load_mart(name) for name in data.MARTS}


def test_every_scored_pair_is_present(raw, marts):
    assert len(marts["hospital_condition"]) == len(raw) == 11720


def test_leading_zeros_survive(marts):
    assert marts["hospital_condition"]["facility_id"].str.len().eq(6).all()


def test_flags_are_booleans(marts):
    assert marts["hospital_summary"]["is_comparable"].dtype == bool
    assert marts["state_summary"]["enough_hospitals"].dtype == bool


def test_condition_totals(raw, marts):
    codes = {"Heart attack": "AMI", "Heart failure": "HF", "Pneumonia": "PN", "COPD": "COPD",
             "Heart bypass surgery": "CABG", "Hip/knee replacement": "HIP-KNEE"}
    for row in marts["condition_summary"].itertuples():
        part = raw[raw["Measure Name"] == f"READM-30-{codes[row.condition_name]}-HRRP"]
        assert row.hospitals_scored == len(part)
        assert row.reported_readmissions == part["Number of Readmissions"].sum()
        assert row.readmissions_above_expected == pytest.approx(
            part.loc[part["excess"] > 0, "excess"].sum(), abs=1)
        assert row.pct_above_expected == pytest.approx(
            (part["Excess Readmission Ratio"] > 1).mean() * 100, abs=0.06)


def test_state_means(raw, marts):
    hospitals = raw.groupby(["State", "Facility ID"])["Excess Readmission Ratio"].agg(["mean", "size"])
    expected = hospitals[hospitals["size"] >= 3].groupby("State")["mean"].agg(["mean", "size"])
    actual = marts["state_summary"].set_index("state_code")
    assert set(actual.index) == set(expected.index)
    for state, row in expected.iterrows():
        assert actual.at[state, "mean_ratio"] == pytest.approx(row["mean"], abs=0.0002)
        assert actual.at[state, "hospitals"] == row["size"]


def test_ownership_groups(raw, marts):
    info = pd.read_csv(RAW / "hospital_general_information.csv", dtype=str).set_index("Facility ID")
    hospitals = raw.groupby("Facility ID")["Excess Readmission Ratio"].agg(["mean", "size"])
    hospitals = hospitals[hospitals["size"] >= 3].join(info["Hospital Ownership"])
    for_profit = hospitals[hospitals["Hospital Ownership"].isin(["Proprietary", "Physician"])]["mean"]
    row = marts["group_summary"].set_index("group_name").loc["For-profit"]
    assert row["hospitals"] == len(for_profit)
    assert row["mean_ratio"] == pytest.approx(for_profit.mean(), abs=0.0002)
    half = 1.96 * for_profit.std() / len(for_profit) ** 0.5
    assert row["ci_low"] == pytest.approx(for_profit.mean() - half, abs=0.0002)


def test_correlations(raw, marts):
    wide = raw.pivot(index="Facility ID", columns="Measure Name", values="Excess Readmission Ratio")
    pairs = marts["condition_correlation"].set_index(["condition_a", "condition_b"])
    assert len(pairs) == 15
    assert pairs.at[("Heart failure", "Pneumonia"), "correlation"] == pytest.approx(
        wide["READM-30-HF-HRRP"].corr(wide["READM-30-PN-HRRP"]), abs=0.001)


def test_priority_list_filters_and_order(marts):
    rows = marts["hospital_condition"]
    everything = data.priority_list(rows, [], [], [])
    assert everything["excess_readmissions"].is_monotonic_decreasing
    assert (everything["excess_readmissions"] > 0).all()
    some = data.priority_list(rows, ["COPD"], ["Kansas", "Ohio"], ["Non-profit"])
    assert 0 < len(some) < len(everything)
    assert set(some["condition_name"]) == {"COPD"}
    assert set(some["state_name"]) <= {"Kansas", "Ohio"}


@pytest.mark.parametrize("ratio, text", [
    (1.0372, "3.7% above expected"), (0.9419, "5.8% below expected"), (1.0002, "in line with expected")])
def test_ratio_as_percent(ratio, text):
    assert data.ratio_as_percent(ratio) == text


def test_unknown_mart_is_rejected():
    with pytest.raises(ValueError):
        data.load_mart("hospital; DROP SCHEMA mart")
