"""Checks the search against the category each customer picked when they complained.

For each search, a result counts as a match if the customer chose the expected category. That is a strict test:
a relevant complaint filed under a neighbouring category counts as a miss.
Run from this folder's parent:  python evals/check_search.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from proof.answer import Engine  # noqa: E402
from proof.search import search  # noqa: E402

CASES = [
    ("charged several overdraft fees", ["Problem caused by your funds being low"]),
    ("application denied for a new credit card", ["Getting a credit card"]),
    ("did not receive the promised sign-up bonus", ["Advertising and marketing, including promotional offers",
                                                   "Opening an account"]),
    ("bank closed my account without explanation", ["Closing an account", "Closing your account"]),
    ("card declined at the store", ["Trouble using your card", "Managing an account"]),
    ("merchant refused refund and the dispute was denied", ["Problem with a purchase shown on your statement"]),
    ("late fee and interest charged after paying in full", ["Fees or interest", "Problem when making payments"]),
    ("financial hardship payment plan refused", ["Struggling to pay your bill"]),
    ("charge-off reported wrongly on my credit report", ["Incorrect information on your report",
                                                        "Problem with a company's investigation into an existing problem"]),
    ("money taken by a scammer without my permission", ["Problem with a lender or other company charging your account"]),
]

if __name__ == "__main__":
    engine = Engine()
    with_text = engine.con.execute("SELECT count(*) FROM complaints WHERE complaint_text IS NOT NULL").fetchall()[0][0]
    rows = []
    for text, issues in CASES:
        found = search(engine.con, text)
        by_chance = engine.con.execute("SELECT count(*) FROM complaints WHERE complaint_text IS NOT NULL "
                                       "AND issue IN (SELECT unnest(?))", [issues]).fetchall()[0][0] / with_text
        rows.append({"search": text, "matches": int(found["issue"].isin(issues).sum()), "of": len(found),
                     "by_chance": round(8 * by_chance, 1)})
        print(rows[-1])
    print(sum(r["matches"] for r in rows), "of", sum(r["of"] for r in rows), "| by chance",
          round(sum(r["by_chance"] for r in rows), 1))
    (HERE / "results" / "search.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
