import pandas as pd
import pytest

from verdict.analysis import analyse, decide, estimates, memo, rebalance
from verdict.data import DataValidationError, load_data, validate
from verdict.stats import compare_proportions


@pytest.fixture(scope="module")
def df():
    return load_data()


@pytest.fixture(scope="module")
def result(df):
    return analyse(df)


def test_dataset_size(df, result):
    assert len(df) == 90_189
    assert (result.day7.n_control, result.day7.n_treatment) == (44_700, 45_489)


def test_headline_numbers(result):
    assert result.day7.rate_control == pytest.approx(0.1902, abs=5e-5)
    assert result.day7.rate_treatment == pytest.approx(0.1820, abs=5e-5)
    assert result.day7.p_value == pytest.approx(0.0016, abs=5e-5)
    assert result.day1.p_value == pytest.approx(0.0744, abs=5e-5)


def test_imbalance_sits_among_players_who_never_reached_a_gate(result):
    assert result.srm_p < 0.01
    assert result.srm_p_before < 0.001
    assert result.srm_p_after > 0.5


def test_bands_account_for_every_player(result):
    assert result.bands["control"].sum() == result.day7.n_control
    assert result.bands["treatment"].sum() == result.day7.n_treatment


def test_parts_add_up_to_the_total(result):
    assert sum(result.parts.values()) == pytest.approx(result.day7.diff, abs=1e-12)


def test_rebalance_only_pads_the_smaller_group():
    c = rebalance(compare_proportions(20, 90, 30, 100))
    assert (c.n_control, c.n_treatment) == (100, 100)
    assert (c.kept_control, c.kept_treatment) == (20, 30)


@pytest.mark.parametrize("settings", [
    {}, {"confidence": 0.90}, {"confidence": 0.99}, {"remove_outlier": True}, {"cutoff": 29},
])
def test_decision_holds_under_every_setting(df, settings):
    a = analyse(df, **settings)
    assert not a.decision.ship
    assert all(c.diff < 0 for _, c in estimates(a))


GAIN = compare_proportions(1900, 10_000, 2200, 10_000)
LOSS = compare_proportions(2200, 10_000, 1900, 10_000)
FLAT = compare_proportions(1900, 10_000, 1905, 10_000)


def test_decision_rule():
    assert decide(GAIN, GAIN, 0.5).ship
    assert not decide(GAIN, GAIN, 0.001).ship          # broken split blocks a launch
    assert not decide(GAIN, FLAT, 0.5).ship            # gain must show among exposed players
    assert decide(LOSS, LOSS, 0.5).evidence == "clear harm"
    assert decide(FLAT, FLAT, 0.5).evidence == "inconclusive"


def test_memo_states_the_decision_and_the_caveat(result):
    text = memo(result)
    assert "Don't ship" in text and "789" in text and "nan" not in text


def test_bad_files_are_rejected(df):
    small = df.groupby("version").head(5)
    validate(small)
    for broken in (
        small.drop(columns="retention_7"),
        pd.concat([small, small.head(1)]),
        small[small["version"] == "gate_30"],
        small.assign(sum_gamerounds=-1),
        small.assign(retention_1="yes"),
    ):
        with pytest.raises(DataValidationError):
            validate(broken)
