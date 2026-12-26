#!/bin/sh
# Run after setup.sh: sh tests/run.sh
set -e
cd "$(dirname "$0")/.."
docker compose exec -T postgres psql -q -U complaints -d complaints < tests/test_spikes.sql

# The shared workflow files must not hold any passwords or keys.
if grep -niE '"(password|apiKey|accessToken|secret)"' workflows/*.json; then
  echo "A workflow file contains a secret." && exit 1
fi
echo "No secrets in the workflow files."
