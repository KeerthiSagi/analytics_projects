# VERDICT: Game A/B Test Analyzer

[![Open VERDICT in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/)

**Live app:** https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/

## What this project is about

Cookie Cats is a mobile puzzle game that stops players at a "gate", where they wait or pay to go on. The makers tested moving the first gate from level 30 to level 40 to see if more players would keep playing. VERDICT takes the results for 90,189 real players and turns them into a clear decision.

The answer is **don't ship the change**. Fewer players came back after 7 days with the later gate (18.2%, against 19.0%). The two test groups were not split evenly, so the harm is likely but not proven, and the app recommends finding the cause and testing again.

![VERDICT dashboard](docs/decision.png)

## Key findings

- **No measure showed a gain** from moving the gate to level 40.
- **The groups were uneven:** the level 40 group had 789 more players, which a fair split would produce about 0.9% of the time.
- **Among players who could reach a gate**, the drop is not statistically significant.
- **Recommendation:** keep the gate at level 30, find out why the split was uneven, and repeat the test.

## Built with

Python, SciPy, A/B testing, Bayesian statistics, Streamlit, Plotly

## Run it yourself

Python 3.10 or later:

```bash
cd project6-ab-test-analyzer
pip install -r requirements.txt
streamlit run app_ab_test.py
```

<details>
<summary><b>Technical details: method, data, tests and limits</b></summary>

### The answer

**Don't ship. Keep the gate at level 30.**

| Day-7 retention | Gate at 30 | Gate at 40 | Difference | 95% interval |
|---|---|---|---|---|
| All players, as recorded | 19.02% | 18.20% | −0.82 pts | −1.33 to −0.31 |
| Players with 30+ rounds, who could reach the gate | 43.88% | 43.00% | −0.87 pts | −1.94 to +0.19 |

No estimate shows a gain from moving the gate. How harmful the move would be is less certain than the first row suggests:

- **The groups are uneven.** The level 40 group has 789 more players, which a fair 50/50 split would produce about 0.9% of the time.
- **The extra players quit early.** They played fewer than 30 rounds, so they could not have met either gate. That points to a problem with assignment or recording, not to the gate.
- **Only about 39% of the drop comes from players who could have reached a gate.** Looking at those players alone, the difference is no longer statistically significant (p = 0.108).

The decision still holds, because a change should show a gain before it ships. The app recommends finding the cause of the uneven split and repeating the test.

### What the app shows

- **Decision:** the recommendation, the evidence behind it and a memo to download
- **Results:** day-1 and day-7 retention, and a breakdown of where the drop comes from
- **Can we trust the test?** Checks on the split between groups, extreme values and the limits of the data
- **Plan the next test:** a calculator for sample size and test length

### Methods

Two-proportion z-tests and confidence intervals, a sample ratio mismatch test, Holm correction for two measures, Bayesian estimates, a stress test for the uneven groups, midpoint decomposition and power analysis. Details and assumptions are in [docs/TECHNICAL_DOCUMENTATION.md](docs/TECHNICAL_DOCUMENTATION.md).

### How it works

| Path | Purpose |
|---|---|
| `app_ab_test.py` | Entry point, navigation and page setup |
| `verdict/` | Data validation, statistics and the decision rule |
| `views/` | One file per page |
| `ui/` | Charts, colours and sidebar settings |
| `tests/` | Automated tests |

### Dataset

`data/cookie_cats.csv` is real data, with no synthetic rows. It has 90,189 players who installed the game during the test, with their group, rounds played in the first 14 days, and whether they came back 1 day and 7 days after installing.

The game was developed by Tactile Entertainment. The dataset became widely known through DataCamp's project "Mobile Games A/B Testing with Cookie Cats" and is [also on Kaggle](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing). No license was found with it.

### Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The 32 tests cover hand-worked examples, comparisons with statsmodels, a simulation of the sample size formula, the decision rule, data validation and every page of the app.

### Limits

- No purchase data, so the effect on revenue is unknown.
- The data has rounds played, not levels reached, so who met a gate is inferred.
- The cause of the uneven split cannot be found from this file.
- The decision rule was written for this project after the data was public, not registered before the test.

</details>

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)

See my [other projects](../README.md).
