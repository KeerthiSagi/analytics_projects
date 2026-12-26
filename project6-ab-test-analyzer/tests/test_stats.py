import numpy as np
import pytest
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest

from verdict.stats import (
    compare_proportions, holm, players_per_group, posterior_difference, sample_ratio_p_value,
)


def test_difference_worked_by_hand():
    c = compare_proportions(20, 100, 30, 100)
    assert c.diff == pytest.approx(0.10)
    # SE = sqrt(0.2*0.8/100 + 0.3*0.7/100) = 0.060828; 1.96 * SE = 0.11922
    assert (c.low, c.high) == pytest.approx((-0.01922, 0.21922), abs=1e-4)
    assert c.relative == pytest.approx(0.5)


def test_matches_statsmodels():
    c = compare_proportions(8502, 44700, 8279, 45489)
    assert c.p_value == pytest.approx(proportions_ztest([8279, 8502], [45489, 44700])[1])
    low, high = confint_proportions_2indep(8279, 45489, 8502, 44700, method="wald", compare="diff")
    assert (c.low, c.high) == pytest.approx((low, high))


def test_higher_confidence_widens_the_interval():
    narrow = compare_proportions(20, 100, 30, 100, 0.90)
    wide = compare_proportions(20, 100, 30, 100, 0.99)
    assert wide.low < narrow.low and wide.high > narrow.high


def test_no_returning_players_is_handled():
    c = compare_proportions(0, 10, 0, 10)
    assert c.diff == 0 and c.p_value == 1.0


def test_empty_group_is_rejected():
    with pytest.raises(ValueError):
        compare_proportions(0, 0, 1, 10)


def test_sample_ratio():
    assert sample_ratio_p_value(500, 500) == pytest.approx(1.0)
    assert sample_ratio_p_value(400, 600) < 1e-6


def test_holm_matches_statsmodels():
    p = [0.04, 0.001, 0.03]
    assert holm(p) == pytest.approx(list(multipletests(p, method="holm")[1]))


def test_posterior_centres_on_the_observed_difference():
    c = compare_proportions(200, 1000, 300, 1000)
    draws = posterior_difference(c)
    assert draws.mean() == pytest.approx(0.10, abs=0.002)
    assert np.array_equal(draws, posterior_difference(c))  # seeded, so repeatable


def test_sample_size_delivers_the_promised_power():
    """Simulate many tests of the calculated size and count the detections."""
    n = players_per_group(0.19, 0.02, power=0.80)
    rng = np.random.default_rng(1)
    control, treatment = rng.binomial(n, 0.19, 4000), rng.binomial(n, 0.21, 4000)
    detected = np.mean([compare_proportions(c, n, t, n).p_value < 0.05 for c, t in zip(control, treatment)])
    assert detected == pytest.approx(0.80, abs=0.025)


@pytest.mark.parametrize("baseline,effect", [(0.19, 0), (0.99, 0.02), (0, 0.1)])
def test_impossible_sample_size_inputs_are_rejected(baseline, effect):
    with pytest.raises(ValueError):
        players_per_group(baseline, effect)
