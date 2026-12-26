import pandas as pd
import pytest

from .conftest import FakeLLM, plan
from proof import search
from proof.answer import caveats, quote_is_real
from proof.llm import LLM, LLMUnavailable, read_json
from proof.prompts import PLAN_SCHEMA


def test_number_question(engine):
    a = engine.ask("How many?", FakeLLM(plan(sql="SELECT count(*) AS n FROM complaints")))
    assert (a.kind, a.table.iat[0, 0], a.repaired) == ("numbers", 46230, False)


def test_wrong_name_is_sent_back_once(engine):
    llm = FakeLLM(plan(sql="SELECT count(*) FROM complaints WHERE bank = 'Goldman'"),
                  plan(sql="SELECT count(*) FROM complaints WHERE bank = 'Goldman Sachs'"))
    a = engine.ask("Goldman?", llm)
    assert a.repaired and a.table.iat[0, 0] == 1053
    assert "bank = 'Goldman'" in llm.prompts[1]


def test_wrong_name_twice_shows_a_warning(engine):
    bad = plan(sql="SELECT count(*) FROM complaints WHERE bank = 'Goldman'")
    a = engine.ask("Goldman?", FakeLLM(bad, bad))
    assert any("not in the data" in w for w in a.warnings) and any("zero" in w for w in a.warnings)


def test_sql_that_fails_twice_gives_no_answer(engine):
    bad = plan(sql="DELETE FROM complaints")
    a = engine.ask("Delete everything", FakeLLM(bad, bad))
    assert a.kind == "failed" and a.table is None


def test_quotes_must_match_their_complaint(engine):
    found = search.search(engine.con, "overdraft fee")
    real = " ".join(found.iloc[0]["complaint_text"].split()[:10])
    llm = FakeLLM(plan("stories", search_words="overdraft fee"), {
        "enough": True, "summary": "s", "points": [
            {"point": "a", "source": 1, "quote": real},
            {"point": "b", "source": 1, "quote": "The bank stole one million dollars from my cat"},
            {"point": "c", "source": 99, "quote": real}]})
    a = engine.ask("overdraft fee", llm)
    assert [p["point"] for p in a.points] == ["a"] and a.dropped_quotes == 2


def test_quote_check():
    source = "They closed my account, and never told me why."
    assert quote_is_real("closed my account and never told me", source)
    assert not quote_is_real("closed my account and told me why", source)
    assert not quote_is_real("my account", source)


def test_search_respects_filters_and_drops_copies(engine):
    found = search.search(engine.con, "account closed without notice",
                          {"bank": "Chime", "start_date": "2026-06-01", "end_date": "2026-06-30"}, 20)
    assert set(found["bank"]) == {"Chime"}
    assert found["date_received"].dt.month.eq(6).all()
    assert not found["complaint_text"].str[:200].duplicated().any()
    assert found["score"].is_monotonic_decreasing


def test_search_with_nothing_to_find(engine):
    assert search.search(engine.con, "the and of").empty
    assert search.search(engine.con, "qqqqzzzz").empty


def test_caveats():
    counts = pd.DataFrame({"bank": ["A", "B"], "n": [2, 1]})
    count_sql = "SELECT bank, count(*) FROM c GROUP BY bank"
    assert "big banks" in caveats("Most complaints?", count_sql, counts)[0]
    assert "not a rate" in caveats("Which bank pays most often?", count_sql, counts)[0]
    assert not caveats("How often?", "SELECT bank, 100.0 * avg(x) AS share_pct FROM c GROUP BY bank", counts)
    assert "Nothing matched" in caveats("Which?", "SELECT bank FROM c", pd.DataFrame({"bank": []}))[0]
    early = caveats("March?", "SELECT count(*) FROM c WHERE d >= '2026-03-01'", pd.DataFrame({"n": [0]}))
    assert "outside the data" in early[0] and "zero" in early[1]


def test_no_key_and_bad_replies(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(LLMUnavailable):
        LLM().ask_json("s", "u", "plan", PLAN_SCHEMA)
    assert read_json('Here: {"a": 1}', {"type": "object", "properties": {"a": {"type": "integer"}}}) == {"a": 1}
    for text in ("no json", "{}", '{"a": "x"}'):
        with pytest.raises(ValueError):
            read_json(text, {"type": "object", "properties": {"a": {"type": "integer"}}})
