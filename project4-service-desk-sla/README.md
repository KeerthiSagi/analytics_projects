# RESOLVE: IT Service Desk SLA Analysis

[![Open RESOLVE in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/)

**Live app:** https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/

## What this project is about

IT support teams promise to deal with each ticket within a set time, called an SLA. In this company's data, more than a third of tickets missed that promise. RESOLVE looks at 24,644 real support tickets to find out why.

The main reason appears to be how time is counted, not only slow support. The clock seems to keep running until a ticket is closed, and most tickets sit for five days after the problem is fixed. About half of the missed Moderate and Low priority tickets were actually fixed in time, using time limits I estimated from the data.

![RESOLVE dashboard](docs/overview.png)

## Key findings

- **36.6% of tickets missed their SLA.**
- **86% of resolved tickets closed five days after the fix**, which looks like an automatic rule.
- **Passing tickets around goes with misses:** 22% missed when never reassigned, 86% when reassigned five or more times.
- **Recommendation:** check how the SLA clock is set up before spending money on faster support.

## Built with

SQL, DuckDB, Python, Streamlit, Plotly

## Run it yourself

Python 3.10 or later:

```bash
cd project4-service-desk-sla
pip install -r requirements.txt
streamlit run app_service_desk.py
```

<details>
<summary><b>Technical details: method, data, tests and limits</b></summary>

### Main findings

24,644 incidents opened from 29 February to 31 May 2016. **36.6% missed their SLA.**

1. **The SLA flag follows closing, not fixing.** For Moderate tickets (94% of the total), one cut-off on the time from opened to closed matches the flag 99.0% of the time. The best cut-off on time to resolution matches 90.0%.
2. **Resolved tickets wait five days to close.** 86% closed 120 to 121 hours after they were resolved, which looks like an automatic rule.
3. **About half of the misses were fixed in time.** 4,125 of 8,177 Moderate and Low misses (50%) would pass if the clock stopped at resolution with the same cut-off.
4. **The March peak is partly a closing backlog.** Very few tickets closed from 10 to 23 March, then 3,114 closed on 24 March.
5. **Handovers go with misses.** Tickets that were never reassigned missed 22% of the time; tickets reassigned five or more times missed 86%.

![Miss rate by weekdays elapsed: it steps from 0% to about 100% when timed from opened to closed](docs/why-slas-are-missed.png)

**What I would recommend:** confirm how the SLA clock is configured. If it does run to closure, stop it at resolution before spending money on faster support. Then look at tickets waiting for user information, which take 30% of open time.

### The dashboard

| Page | What it shows |
|---|---|
| Overview | Headline numbers, weekly trend, when tickets arrive |
| Why SLAs are missed | The two clocks compared, the five-day wait, the March stoppage |
| Where time goes | Open time by ticket state, effect of reassignments |
| Support groups | Each group against the miss rate expected for its priorities and months |
| Data and SQL | Data checks, limits, and the SQL that builds the tables |

Every chart has the SQL behind it in an expander.

### SQL

The analysis is in [`sql/`](sql/) and runs in DuckDB, so there is no database server to set up. Python only runs the queries and draws the charts.

| File | Technique |
|---|---|
| `02_incidents.sql` | `ROW_NUMBER()` to reduce 141,712 events to one row per incident |
| `03_state_time.sql` | `LEAD()` to measure time spent in each state |
| `sla_clock.sql` | Cross join against candidate cut-offs to test which clock fits |
| `groups.sql` | CTE baseline and join to compare actual with expected misses |

### How it works

```
event log (CSV) -> DuckDB tables built by sql/ -> one query per chart -> dashboard
```

| Path | Purpose |
|---|---|
| `app_service_desk.py` | Entry point, navigation and page setup |
| `sql/` | Build steps (`00` to `04`), chart queries and data checks |
| `desk/db.py` | Builds the database and runs the SQL files |
| `views/` | One file per page |
| `ui/` | Theme and shared components |
| `data/` | The event log, compressed |
| `tests/` | Automated tests |

### Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The 33 tests check the SQL against a hand-worked example and against pandas, and run every page with several filters.

### Limits

- One company, about three months in 2016.
- About 28% of ticket numbers in the period do not appear in the log, so true volume was probably higher.
- SLA targets are not published. The cut-offs (6 weekdays for Moderate, 14 for Low) are inferred from the flag. No target can be inferred for Critical and High, because nearly all of them missed.
- The automatic close rule and the March stoppage are read from timestamps, not confirmed by the company.
- 1,546 incidents have no resolved time and are left out of resolution-time figures.
- The reassignment result is an association. Harder tickets also get passed around more.

### Data

Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The copy in `data/` came from a public GitHub mirror, matches the event and incident counts UCI publishes, and was only compressed here.

</details>

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)

See my [other projects](../README.md).
