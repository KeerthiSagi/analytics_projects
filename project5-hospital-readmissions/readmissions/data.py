"""Read the marts from PostgreSQL, or from the CSV snapshot exported by pipeline.py."""

import os
from pathlib import Path

import pandas as pd

MARTS_DIR = Path(__file__).resolve().parents[1] / "data" / "marts"
MARTS = ("hospital_condition", "hospital_summary", "condition_summary",
         "group_summary", "state_summary", "condition_correlation")
TEXT_COLUMNS = {"facility_id": str}
FLAGS = ("count_suppressed", "is_comparable", "enough_hospitals")


def source_name() -> str:
    return "PostgreSQL" if os.environ.get("DATABASE_URL") else "CSV snapshot"


def load_mart(name: str) -> pd.DataFrame:
    if name not in MARTS:
        raise ValueError(f"Unknown mart: {name}")
    url = os.environ.get("DATABASE_URL")
    if url:
        import psycopg  # only needed when a database is configured

        with psycopg.connect(url, connect_timeout=10) as conn, conn.cursor() as cur:
            cur.execute(f"SELECT * FROM mart.{name}")
            frame = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
            for column in cur.description:
                if column.type_display in ("numeric", "int2", "int4", "int8"):
                    frame[column.name] = pd.to_numeric(frame[column.name])
        return frame
    # Postgres writes booleans as t and f.
    return pd.read_csv(MARTS_DIR / f"{name}.csv", dtype=TEXT_COLUMNS,
                       true_values=["t"], false_values=["f"])


def priority_list(rows: pd.DataFrame, conditions: list[str], states: list[str],
                  ownership: list[str]) -> pd.DataFrame:
    """Hospital-condition pairs above expected, largest gap first. Empty filter = all."""
    keep = rows["excess_readmissions"] > 0
    for column, chosen in (("condition_name", conditions), ("state_name", states),
                           ("ownership_group", ownership)):
        if chosen:
            keep &= rows[column].isin(chosen)
    return rows[keep].sort_values(["excess_readmissions", "facility_id"], ascending=[False, True])


def ratio_as_percent(ratio: float) -> str:
    """1.0372 -> '3.7% above expected'."""
    change = round((ratio - 1) * 100, 1)
    if change == 0:
        return "in line with expected"
    return f"{abs(change):.1f}% {'above' if change > 0 else 'below'} expected"
