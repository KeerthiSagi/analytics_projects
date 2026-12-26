"""The experiment analysis: health checks, estimates, decision and memo."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from scipy import stats

from verdict.data import CONTROL, OUTLIER_ROUNDS, TREATMENT
from verdict.stats import (
    Comparison, compare_proportions, holm, posterior_difference, sample_ratio_p_value,
)

PRIMARY = "retention_7"
SECONDARY = "retention_1"
# Clearing 29 levels takes at least 29 rounds, so players below this never met
# either gate. Do not raise it past 30: how many rounds players go on to play
# after level 30 is itself affected by the gate.
DEFAULT_CUTOFF = 30
SRM_ALERT = 0.01
BANDS = [(0, 0, "0"), (1, 9, "1–9"), (10, 19, "10–19"), (20, 29, "20–29"),
         (30, 39, "30–39"), (40, 99, "40–99"), (100, None, "100+")]


def compare(df: pd.DataFrame, metric: str, confidence: float = 0.95) -> Comparison:
    kept = df.groupby("version")[metric].agg(["sum", "size"])
    c, t = kept.loc[CONTROL], kept.loc[TREATMENT]
    return compare_proportions(c["sum"], c["size"], t["sum"], t["size"], confidence)


def rebalance(c: Comparison, confidence: float = 0.95) -> Comparison:
    """Stress test: pad the smaller group until the groups are equal.

    Every added player counts as one who never came back. When control is the
    smaller group, as here, this is the harshest assumption against control.
    """
    n = max(c.n_control, c.n_treatment)
    return compare_proportions(c.kept_control, n, c.kept_treatment, n, confidence)


def split_by_band(df: pd.DataFrame) -> pd.DataFrame:
    """Players in each group by rounds played, with a 50/50 check per band."""
    rows = []
    for low, high, label in BANDS:
        in_band = df["sum_gamerounds"] >= low
        if high is not None:
            in_band &= df["sum_gamerounds"] <= high
        counts = df.loc[in_band, "version"].value_counts()
        n_c, n_t = int(counts.get(CONTROL, 0)), int(counts.get(TREATMENT, 0))
        rows.append({"rounds": label, "control": n_c, "treatment": n_t, "gap": n_t - n_c,
                     "p_value": sample_ratio_p_value(n_c, n_t) if n_c + n_t else 1.0})
    return pd.DataFrame(rows)


def decompose(before: Comparison, after: Comparison) -> dict[str, float]:
    """Split the overall difference into three parts that add up exactly.

    before / after are the players below and at or above the rounds cutoff.
    Uses midpoint weights, so neither group is treated as the base.
    """
    share_c = after.n_control / (after.n_control + before.n_control)
    share_t = after.n_treatment / (after.n_treatment + before.n_treatment)
    share = (share_c + share_t) / 2
    gap = ((after.rate_control + after.rate_treatment)
           - (before.rate_control + before.rate_treatment)) / 2
    return {
        "after": share * after.diff,
        "before": (1 - share) * before.diff,
        "mix": (share_t - share_c) * gap,
    }


@dataclass(frozen=True)
class Decision:
    ship: bool
    evidence: str   # "clear gain", "clear harm", "leans harmful" or "inconclusive"
    headline: str
    reason: str


def decide(everyone: Comparison, reached: Comparison, srm_p: float) -> Decision:
    """The change must earn its place: anything short of a clear gain is not shipped."""
    if everyone.low > 0 and reached.low > 0 and srm_p >= SRM_ALERT:
        return Decision(True, "clear gain", "Ship it: move the gate to level 40",
                        "Day-7 retention rose for all players and for those who could have reached "
                        "the gate, and the groups were split as planned.")
    keep = "Don't ship: keep the gate at level 30"
    if everyone.high < 0 and reached.high < 0 and srm_p >= SRM_ALERT:
        return Decision(False, "clear harm", keep,
                        "Day-7 retention fell for all players and for those who could have reached the gate.")
    if everyone.diff < 0 and reached.diff < 0:
        return Decision(False, "leans harmful", keep,
                        "Moving the gate showed no gain on any retention measure, and day-7 retention "
                        "was lower. How much lower is uncertain, because the two groups were not "
                        "split evenly.")
    return Decision(False, "inconclusive", keep,
                    "The test does not show a dependable gain in day-7 retention.")


@dataclass(frozen=True)
class Analysis:
    confidence: float
    cutoff: int
    outlier_removed: bool
    n_players: int
    srm_p: float
    srm_p_before: float
    srm_p_after: float
    day7: Comparison
    day1: Comparison
    day7_before: Comparison
    day7_after: Comparison
    day7_rebalanced: Comparison
    parts: dict[str, float]
    prob_worse: float
    prob_worse_after: float
    rounds_p: float
    median_control: float
    median_treatment: float
    bands: pd.DataFrame
    decision: Decision

    @property
    def missing_players(self) -> int:
        return self.day7.n_treatment - self.day7.n_control

    @property
    def adjusted_p(self) -> tuple[float, float]:
        """Holm-adjusted p-values for day 7 and day 1."""
        day7, day1 = holm([self.day7.p_value, self.day1.p_value])
        return day7, day1


def analyse(
    df: pd.DataFrame, confidence: float = 0.95, cutoff: int = DEFAULT_CUTOFF,
    remove_outlier: bool = False,
) -> Analysis:
    if remove_outlier:
        df = df[df["sum_gamerounds"] < OUTLIER_ROUNDS]
    before, after = df[df["sum_gamerounds"] < cutoff], df[df["sum_gamerounds"] >= cutoff]
    day7 = compare(df, PRIMARY, confidence)
    day7_before = compare(before, PRIMARY, confidence)
    day7_after = compare(after, PRIMARY, confidence)
    srm_p = sample_ratio_p_value(day7.n_control, day7.n_treatment)
    rounds = df.groupby("version")["sum_gamerounds"]
    rounds_test = stats.mannwhitneyu(rounds.get_group(CONTROL), rounds.get_group(TREATMENT))
    return Analysis(
        confidence=confidence, cutoff=cutoff, outlier_removed=remove_outlier, n_players=len(df),
        srm_p=srm_p,
        srm_p_before=sample_ratio_p_value(day7_before.n_control, day7_before.n_treatment),
        srm_p_after=sample_ratio_p_value(day7_after.n_control, day7_after.n_treatment),
        day7=day7, day1=compare(df, SECONDARY, confidence),
        day7_before=day7_before, day7_after=day7_after,
        day7_rebalanced=rebalance(day7, confidence),
        parts=decompose(day7_before, day7_after),
        prob_worse=float((posterior_difference(day7) < 0).mean()),
        prob_worse_after=float((posterior_difference(day7_after) < 0).mean()),
        rounds_p=float(rounds_test.pvalue),
        median_control=float(rounds.median()[CONTROL]),
        median_treatment=float(rounds.median()[TREATMENT]),
        bands=split_by_band(df), decision=decide(day7, day7_after, srm_p),
    )


# ------------------------------------------------------------------
# Text
# ------------------------------------------------------------------

def points(x: float) -> str:
    """0.0082 -> '+0.82 pts' (with a real minus sign for negatives)."""
    return f"{x * 100:+.2f} pts".replace("-", "−")


def interval(c: Comparison) -> str:
    return f"{points(c.low).removesuffix(' pts')} to {points(c.high)}"


def p_text(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def estimates(a: Analysis) -> list[tuple[str, Comparison]]:
    """The day-7 estimates that the decision rests on, in reading order."""
    return [
        ("All players, as recorded", a.day7),
        ("All players, after evening out the groups", a.day7_rebalanced),
        (f"Played {a.cutoff}+ rounds (could reach the gate)", a.day7_after),
        (f"Under {a.cutoff} rounds (could not reach it)", a.day7_before),
    ]


def memo(a: Analysis) -> str:
    rows = "\n".join(
        f"| {name} | {c.rate_control:.2%} | {c.rate_treatment:.2%} | {points(c.diff)} | {interval(c)} | {p_text(c.p_value)} |"
        for name, c in estimates(a)
    )
    level = f"{a.confidence:.0%}"
    return f"""# Decision memo: moving the first gate in Cookie Cats

**{a.decision.headline}.** {a.decision.reason}

## The test

{a.n_players:,} new players were assigned to meet the first gate at level 30 (control) or level 40
(treatment). The main measure is day-7 retention: whether a player was back 7 days after installing.

## Day-7 retention

| Players | Gate at 30 | Gate at 40 | Difference | {level} interval | p-value |
|---|---|---|---|---|---|
{rows}

Day-1 retention: {a.day1.rate_control:.2%} with the gate at 30 and {a.day1.rate_treatment:.2%} at 40
({points(a.day1.diff)}, {p_text(a.day1.p_value)}).

## How far to trust it

- The groups differ by {abs(a.missing_players):,} players ({p_text(a.srm_p)} for a 50/50 split).
- Among players under {a.cutoff} rounds, who could not have reached either gate, the split check gives
  {p_text(a.srm_p_before)}. Among players with {a.cutoff}+ rounds it gives {p_text(a.srm_p_after)}.
- "After evening out the groups" adds the missing players to the smaller group and assumes that none of them returned.

## Next steps

1. Find out why the groups are uneven before running another test on the same system.
2. Log the moment each player reaches the gate, so the next test can compare only those players.
3. Record purchases. This data has none, so it cannot show the effect on revenue.
"""
