"""Finds the complaints that best match a few search words (BM25, written in SQL).

BM25 ranks a complaint higher when it uses the search words often, when those
words are rare overall, and when the complaint is short.
"""

from __future__ import annotations

import re

import duckdb
import pandas as pd

K1, B = 1.2, 0.75
STOP = set("""a about after again all also am an and any are as at be because been before being but by can could did do
does for from get got had has have he her him his how i if in into is it its just me more my no not now of on one only
or other our out over she so some such than that the their them then there these they this to too up us was we were
what when where which who why will with would you your people customers customer bank banks complaint complaints
say said tell xxxx year angry upset mad unhappy frustrated happen happens happened describe problem problems""".split())
# Both sides, the complaints and the question, are cut down the same way.
SUFFIX = r"(ing|ed|es|s|e)$"


def stem(word: str) -> str:
    return re.sub(SUFFIX, "", word) if len(word) > 4 else word


def terms(text: str) -> list[str]:
    words = re.findall(r"[a-z]{3,}", text.lower())
    return list(dict.fromkeys(stem(w) for w in words if w not in STOP))


def build_index(con: duckdb.DuckDBPyConnection) -> None:
    """One row per complaint and word, with how often the word appears."""
    con.execute("""
        CREATE TABLE words AS
        WITH w AS (
            SELECT complaint_id, unnest(regexp_extract_all(lower(complaint_text), '[a-z]{3,}')) AS word
            FROM complaints WHERE complaint_text IS NOT NULL
        )
        SELECT complaint_id,
               CASE WHEN length(word) > 4 THEN regexp_replace(word, ?, '') ELSE word END AS term,
               count(*)::USMALLINT AS tf
        FROM w GROUP BY ALL ORDER BY term
    """, [SUFFIX])
    con.execute("CREATE TABLE lengths AS SELECT complaint_id, sum(tf)::INTEGER AS n FROM words GROUP BY 1")


def search(con: duckdb.DuckDBPyConnection, text: str, filters: dict | None = None, limit: int = 8) -> pd.DataFrame:
    """The best matches, best first. Filters: bank, product, issue, state, start_date, end_date."""
    query = terms(text)
    where, values = ["complaint_text IS NOT NULL"], []
    for column in ("bank", "product", "issue", "state"):
        if (filters or {}).get(column):
            where.append(f"{column} = ?")
            values.append(filters[column])
    for key, sign in (("start_date", ">="), ("end_date", "<=")):
        if (filters or {}).get(key):
            where.append(f"date_received {sign} CAST(? AS DATE)")
            values.append(filters[key])
    # Copies of one letter sent many times would fill the results, so each text counts once.
    return con.cursor().execute(f"""
        WITH stats AS (SELECT count(*) AS docs, avg(n) AS avg_n FROM lengths),
        hits AS (
            SELECT *, count(*) OVER (PARTITION BY term) AS df
            FROM words WHERE term IN (SELECT unnest(?::VARCHAR[]))
        ),
        scored AS (
            SELECT complaint_id,
                   sum(ln(1 + (docs - df + 0.5) / (df + 0.5))
                       * tf * ({K1} + 1) / (tf + {K1} * (1 - {B} + {B} * n / avg_n))) AS score
            FROM hits JOIN lengths USING (complaint_id), stats
            GROUP BY complaint_id
        )
        SELECT complaint_id, date_received, bank, product, issue, sub_issue, state, complaint_text, score
        FROM scored JOIN complaints USING (complaint_id)
        WHERE {' AND '.join(where)}
        QUALIFY row_number() OVER (PARTITION BY left(complaint_text, 200) ORDER BY score DESC, complaint_id) = 1
        ORDER BY score DESC, complaint_id
        LIMIT {int(limit)}
    """, [query, *values]).df()
