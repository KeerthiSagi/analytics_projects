"""Saves the AI's answers to the example questions, so they work without a key.

Run from this folder's parent, with LLM_API_KEY set:  python evals/make_examples.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from proof.answer import Engine  # noqa: E402
from proof.llm import LLM  # noqa: E402

QUESTIONS = [
    "Which 10 banks had the most fraud complaints?",
    "How many complaints came in each week?",
    "Which banks give customers money back most often?",
    "Why are people upset with Chime closing their accounts?",
    "What do people say happened when their card was declined?",
    "How many customers does Chase have?",
]

if __name__ == "__main__":
    engine, llm, saved = Engine(), LLM(), []
    for question in QUESTIONS:
        a = engine.ask(question, llm)
        print(a.kind, question, a.sql, a.summary, a.points, a.reading, sep="\n  ", flush=True)
        saved.append({"question": question, "kind": a.kind, "reading": a.reading, "sql": a.sql, "summary": a.summary,
                      "points": a.points, "dropped_quotes": a.dropped_quotes,
                      "sources": [int(i) for i in a.sources["complaint_id"]] if a.sources is not None else []})
    (ROOT / "data" / "examples.json").write_text(json.dumps(saved, indent=1, ensure_ascii=False), encoding="utf-8")
