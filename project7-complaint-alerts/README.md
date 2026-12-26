# SIGNAL: Bank Complaint Alerts

## What this project is about

Thousands of people complain to the US government about their bank every week. If one bank suddenly gets twice as many complaints about the same problem, someone should know quickly. SIGNAL is an n8n workflow that watches for this and sends an email when it happens.

Each morning it collects new checking account and credit card complaints from the Consumer Financial Protection Bureau (CFPB), saves them in a database, and uses SQL to compare every bank with its own recent past. When it finds a spike, a free AI model reads the complaints behind it and sorts them by problem and urgency. The email says what changed and why.

![The workflow in n8n](docs/workflow.png)

## What the email looks like

This one is from a replay of July 2026, using real complaints.

![Alert email](docs/alert-email.png)

## Key points

- **It works on live data.** Test runs on 25 December 2026 downloaded about 49,000 real complaints and found two spikes: Synchrony (trouble using a card, 32 in a week) and Barclays (getting a credit card, 21 in a week).
- **It waits for complete data.** The CFPB publishes a complaint once the bank replies, or after 15 days. The newest two weeks always look quiet, so the workflow checks the latest week that is complete.
- **It alerts rarely.** Tested on run dates from 17 July to 31 August 2026, the rule raised 5 alerts across hundreds of companies.
- **AI is used only where it helps.** SQL finds the spikes. The AI reads only the complaints behind them.

## Built with

n8n, PostgreSQL, SQL, REST API, Ollama (local AI), JavaScript, Docker

## Run it yourself

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) and [Ollama](https://ollama.com/download). Both are free for personal use, and no AI key or n8n account is needed.

```bash
cd project7-complaint-alerts
ollama pull qwen3.5:4b     # the AI model, about 3.3 GB
sh setup.sh
```

1. Open http://localhost:5678 and create a login. It stays on your computer.
2. Open **Bank complaint alerts**, choose **Run a replay** next to the Execute button, and run it. It took about 5 minutes on a test machine with no graphics card.
3. Open http://localhost:8025 to read the email. This is a test inbox, so nothing is really sent.

To run it every morning, press **Publish**. Docker and Ollama must be running at 7 AM. To send real email, add your mail account in n8n under Credentials, choose it in both email steps, and change `email_to` in the two settings steps.

To stop: `docker compose down`. To delete the saved data too: `docker compose down -v`.

<details>
<summary><b>Technical details: method, AI accuracy, tests and limits</b></summary>

### How it works

| Step | What happens |
|---|---|
| 1. Choose the data | **Live** runs on a schedule. **Replay** is started by hand and uses saved complaints |
| 2. Collect | Downloads a CSV from the CFPB API, stops if the columns have changed, and saves in groups of 2,000 rows |
| 3. Find spikes | `find_spikes()` in SQL compares one week with the 8 weeks before it |
| 4. Read | The AI labels up to 12 complaints per spike; answers outside the allowed labels are dropped |
| 5. Send | One email for all new spikes, marked as sent only after it goes out |

A second small workflow sends an email if any step fails.

### When is it a spike?

All three must be true for a bank and issue:

- at least 15 complaints in the week
- at least twice the usual week
- a score of 4 or more, where score = (this week − usual) ÷ √usual

Counts like these naturally move by about their square root, so the score separates a real jump from normal noise. The same bank and issue won't alert again for 28 days.

### Why there is a replay mode

The CFPB [stopped publishing the text of complaints](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/) in August 2026. New complaints still have the bank, issue, state and response, but not the person's own words. So:

- **Live** alerts list the most common details and skip the AI step, because there is nothing to read.
- **Replay** uses 46,230 real complaints from May to July 2026, of which 16,036 include text. This shows the AI step on real writing.

If the text were published again, or you connected your own company's complaints, the AI step would run on them with no change to the workflow after the data is saved.

### How good is the AI?

I compared three free models on 35 complaints picked at random. The expected labels were drafted by an AI assistant that read each complaint before the models ran, and some complaints had more than one acceptable answer.

| Model | Right theme | Right urgency |
|---|---|---|
| **qwen3.5:4b** (used here) | 28 of 35 | 29 of 35 |
| qwen3:4b-instruct | 28 of 35 | 24 of 35 |
| llama3.2:3b | 26 of 35 | 18 of 35 |

The sample is small, so close scores don't prove one model is better. The model gets about four in five right. Its most common urgency mistake was marking fraud as high when it was already over. Use the urgency label to decide what to read first, not to make decisions.

### Files

| Path | Purpose |
|---|---|
| `workflows/` | The two n8n workflows, with no passwords inside |
| `db/` | Tables, the spike function and the archive loader |
| `data/` | The saved complaints, compressed |
| `setup.sh` | Makes random passwords, starts everything and loads the workflows |
| `tests/` | Checks for the spike rule |

### Tests

```bash
sh tests/run.sh
```

This checks the spike rule on made-up numbers with known answers, inside a transaction that is undone afterwards. It also checks that no secrets are in the workflow files.

### Limits

- Alerts arrive about two weeks after the complaints, because of how the CFPB publishes.
- A complaint is what a customer reported, not a proven fact, and big banks get more of them. Each bank is compared only with itself.
- The CFPB doesn't publish some complaints, such as those about smaller banks that it passes to other regulators.
- Credit bureaus and payment apps also appear, because people file card and account complaints about them.
- The spike limits were chosen by looking at the same months used to test them, so expect a different number of alerts in other periods.

### Data

[CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/), public domain (CC0). The archive comes from the CFPB's own export files. Text is cut at 2,500 characters. The CFPB removed personal details before publishing, which is why the text contains XXXX.

</details>

## Author

**Keerthi Varma Sagi**, Data Analyst: [LinkedIn](https://www.linkedin.com/in/keerthisagi) | [GitHub](https://github.com/KeerthiSagi)

See my [other projects](../README.md).
