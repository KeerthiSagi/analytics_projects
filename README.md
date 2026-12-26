# Analytics Projects

Five data projects, each using real public data to solve a practical problem. Four have a live app you can open in your browser. SIGNAL is an automated workflow that runs on your own computer.

| Project | In one line | Live app |
|---|---|---|
| [**RESOLVE**](project4-service-desk-sla) | Why an IT help desk misses its deadlines | [Open](https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/) |
| [**RETURN**](project5-hospital-readmissions) | Where US hospital patients return more often than expected | [Open](https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/) |
| [**VERDICT**](project6-ab-test-analyzer) | Whether a mobile game should ship a change it tested | [Open](https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/) |
| [**SIGNAL**](project7-complaint-alerts) | Emails an alert when complaints about a bank suddenly jump | [Screenshots](project7-complaint-alerts/README.md) |
| [**PROOF**](project8-ask-complaints) | Answers plain-English questions about bank complaints with AI, and shows how often it is right | [Open](https://analyticsprojects-ctja25apc55cfduygyhhtt.streamlit.app/) |

## RESOLVE: IT Service Desk SLA Analysis

[![Open RESOLVE in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/)

**Live app:** https://analyticsprojects-nlwptkoeynwqdpyh2yxmid.streamlit.app/

IT support teams promise to deal with each ticket within a set time, called an SLA. In this company's data, more than a third of tickets missed that promise. RESOLVE looks at 24,644 real support tickets to find out why.

The main reason appears to be how time is counted, not only slow support. The clock seems to keep running until a ticket is closed, and most tickets sit for five days after the problem is fixed. About half of the missed Moderate and Low priority tickets were actually fixed in time, using time limits I estimated from the data.

![RESOLVE dashboard](project4-service-desk-sla/docs/overview.png)

**Built with:** SQL, DuckDB, Python, Streamlit, Plotly. [More about RESOLVE](project4-service-desk-sla/README.md)

## RETURN: Hospital Readmissions Analysis

[![Open RETURN in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/)

**Live app:** https://analyticsprojects-mxuaohnpmjfs5cc7wkdm9t.streamlit.app/

When patients go back to hospital within 30 days of leaving, it is hard on them and can cost the hospital Medicare payments. RETURN uses public Medicare data on 3,055 US hospitals to show where this happens more often than expected, and for which conditions.

Two conditions, heart failure and pneumonia, make up 77% of the readmissions above what Medicare expects. The dashboard compares states and hospital types, looks up any single hospital, and lists where the gaps are largest.

![RETURN dashboard](project5-hospital-readmissions/docs/overview.png)

**Built with:** PostgreSQL, SQL, Python, Streamlit, Plotly. [More about RETURN](project5-hospital-readmissions/README.md)

## VERDICT: Game A/B Test Analyzer

[![Open VERDICT in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/)

**Live app:** https://analyticsprojects-kcnwhxdmhqor3gyxtjdtmm.streamlit.app/

Cookie Cats is a mobile puzzle game that stops players at a "gate", where they wait or pay to go on. The makers tested moving the first gate from level 30 to level 40 to see if more players would keep playing. VERDICT takes the results for 90,189 real players and turns them into a clear decision.

The answer is **don't ship the change**. Fewer players came back after 7 days with the later gate (18.2%, against 19.0%). The two test groups were not split evenly, so the harm is likely but not proven, and the app recommends finding the cause and testing again.

![VERDICT dashboard](project6-ab-test-analyzer/docs/decision.png)

**Built with:** Python, SciPy, A/B testing, Bayesian statistics, Streamlit, Plotly. [More about VERDICT](project6-ab-test-analyzer/README.md)

## SIGNAL: Bank Complaint Alerts

Thousands of people complain to the US government about their bank every week. If one bank suddenly gets twice as many complaints about the same problem, someone should know quickly. SIGNAL is an n8n workflow that collects new complaints each morning, compares every bank with its own recent past, and sends an email when complaints jump.

A test on live data in December 2026 found two real spikes, at Synchrony and Barclays. When the text of the complaints is available, a free AI model also reads them and sorts them by problem and urgency. The government stopped publishing that text in August 2026, so the example below replays real complaints from July 2026.

![Alert email from SIGNAL](project7-complaint-alerts/docs/alert-email.png)

**Built with:** n8n, PostgreSQL, SQL, REST API, Ollama (local AI), Docker. [More about SIGNAL](project7-complaint-alerts/README.md)

## PROOF: Ask the Complaints Data

[![Open PROOF in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-ctja25apc55cfduygyhhtt.streamlit.app/)

**Live app:** https://analyticsprojects-ctja25apc55cfduygyhhtt.streamlit.app/

Type a question such as "Which bank had the most fraud complaints in July?" and AI writes the SQL to answer it from 46,230 real bank complaints. The app always shows the SQL, so anyone can check the answer. For "why" questions, it finds matching complaints and quotes them.

AI can give a wrong number that looks right, so I tested the app on 44 questions with known answers. It got 40 right, and the app shows every mistake it made. In one, it named the bank with the most refunds by count when the question asked for the highest rate.

![Asking PROOF a question](project8-ask-complaints/docs/ask.png)

**Built with:** Python, SQL, DuckDB, LLM (gpt-oss-20b), text-to-SQL, RAG, Streamlit. [More about PROOF](project8-ask-complaints/README.md)

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)
