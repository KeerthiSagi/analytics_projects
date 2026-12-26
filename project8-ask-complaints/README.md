# PROOF: Ask the Complaints Data

[![Open PROOF in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_red.svg)](https://analyticsprojects-ctja25apc55cfduygyhhtt.streamlit.app/)

**Live app:** https://analyticsprojects-ctja25apc55cfduygyhhtt.streamlit.app/

## What this project is about

Ask a question in plain English about 46,230 real bank complaints, such as "Which bank had the most fraud complaints in July?" AI writes the SQL, the app runs it, and you see the answer **with the SQL behind it**. For "why" questions, it finds matching complaints and quotes them.

AI tools like this can give a wrong number that looks right. So I also tested it on 44 questions with known answers, and the app shows how often it was right and what it got wrong.

![Asking a question](docs/ask.png)

## Key findings

- **It got 40 of 44 test questions right**, including 27 of 30 about numbers and 7 of 8 where the right answer is "the data can't say".
- **Wrong answers can look normal.** Asked which bank gives money back most *often*, it named the bank with the highest *count* (Bank of America, 1,337) instead of the highest rate (Atlanticus, 43.9%).
- **Wording matters.** Asked "which banks" instead of "which bank", the same AI worked out the rate correctly.
- **A real quote is not proof.** The app removes quotes that don't match the complaint, but 4 of the 21 it kept did not support the point the AI was making.
- **Simple rules help.** The app now warns when a question asks for a rate and the SQL only counts, or when the dates are outside the data.

![How often is it right?](docs/accuracy.png)

## Built with

Python, SQL, DuckDB, LLM (gpt-oss-20b on Groq), text-to-SQL, RAG, Streamlit, Plotly

## Run it yourself

Python 3.10 or later:

```bash
cd project8-ask-complaints
pip install -r requirements.txt
streamlit run app_ask.py
```

The example questions work right away. To ask your own, create a free key at [console.groq.com](https://console.groq.com/keys), copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, and put the key there. That file is never uploaded to GitHub.

<details>
<summary><b>Technical details: method, safety, tests and limits</b></summary>

### How it works

| Step | What happens |
|---|---|
| 1. Plan | The AI gets the table's columns and allowed values, then picks one: write SQL, search the complaints, or say the data can't answer |
| 2. Check | The app accepts one SELECT only, and compares bank and category names with the data. A problem goes back to the AI once |
| 3. Search | For "why" questions, a BM25 search written in SQL finds the 8 best matching complaints |
| 4. Summarize | The AI answers from those 8 only. A quote is dropped unless its words appear in the complaint it names |
| 5. Caution | Fixed rules, not AI, add notes: counts that favor big banks, a count where a rate was asked for, dates outside the data |

### Keeping it safe in public

- The AI's SQL runs on a copy in memory with file and internet access switched off, one statement at a time, for up to 8 seconds and 200 rows.
- The key is kept in Streamlit's secrets, not in the code.
- Each visitor can ask 8 new questions, and everyone together 45 a day. Repeated questions and examples don't use the AI.
- Groq's free plan stops when its limit is reached, so it can't run up a bill.

### How it was tested

- The 44 questions and their correct SQL were written before the AI saw them, with help from an AI assistant. A separate set of 8 was used to improve the instructions, which were not changed during the test.
- A number passes only if it matches the correct answer. Where a question can fairly be read two ways, both answers were accepted, and that was decided in advance.
- A "why" question passes if the app finds and summarizes matching complaints. This checks the route, not every word of the summary.
- The model ran through Ollama on a computer, not through Groq. It is the same open model, but results on Groq can differ a little.
- In 10 test searches, 49 of the 80 complaints found were in the category the customer had picked, against about 7 by chance.

```bash
pip install -r requirements-dev.txt
pytest                                 # 40 tests, no key needed
python evals/run.py T --pause 25       # ask the 44 questions again, needs a key
```

### Project files

| Path | Purpose |
|---|---|
| `app_ask.py`, `views/` | The app and its three pages |
| `proof/` | Instructions for the AI, SQL checks, search and answers |
| `evals/` | Test questions, correct answers, scoring and results |
| `data/` | The complaints and the saved examples |
| `build_data.py` | Makes the data file from [SIGNAL](../project7-complaint-alerts)'s saved complaints |

### Limits

- Complaints are one person's side and are not checked by the CFPB.
- The data covers 1 May to 31 July 2026, and only about a third of complaints include text. The CFPB stopped publishing text in August 2026.
- The CFPB hides many company names in the text, so searching for a name such as Zelle misses complaints.
- There is no fraud label. The app counts four categories that customers picked.
- 44 questions is a small test. It shows the kinds of mistakes to expect, not an exact success rate.

**Source:** [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/), public data.

</details>

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)

See my [other projects](../README.md).
