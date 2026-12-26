# RETURN: Hospital Readmissions Analysis

[![Open RETURN in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/)

**Live app:** https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/

## What this project is about

When patients go back to hospital within 30 days of leaving, it is hard on them and can cost the hospital Medicare payments. RETURN uses public Medicare data on 3,055 US hospitals to show where this happens more often than expected, and for which conditions.

Two conditions, heart failure and pneumonia, make up 77% of the readmissions above what Medicare expects. The dashboard compares states and hospital types, looks up any single hospital, and lists where the gaps are largest.

![RETURN dashboard](docs/overview.png)

## Key findings

- **Heart failure and pneumonia make up 77%** of readmissions above expected, about 9,400 of 12,200.
- **A few hospitals account for much of the gap:** the top 10% of those above expected on any condition hold 48% of it.
- **For-profit hospitals average 1.7 points higher than non-profits**, or 1.3 points when compared within the same state.
- These are differences, not causes, and a hospital above expected is not always penalized.

## Built with

PostgreSQL, SQL, Python, Streamlit, Plotly

## Run it yourself

Python 3.10 or later:

```bash
cd project5-hospital-readmissions
pip install -r requirements.txt
streamlit run app_readmissions.py
```

<details>
<summary><b>Technical details: method, data, tests and limits</b></summary>

### What the data shows

Results are for July 2021 to June 2024, the period behind Medicare's fiscal year 2026 payments.

- **Heart failure and pneumonia make up 77%** of readmissions above expected, about 9,400 of 12,200.
- **The gap is concentrated.** Of the 2,023 hospitals with any published readmissions above expected, the top 10% account for 48% of them.
- **For-profit hospitals average 1.7 points higher than non-profits.** Comparing hospitals only within the same state, the gap is 1.3 points, so location explains part of it but not all.
- **Massachusetts is furthest above expected (+3.7%) and Idaho furthest below (-5.8%)**, among states with at least 10 comparable hospitals.
- **Results vary by condition within a hospital.** The strongest correlation between two conditions is 0.37 (heart failure and pneumonia).

### Dashboard

| Page | What it answers |
|---|---|
| Overview | Which conditions have the most readmissions above expected? |
| Compare states and groups | How do states, ownership types, regions and star ratings differ? |
| Find a hospital | How does one hospital compare with what is expected for its patients? |
| Priority list | Which hospital and condition pairs have the largest gaps? Filter and download as CSV. |

![Compare states and groups page](docs/compare.png)

### How it works

```
CMS files -> staging (text) -> core (star schema) -> mart (views) -> dashboard
```

| File | Purpose |
|---|---|
| `sql/01_schema.sql` | Tables, keys and constraints |
| `sql/02_reference_data.sql` | States, regions and conditions |
| `sql/03_transform.sql` | Cleaning and typing |
| `sql/04_marts.sql` | Metric definitions, as views |
| `sql/05_quality_checks.sql` | Eight checks that stop the build if they fail |
| `sql/analysis/` | Six business questions, one query each |
| `pipeline.py` | Loads the files, runs the SQL and exports the views |

The core schema has one fact table (`fact_readmission`, one row per hospital and condition) and three dimensions (`dim_hospital`, `dim_condition`, `dim_state`). The queries use window functions, percentiles, correlation and confidence intervals.

The dashboard reads PostgreSQL when `DATABASE_URL` is set. Otherwise it reads the exported views in `data/marts/`, so it also runs where no database is available.

### Run it

Dashboard only:

```bash
cd project5-hospital-readmissions
pip install -r requirements.txt
streamlit run app_readmissions.py
```

Rebuild the database first (needs PostgreSQL; tested on version 16). The build drops and recreates the `staging`, `core` and `mart` schemas, so give it its own database:

```bash
createdb readmissions
export DATABASE_URL=postgresql://localhost/readmissions
python pipeline.py build
psql $DATABASE_URL -f sql/analysis/02_ownership_within_state.sql
```

`python pipeline.py download` fetches the latest files from CMS first. A new fiscal year will change the results, and some tests and the dates in the app text are specific to fiscal year 2026.

### Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The 22 tests recompute the SQL results from the raw files in pandas and run every dashboard page.

### Data

Both files are real, public data from the Centers for Medicare & Medicaid Services, downloaded on December 25, 2026. Nothing is synthetic.

- [Hospital Readmissions Reduction Program](https://data.cms.gov/provider-data/dataset/9n3s-kdb3), fiscal year 2026: 3,055 hospitals, 6 conditions, 18,330 rows. 2,833 hospitals have at least one score.
- [Hospital General Information](https://data.cms.gov/provider-data/dataset/xubh-q36u), October 2026: ownership, city and star rating. 37 of the 3,055 hospitals are no longer listed there and are kept with ownership "Unknown".

### Limits

- **Hidden counts.** Medicare hides counts when a hospital had 10 or fewer readmissions. Totals leave those hospitals out, which understates surgery most: 82.5% of hospitals scored on hip/knee replacement have hidden counts.
- **Above expected does not mean penalized.** The payment rule compares hospitals with a peer group based on patients who also have Medicaid. These files do not include that, so RETURN does not estimate penalties.
- **Small hospitals look closer to average.** Medicare's model pulls results based on few patients toward the average.
- **Star ratings overlap.** Readmissions are one input to the star rating, so that comparison is not independent evidence.
- **Differences, not causes.** The analysis shows where gaps are, not why.

</details>

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)

See my [other projects](../README.md).
