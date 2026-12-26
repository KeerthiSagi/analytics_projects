"""Turn SIGNAL's saved complaints into the small file this app loads.

Run from this folder:  python build_data.py [path/to/complaints_archive.csv.gz]
"""

import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent / "project7-complaint-alerts" / "data" / "complaints_archive.csv.gz"

# The CFPB uses legal names. People ask about "Chase" or "Capital One", so the
# largest companies get the name customers know. All others keep the legal name.
SHORT_NAMES = {
    "CAPITAL ONE FINANCIAL CORPORATION": "Capital One",
    "CITIBANK, N.A.": "Citibank",
    "JPMORGAN CHASE & CO.": "Chase",
    "BANK OF AMERICA, NATIONAL ASSOCIATION": "Bank of America",
    "WELLS FARGO & COMPANY": "Wells Fargo",
    "Chime Financial Inc": "Chime",
    "SYNCHRONY FINANCIAL": "Synchrony",
    "AMERICAN EXPRESS COMPANY": "American Express",
    "U.S. BANCORP": "U.S. Bank",
    "Block, Inc.": "Block (Cash App)",
    "NAVY FEDERAL CREDIT UNION": "Navy Federal",
    "GOLDMAN SACHS BANK USA": "Goldman Sachs",
    "Bread Financial Holdings, Inc.": "Bread Financial",
    "TD BANK US HOLDING COMPANY": "TD Bank",
    "BARCLAYS BANK DELAWARE": "Barclays",
    "TRUIST FINANCIAL CORPORATION": "Truist",
    "PNC Bank N.A.": "PNC",
    "Paypal Holdings, Inc": "PayPal",
    "SOFI TECHNOLOGIES, INC.": "SoFi",
    "UNITED SERVICES AUTOMOBILE ASSOCIATION": "USAA",
    "HUNTINGTON NATIONAL BANK, THE": "Huntington",
    "TRANSUNION INTERMEDIATE HOLDINGS, INC.": "TransUnion",
    "Experian Information Solutions Inc.": "Experian",
    "CITIZENS FINANCIAL GROUP, INC.": "Citizens",
    "EQUIFAX, INC.": "Equifax",
    "ROBINHOOD MARKETS INC.": "Robinhood",
    "FinCo Services Inc DBA Current": "Current",
    "ALLY FINANCIAL INC.": "Ally",
    "BMO BANK NATIONAL ASSOCIATION": "BMO",
    "FIFTH THIRD FINANCIAL CORPORATION": "Fifth Third",
    "Imprint Payments, Inc.": "Imprint",
    "KEYCORP": "KeyBank",
    "REGIONS FINANCIAL CORPORATION": "Regions",
    "Bilt Technologies, Inc.": "Bilt",
    "MORGAN STANLEY & CO. LLC": "Morgan Stanley",
    "Affirm Holdings, Inc": "Affirm",
    "SANTANDER HOLDINGS USA, INC.": "Santander",
    "M&T BANK CORPORATION": "M&T Bank",
    "Klarna AB": "Klarna",
    "CHARLES SCHWAB CORPORATION, THE": "Charles Schwab",
    "HSBC NORTH AMERICA HOLDINGS INC.": "HSBC",
}


def build(source: Path, target: Path) -> int:
    con = duckdb.connect()
    con.execute("CREATE TABLE names (company VARCHAR, bank VARCHAR)")
    con.executemany("INSERT INTO names VALUES (?, ?)", list(SHORT_NAMES.items()))
    con.execute("CREATE TABLE raw AS SELECT * FROM read_csv(?, all_varchar = true)", [str(source)])
    known = {r[0] for r in con.execute("SELECT DISTINCT company FROM raw").fetchall()}
    missing = set(SHORT_NAMES) - known
    if missing:
        raise SystemExit(f"These companies are not in the data: {sorted(missing)}")
    con.execute("""
        CREATE TABLE complaints AS
        SELECT complaint_id::BIGINT     AS complaint_id,
               date_received::DATE      AS date_received,
               product, sub_product, issue, sub_issue,
               coalesce(bank, company)  AS bank,
               state, company_response,
               timely = 'Yes'           AS timely,
               narrative                AS complaint_text
        FROM raw LEFT JOIN names USING (company)
        ORDER BY complaint_id
    """)
    con.execute(f"COPY complaints TO '{target}' (FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 19)")
    return con.execute("SELECT count(*) FROM complaints").fetchall()[0][0]


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    print(f"{build(src, HERE / 'data' / 'complaints.parquet'):,} complaints written")
