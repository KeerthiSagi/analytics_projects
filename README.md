# Analytics Projects

![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white) ![SQL: PostgreSQL and DuckDB](https://img.shields.io/badge/SQL-PostgreSQL%20and%20DuckDB-4169E1) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![tests: 87](https://img.shields.io/badge/tests-87-2EA44F)

Three data analytics projects in IT operations, healthcare and gaming. Each one starts from real public data, answers a business question, and presents the result in an interactive Streamlit dashboard.

| Project | Domain | Question | Live app |
|---|---|---|---|
| [**RESOLVE**](project4-service-desk-sla) | IT operations | Why do support tickets miss their SLA? | [Open RESOLVE](https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/) |
| [**RETURN**](project5-hospital-readmissions) | Healthcare | Where are hospital readmissions higher than expected? | [Open RETURN](https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/) |
| [**VERDICT**](project6-ab-test-analyzer) | Product and gaming | Should a mobile game move its gate from level 30 to level 40? | [Open VERDICT](https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/) |

## RESOLVE: IT Service Desk SLA Analysis

[![Open RESOLVE in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/)

**Live app:** https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/

![RESOLVE overview page](project4-service-desk-sla/docs/overview.png)

- **36.6% of 24,644 tickets missed their SLA.** The clock appears to run until a ticket is closed, not until it is fixed.
- **About half of the Moderate and Low misses were fixed in time**, using cut-offs inferred from the data.
- **Recommendation:** confirm how the SLA clock is configured before spending money on faster support.

**Tools:** SQL (window functions, CTEs), DuckDB, Python, Streamlit, Plotly. [Read more](project4-service-desk-sla/README.md)

## RETURN: Hospital Readmissions Analysis

[![Open RETURN in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/)

**Live app:** https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/

![RETURN overview page](project5-hospital-readmissions/docs/overview.png)

- **Heart failure and pneumonia make up 77%** of readmissions above what Medicare expects.
- **The gap is concentrated:** among hospitals with readmissions above expected, the top 10% account for 48% of them.
- **Output:** a filterable priority list of the hospital and condition pairs with the largest gaps.

**Tools:** PostgreSQL (star schema, views, quality checks), SQL, Python, Streamlit, Plotly. [Read more](project5-hospital-readmissions/README.md)

## VERDICT: Game A/B Test Analyzer

[![Open VERDICT in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/)

**Live app:** https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/

![VERDICT decision page](project6-ab-test-analyzer/docs/decision.png)

- **Don't ship the change.** Day-7 retention was 18.2% with the gate at level 40 and 19.0% at level 30, across 90,189 players.
- **The test groups were uneven**, so the harm is likely, not proven.
- **Recommendation:** find the cause of the uneven split and repeat the test.

**Tools:** Python, SciPy, hypothesis testing, Bayesian estimates, power analysis, Streamlit, Plotly. [Read more](project6-ab-test-analyzer/README.md)

## Run any project locally

Python 3.10 or later:

```bash
git clone https://github.com/KeerthiSagi/analytics_projects.git
cd analytics_projects/project4-service-desk-sla
pip install -r requirements.txt
streamlit run app_service_desk.py
```

| Project | Folder | App file |
|---|---|---|
| RESOLVE | `project4-service-desk-sla` | `app_service_desk.py` |
| RETURN | `project5-hospital-readmissions` | `app_readmissions.py` |
| VERDICT | `project6-ab-test-analyzer` | `app_ab_test.py` |

## Data sources

| Project | Source |
|---|---|
| RESOLVE | [UCI incident management event log](https://doi.org/10.24432/C57S4H), CC BY 4.0 |
| RETURN | [CMS Hospital Readmissions Reduction Program](https://data.cms.gov/provider-data/dataset/9n3s-kdb3) and [Hospital General Information](https://data.cms.gov/provider-data/dataset/xubh-q36u) |
| VERDICT | [Cookie Cats A/B test](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing); no license was found with it |

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)
