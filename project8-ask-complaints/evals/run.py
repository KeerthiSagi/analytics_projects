"""Asks the app every test question and scores the answers.

Run from this folder's parent, with LLM_API_KEY set:
  python evals/run.py                 the 44 test questions
  python evals/run.py P               the practice questions
  python evals/run.py T --pause 25    wait between questions, to stay inside a free plan
Finished questions are kept in evals/results/, so a stopped run carries on where it was.
"""

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

from proof.answer import Engine  # noqa: E402
from proof.llm import LLM, LLMUnavailable  # noqa: E402
from score import matches  # noqa: E402


def main() -> None:
    options = argparse.ArgumentParser()
    options.add_argument("group", nargs="?", default="T", choices=["P", "T"])
    options.add_argument("--pause", type=float, default=0)
    options = options.parse_args()

    engine, llm = Engine(), LLM()
    folder = HERE / "results"
    folder.mkdir(exist_ok=True)
    path = folder / f"{llm.model.replace('/', '_').replace(':', '_')}_{options.group}.json"
    done = {r["id"]: r for r in json.loads(path.read_text())} if path.exists() else {}
    for item in json.loads((HERE / "questions.json").read_text()):
        if not item["id"].startswith(options.group) or item["id"] in done:
            continue
        calls, start = llm.calls, time.time()
        try:
            a = engine.ask(item["question"], llm)
        except LLMUnavailable as error:
            print(f"Stopped at {item['id']}: {error}")
            break
        wanted = [engine.con.cursor().execute(s).df() for s in item["accept"]]
        # An impossible question also passes if the SQL honestly finds nothing.
        if a.kind == "numbers":
            right = any(matches(a.table, w) for w in wanted)
        else:
            right = a.kind == item["kind"]
        done[item["id"]] = {
            "id": item["id"], "question": item["question"], "expected_kind": item["kind"], "kind": a.kind,
            "right": right, "reading": a.reading, "sql": a.sql, "repaired": a.repaired,
            "answer": json.loads(a.table.head(10).to_json(orient="records", date_format="iso")) if a.table is not None else None,
            "correct": [json.loads(w.head(10).to_json(orient="records", date_format="iso")) for w in wanted],
            "warnings": a.warnings, "summary": a.summary, "points": a.points, "dropped_quotes": a.dropped_quotes,
            "sources": [int(i) for i in a.sources["complaint_id"]] if a.sources is not None else [],
            "calls": llm.calls - calls, "seconds": round(time.time() - start, 1)}
        path.write_text(json.dumps(list(done.values()), indent=1), encoding="utf-8")
        print(item["id"], "ok   " if right else "WRONG", item["question"], flush=True)
        time.sleep(options.pause)
    print(f"{sum(r['right'] for r in done.values())} of {len(done)} right")


if __name__ == "__main__":
    main()
