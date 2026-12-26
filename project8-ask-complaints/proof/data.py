"""Loads the complaints into DuckDB and runs SQL that the AI wrote, safely."""

from __future__ import annotations

import re
import threading
from pathlib import Path

import duckdb
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "complaints.parquet"
MAX_ROWS = 200
MAX_SECONDS = 8
CHECKED_COLUMNS = ("bank", "issue", "sub_issue", "product", "sub_product", "state", "company_response")


class UnsafeSQL(ValueError):
    """The statement is not a single plain SELECT."""


class SQLFailed(ValueError):
    """DuckDB could not run the statement."""


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(":memory:", config={"memory_limit": "600MB", "threads": 2})
    con.execute(f"CREATE TABLE complaints AS SELECT * FROM read_parquet('{DATA}')")
    # From here on SQL cannot reach files or the internet, and cannot turn that back on.
    con.execute("SET enable_external_access = false")
    con.execute("SET lock_configuration = true")
    return con


def known_values(con: duckdb.DuckDBPyConnection) -> dict[str, set[str]]:
    return {c: {r[0] for r in con.execute(f"SELECT DISTINCT {c} FROM complaints WHERE {c} IS NOT NULL").fetchall()}
            for c in CHECKED_COLUMNS}


def check_sql(con: duckdb.DuckDBPyConnection, sql: str) -> str:
    """Return the statement without a trailing semicolon, or raise UnsafeSQL."""
    try:
        statements = con.extract_statements(sql)
    except duckdb.Error as error:
        raise SQLFailed(str(error).splitlines()[0]) from error
    if len(statements) != 1:
        raise UnsafeSQL("Only one statement is allowed.")
    if statements[0].type != duckdb.StatementType.SELECT:
        raise UnsafeSQL("Only SELECT is allowed, so the data can't be changed.")
    return sql.strip().rstrip(";").strip()


def run_sql(con: duckdb.DuckDBPyConnection, sql: str) -> pd.DataFrame:
    """Run one SELECT with a row limit and a time limit."""
    clean = check_sql(con, sql)
    cursor = con.cursor()
    timer = threading.Timer(MAX_SECONDS, cursor.interrupt)
    timer.start()
    try:
        # The line breaks keep a trailing "-- comment" from swallowing the bracket.
        return cursor.execute(f"SELECT * FROM (\n{clean}\n) LIMIT {MAX_ROWS}").df()
    except duckdb.InterruptException as error:
        raise SQLFailed(f"The query took longer than {MAX_SECONDS} seconds.") from error
    except duckdb.Error as error:
        raise SQLFailed(str(error).splitlines()[0]) from error
    finally:
        timer.cancel()
        cursor.close()


def unknown_values(sql: str, known: dict[str, set[str]]) -> list[str]:
    """Names the SQL compares with that are not in the data, such as bank = 'Goldman'.

    A wrong name gives an empty or zero result, which looks like a real answer.
    """
    text = r"'((?:[^']|'')*)'"
    found = []
    for column in CHECKED_COLUMNS:
        values = re.findall(rf"\b{column}\s*(?:=|<>|!=)\s*{text}", sql, flags=re.I)
        for group in re.findall(rf"\b{column}\s+(?:NOT\s+)?IN\s*\(((?:\s*{text}\s*,?)+)\)", sql, flags=re.I):
            values += re.findall(text, group[0])
        for value in values:
            value = value.replace("''", "'")
            if value not in known[column]:
                found.append(f"{column} = '{value}'")
    return found
