"""Statistics for a two-group experiment. Pure functions, no Streamlit.

Every difference is treatment minus control, as a proportion (0.01 = 1 point).
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, sqrt

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class Comparison:
    """Two retention rates, their difference and how certain it is."""

    n_control: int
    n_treatment: int
    kept_control: int
    kept_treatment: int
    diff: float
    low: float
    high: float
    p_value: float

    @property
    def rate_control(self) -> float:
        return self.kept_control / self.n_control

    @property
    def rate_treatment(self) -> float:
        return self.kept_treatment / self.n_treatment

    @property
    def relative(self) -> float:
        return self.diff / self.rate_control if self.rate_control else float("nan")


def compare_proportions(
    kept_control: int, n_control: int, kept_treatment: int, n_treatment: int,
    confidence: float = 0.95,
) -> Comparison:
    """Two-sided z-test (pooled) with a Wald interval (unpooled) for the difference."""
    if min(n_control, n_treatment) <= 0:
        raise ValueError("Both groups need at least one player.")
    p_c, p_t = kept_control / n_control, kept_treatment / n_treatment
    diff = p_t - p_c
    pooled = (kept_control + kept_treatment) / (n_control + n_treatment)
    se_pooled = sqrt(pooled * (1 - pooled) * (1 / n_control + 1 / n_treatment))
    p_value = float(2 * stats.norm.sf(abs(diff) / se_pooled)) if se_pooled else 1.0
    se = sqrt(p_c * (1 - p_c) / n_control + p_t * (1 - p_t) / n_treatment)
    margin = stats.norm.ppf(0.5 + confidence / 2) * se
    return Comparison(int(n_control), int(n_treatment), int(kept_control), int(kept_treatment),
                      float(diff), float(diff - margin), float(diff + margin), p_value)


def sample_ratio_p_value(n_control: int, n_treatment: int) -> float:
    """Chance of a split at least this uneven if players were assigned 50/50."""
    return float(stats.binomtest(int(n_control), int(n_control + n_treatment), 0.5).pvalue)


def posterior_difference(c: Comparison, draws: int = 100_000, seed: int = 7) -> np.ndarray:
    """Draws of treatment minus control, from Beta posteriors with a flat prior."""
    rng = np.random.default_rng(seed)
    control = rng.beta(1 + c.kept_control, 1 + c.n_control - c.kept_control, draws)
    treatment = rng.beta(1 + c.kept_treatment, 1 + c.n_treatment - c.kept_treatment, draws)
    return treatment - control


def holm(p_values: list[float]) -> list[float]:
    """Holm-adjusted p-values, returned in the original order."""
    order = np.argsort(p_values)
    adjusted, running = [0.0] * len(p_values), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p_values) - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted


def players_per_group(
    baseline: float, effect: float, power: float = 0.80, alpha: float = 0.05,
) -> int:
    """Players needed in each group to detect an absolute change of `effect`."""
    target = baseline + effect
    if effect == 0 or not 0 < baseline < 1 or not 0 < target < 1:
        raise ValueError("Rates must stay between 0 and 1, and the effect cannot be zero.")
    average = (baseline + target) / 2
    z_alpha, z_power = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    numerator = (
        z_alpha * sqrt(2 * average * (1 - average))
        + z_power * sqrt(baseline * (1 - baseline) + target * (1 - target))
    ) ** 2
    return ceil(numerator / effect**2)
