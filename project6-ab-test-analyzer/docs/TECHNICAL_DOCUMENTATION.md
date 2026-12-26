# Technical documentation

## Structure

| Path | Purpose |
|---|---|
| `app_ab_test.py` | Entry point, navigation and page setup |
| `verdict/data.py` | Loading and validation |
| `verdict/stats.py` | Statistical functions |
| `verdict/analysis.py` | Combines the statistics into estimates, a decision and a memo |
| `ui/` | Colours, charts and sidebar settings |
| `views/` | One file per page |
| `tests/` | Automated tests |

## Measures

- **Primary: day-7 retention.** Players who came back 7 days after installing, divided by all players in the group.
- **Secondary: day-1 retention.** The same, 1 day after installing.
- All differences are level 40 minus level 30, in percentage points.

## Methods

**Difference and p-value.** Two-sided z-test for two proportions with a pooled standard error. The interval uses the unpooled standard error, so near a threshold the two can disagree slightly.

**Split check.** Exact binomial test against 50/50. The app raises an alert below p = 0.01. The observed value is 0.0087, so a stricter threshold such as 0.001 would not raise it for all players. Among players under 30 rounds the value is 0.0005, which would.

**Who could reach a gate.** The data has rounds played, not levels reached. Clearing 29 levels takes at least 29 rounds, so a player under 30 rounds is treated as never having met a gate. This assumes that the gate is the only difference between the two versions and that rounds are recorded correctly. Using 29 instead of 30 gives the same decision. The cutoff should not go above 30, because rounds played after level 30 are themselves affected by the gate.

**Evening out the groups.** The smaller group is padded with players who never came back until both groups are the same size. With control the smaller group, this is the harshest assumption against control. The difference becomes −0.49 points (95% interval −0.99 to +0.01).

**Breakdown of the drop.** The total difference splits into lower retention among players with 30+ rounds, lower retention among players under 30 rounds, and a different mix of the two. Weights are the average of both groups, so the parts add up exactly.

**Chance of being worse.** Beta posteriors with a flat prior and 100,000 seeded draws.

**Sample size.** Normal approximation for two proportions with a two-sided test.

## Decision rule

Ship only if all three hold:

1. The day-7 interval for all players is above zero.
2. The day-7 interval for players who could reach the gate is above zero.
3. The split check does not raise an alert.

Otherwise keep the gate at level 30. The rule was written for this project after the data was public. It was not registered before the test, and splitting players at 30 rounds was also a choice made afterwards.

## Limitations

- No purchase data, so the effect on revenue is unknown.
- No record of who actually met a gate.
- The cause of the uneven split cannot be found from this file.
- The original test plan and dates are not in the data.
