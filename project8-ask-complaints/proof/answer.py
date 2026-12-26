"""From a question to an answer that can be checked."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

from . import data, search
from .llm import LLM
from .prompts import PLAN_SCHEMA, STORY_PROMPT, STORY_SCHEMA, plan_prompt

MAX_QUESTION = 300
EXCERPT = 900
FIRST_DAY, AFTER_LAST_DAY = "2026-05-01", "2026-08-01"
RATE_WORDS = re.compile(r"\b(often|likely|rate|share|percent|percentage|proportion)\b", re.I)


@dataclass
class Answer:
    question: str
    kind: str                                # numbers, stories, cannot_answer or failed
    reading: str = ""
    sql: str = ""
    table: pd.DataFrame | None = None
    summary: str = ""
    points: list[dict] = field(default_factory=list)
    sources: pd.DataFrame | None = None
    warnings: list[str] = field(default_factory=list)
    repaired: bool = False
    dropped_quotes: int = 0


class Engine:
    """Holds the data, the search index and the instructions. Shared by all visitors."""

    def __init__(self):
        self.con = data.connect()
        self.known = data.known_values(self.con)
        search.build_index(self.con)
        self.plan_prompt = plan_prompt(self.con)

    def ask(self, question: str, llm: LLM) -> Answer:
        question = " ".join(question.split())[:MAX_QUESTION]
        plan = llm.ask_json(self.plan_prompt, f"Question: {question}", "plan", PLAN_SCHEMA)
        if plan["kind"] == "numbers":
            return self._numbers(question, plan, llm)
        if plan["kind"] == "stories":
            return self._stories(question, plan, llm)
        return Answer(question, "cannot_answer", plan["reading"])

    # --- Questions that SQL answers ---------------------------------------------------

    def _try(self, sql: str) -> tuple[pd.DataFrame | None, str]:
        try:
            table = data.run_sql(self.con, sql)
        except (data.UnsafeSQL, data.SQLFailed) as error:
            return None, str(error)
        unknown = data.unknown_values(sql, self.known)
        if unknown:
            return table, f"These values are not in the data: {', '.join(unknown)}."
        return table, "The query returned no rows." if table.empty else ""

    def _numbers(self, question: str, plan: dict, llm: LLM) -> Answer:
        table, problem = self._try(plan["sql"])
        repaired = False
        if problem:     # One chance to fix it, with the exact problem.
            plan = llm.ask_json(
                self.plan_prompt,
                f"Question: {question}\n\nYour earlier SQL:\n{plan['sql']}\n\nProblem: {problem}\nFix it.",
                "plan", PLAN_SCHEMA)
            repaired = True
            if plan["kind"] == "cannot_answer":
                return Answer(question, "cannot_answer", plan["reading"], repaired=True)
            table, problem = self._try(plan["sql"])
        if table is None:
            return Answer(question, "failed", plan["reading"], plan["sql"], warnings=[problem], repaired=repaired)
        answer = Answer(question, "numbers", plan["reading"], plan["sql"], table, repaired=repaired)
        answer.warnings = ([problem] if problem and not table.empty else []) + caveats(question, plan["sql"], table)
        return answer

    # --- Questions that the complaints themselves answer ------------------------------

    def _stories(self, question: str, plan: dict, llm: LLM) -> Answer:
        filters = {k: plan[k] for k in ("bank", "product", "start_date", "end_date") if plan[k]}
        warnings = []
        for key in ("bank", "product"):
            if key in filters and filters[key] not in self.known[key]:
                warnings.append(f"“{filters.pop(key)}” is not a name in the data, so the search covered every {key}.")
        for key in ("start_date", "end_date"):
            if key in filters and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", filters[key]):
                filters.pop(key)
        sources = search.search(self.con, f"{plan['search_words']} {question}", filters)
        answer = Answer(question, "stories", plan["reading"], sources=sources, warnings=warnings)
        if sources.empty:
            answer.kind, answer.reading = "cannot_answer", "No complaint with text matches this question."
            return answer
        numbered = "\n\n".join(f"[{i}] {r.bank}, {r.date_received:%d %B %Y}: {r.complaint_text[:EXCERPT]}"
                               for i, r in enumerate(sources.itertuples(), 1))
        reply = llm.ask_json(STORY_PROMPT, f"Question: {question}\n\nComplaints:\n\n{numbered}", "summary", STORY_SCHEMA)
        if not reply["enough"]:
            answer.kind, answer.reading = "cannot_answer", "The complaints that were found don't answer this question."
            return answer
        answer.summary = reply["summary"]
        for point in reply["points"]:
            if 1 <= point["source"] <= len(sources) and quote_is_real(
                    point["quote"], sources.iloc[point["source"] - 1]["complaint_text"]):
                answer.points.append(point)
            else:
                answer.dropped_quotes += 1
        return answer


def _plain(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def quote_is_real(quote: str, source: str) -> bool:
    """True if the quote's words appear in the complaint, in the same order and with none missing."""
    words = _plain(quote)
    return len(words.split()) >= 4 and f" {words} " in f" {_plain(source)} "


def caveats(question: str, sql: str, table: pd.DataFrame) -> list[str]:
    """Things a careful analyst would say about this result. Plain rules, no AI."""
    notes = []
    low = sql.lower()
    columns = [c.lower() for c in table.columns]
    dates = [d for d in re.findall(r"'(\d{4}-\d{2}-\d{2})'", sql) if not FIRST_DAY <= d <= AFTER_LAST_DAY]
    if dates:
        notes.append("This looks at dates outside the data, which runs from 1 May to 31 July 2026.")
    if table.empty or table.isna().all(axis=None):
        notes.append("Nothing matched. Check the names and dates in the SQL before trusting this.")
    elif table.shape == (1, 1) and table.iat[0, 0] == 0:
        notes.append("The result is zero. Check the names and dates in the SQL before trusting this.")
    is_share = any(w in low for w in ("pct", "avg(", "100.0", "100 *", "* 100"))
    if RATE_WORDS.search(question) and not is_share:
        notes.append("The question asks how often or how likely, but this is a count, not a rate. It may not be the "
                     "right answer.")
    elif "group by" in low and not is_share:
        if "bank" in columns:
            notes.append("These are counts, so big banks rank high partly because they have more customers.")
        elif "state" in columns:
            notes.append("These are counts, so states with more people rank high.")
    if "complaint_text" in low:
        notes.append("Only about a third of complaints include text, and fewer in July.")
    if re.search(r"date_trunc\(\s*'week'|\bweek\(", low) and len(table) > 1:
        notes.append("The first and last weeks are incomplete: the data starts on a Friday and ends on a Friday.")
    if len(table) == data.MAX_ROWS:
        notes.append(f"Only the first {data.MAX_ROWS} rows are shown.")
    return notes
