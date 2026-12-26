"""Build the RETURN database and export the views the dashboard reads.

    python pipeline.py download   # optional: fetch the current files from CMS
    python pipeline.py build      # load, transform, check, export

`build` needs DATABASE_URL, for example postgresql://localhost/readmissions.
It drops and recreates the staging, core and mart schemas in that database.
"""

import csv
import json
import os
import sys
import urllib.request
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parent
RAW, MARTS, SQL = ROOT / "data" / "raw", ROOT / "data" / "marts", ROOT / "sql"
CATALOG = "https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/"

# file name, CMS dataset id, staging table, source column -> staging column
SOURCES = [
    ("hrrp_fy2026.csv", "9n3s-kdb3", "hrrp", {
        "Facility Name": "facility_name", "Facility ID": "facility_id", "State": "state",
        "Measure Name": "measure_name", "Number of Discharges": "number_of_discharges",
        "Footnote": "footnote", "Excess Readmission Ratio": "excess_readmission_ratio",
        "Predicted Readmission Rate": "predicted_readmission_rate",
        "Expected Readmission Rate": "expected_readmission_rate",
        "Number of Readmissions": "number_of_readmissions",
        "Start Date": "start_date", "End Date": "end_date"}),
    ("hospital_general_information.csv", "xubh-q36u", "hospital_info", {
        "Facility ID": "facility_id", "Facility Name": "facility_name", "City/Town": "city",
        "State": "state", "Hospital Type": "hospital_type",
        "Hospital Ownership": "hospital_ownership", "Emergency Services": "emergency_services",
        "Hospital overall rating": "overall_rating"}),
]
MART_ORDER = {
    "hospital_condition": "facility_id, condition_id",
    "hospital_summary": "facility_id",
    "condition_summary": "condition_id",
    "group_summary": "grouping, group_name",
    "state_summary": "state_code",
    "condition_correlation": "id_a, id_b",
}


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for file_name, dataset_id, _, _ in SOURCES:
        with urllib.request.urlopen(CATALOG + dataset_id, timeout=60) as response:
            url = json.load(response)["distribution"][0]["downloadURL"]
        print(f"{file_name} <- {url}")
        with urllib.request.urlopen(url, timeout=120) as response:
            (RAW / file_name).write_bytes(response.read())


def load_staging(cur: psycopg.Cursor) -> None:
    for file_name, _, table, columns in SOURCES:
        with open(RAW / file_name, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            missing = set(columns) - set(reader.fieldnames or [])
            if missing:
                raise SystemExit(f"{file_name} is missing columns: {sorted(missing)}")
            statement = sql.SQL("COPY {} ({}) FROM STDIN").format(
                sql.Identifier("staging", table),
                sql.SQL(", ").join(map(sql.Identifier, columns.values())))
            rows = 0
            with cur.copy(statement) as copy:
                for row in reader:
                    copy.write_row([row[name].strip() for name in columns])
                    rows += 1
        print(f"loaded {rows:,} rows into staging.{table}")


def run_checks(cur: psycopg.Cursor) -> None:
    cur.execute((SQL / "05_quality_checks.sql").read_text())
    results = cur.fetchall()
    for name, failures in results:
        print(f"{'ok  ' if failures == 0 else 'FAIL'} {name}" + (f" ({failures})" if failures else ""))
    if any(failures for _, failures in results):
        raise SystemExit("Data quality checks failed; nothing was saved.")


def export_marts(cur: psycopg.Cursor) -> None:
    MARTS.mkdir(parents=True, exist_ok=True)
    for view, order in MART_ORDER.items():
        query = f"COPY (SELECT * FROM mart.{view} ORDER BY {order}) TO STDOUT WITH (FORMAT csv, HEADER)"
        with open(MARTS / f"{view}.csv", "wb") as handle, cur.copy(query) as copy:
            for block in copy:
                handle.write(block)
        print(f"exported data/marts/{view}.csv")


def build() -> None:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit("Set DATABASE_URL first, for example postgresql://localhost/readmissions")
    # One transaction: a failed check leaves the previous build in place.
    with psycopg.connect(url) as conn, conn.cursor() as cur:
        cur.execute((SQL / "01_schema.sql").read_text())
        cur.execute((SQL / "02_reference_data.sql").read_text())
        load_staging(cur)
        cur.execute((SQL / "03_transform.sql").read_text())
        cur.execute((SQL / "04_marts.sql").read_text())
        run_checks(cur)
        export_marts(cur)


if __name__ == "__main__":
    commands = {"download": download, "build": build}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(__doc__)
    commands[sys.argv[1]]()
