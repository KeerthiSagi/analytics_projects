"""Builds the DuckDB database from the event log and runs the files in sql/."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"
DATA_FILE = ROOT / "data" / "incident_event_log.csv.gz"
BUILD_STEPS = ["00_macros", "01_events", "02_incidents", "03_state_time", "04_scope"]


@dataclass(frozen=True)
class Scope:
    """Dashboard filters. An empty tuple means no filter."""

    priorities: tuple[str, ...] = ()
    months: tuple[str, ...] = ()
    groups: tuple[str, ...] = ()

    def params(self) -> dict[str, list[str]]:
        return {
            "priorities": list(self.priorities),
            "months": list(self.months),
            "groups": list(self.groups),
        }


def read_sql(name: str) -> str:
    return (SQL_DIR / f"{name}.sql").read_text(encoding="utf-8")


def build(source: Path | str = DATA_FILE) -> duckdb.DuckDBPyConnection:
    """Load the event log into an in-memory database."""
    if not Path(source).exists():
        raise FileNotFoundError(f"Event log not found: {source}")
    con = duckdb.connect()
    for step in BUILD_STEPS:
        params = {"source": str(source)} if step == "01_events" else None
        con.execute(read_sql(step), params)
    return con


def run(con: duckdb.DuckDBPyConnection, name: str, scope: Scope | None = None, **params) -> pd.DataFrame:
    """Run sql/<name>.sql. A cursor per call keeps concurrent sessions apart."""
    values = {**(scope.params() if scope is not None else {}), **params}
    return con.cursor().execute(read_sql(name), values or None).df()
