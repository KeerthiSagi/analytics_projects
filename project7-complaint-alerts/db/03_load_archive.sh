#!/bin/sh
# Loads the bundled archive of real complaints. Runs once, after the tables exist.
set -e
gunzip -c /archive/complaints_archive.csv.gz |
  psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
    -c "\copy archive FROM STDIN WITH (FORMAT csv, HEADER true)"
