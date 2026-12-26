"""Turns the test results into evals/report.json, which the "How often is it right?" page shows.

The notes on each mistake were written after reading the AI's SQL.
Run from this folder's parent:  python evals/make_report.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results" / "gpt-oss_20b_T.json"

# Found by reading all the quotes: two about Zelle scams, one about frozen accounts, one about refused applications.
WEAK_QUOTES = 4

NOTES = {
    "T16": ("It answered **Bank of America, 1,337**, the bank with the most payouts by count. The question asks how "
            "often, so the right answer is a rate: **Atlanticus Services Corporation, 43.9%** of its complaints.",
            "A big bank wins almost any count. After the test I added a warning for this: if a question asks how often "
            "and the SQL only counts, the app says so."),
    "T21": ("It answered **California, 15.7%**, which is California's part of all credit card complaints. The question "
            "asks which state's complaints are most about credit cards: **New Hampshire, 64.9%**.",
            "A percentage needs the right total underneath. The app has no automatic check for this one. The line “How the AI read "
            "this” is what gives it away."),
    "T30": ("It said the data has nothing about Zelle. The word is in some of the complaint texts, and the AI had counted "
            "them correctly one question earlier. The right answer is **Early Warning Services**, which runs Zelle, with 5.",
            "“I can't answer” can be wrong too. Asking in a different way is worth a try."),
    "T32": ("It answered **0**. The data only starts in May 2026, so the honest answer is that it can't say.",
            "Zero and “no data” look the same in SQL. The app already warned that the result was zero, and it now also "
            "says when the dates are outside the data."),
}


def main() -> None:
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    wrong = {r["id"]: r for r in results if not r["right"]}
    if set(wrong) != set(NOTES):
        raise SystemExit(f"Write notes for exactly these mistakes: {sorted(wrong)}")
    stories = [r for r in results if r["expected_kind"] == "stories"]
    kept = sum(len(r["points"]) for r in stories)
    dropped = sum(r["dropped_quotes"] for r in stories)
    report = {
        "questions": [{k: r[k] for k in ("id", "question", "expected_kind", "kind", "right")} for r in results],
        "mistakes": [{"question": wrong[i]["question"], "what_happened": a, "lesson": b} for i, (a, b) in NOTES.items()],
        "stories": (f"For the {len(stories)} “why” questions, the AI gave {kept + dropped} quotes. The app compares each one with "
                    f"the complaint it names, and it removed {dropped} that did not match. A read-through of the other "
                    f"{kept} found **{WEAK_QUOTES} that were real words but did not back up the AI's point**. One example: the AI "
                    "called a Chime payment “a form of Zelle transfer”, which the customer never said. Checking that a "
                    "quote is real does not prove the point, so the app shows both, and the full complaints are one "
                    "click away."),
        "note": ("Tested in December 2026 with the open model gpt-oss-20b. The questions and correct answers were written "
                 "with help from an AI assistant before the test. “Why” questions count as right if the app found and "
                 "summarized complaints. After the test, the "
                 "app got new warnings and the search began to ignore words such as “angry”. The scores are from before "
                 "that. 44 questions is a small test, so read this as a guide, not an exact rate."),
    }
    (HERE / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(results) - len(wrong)} of {len(results)} right; quotes kept {kept}, dropped {dropped}")


if __name__ == "__main__":
    main()
