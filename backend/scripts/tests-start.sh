#! /usr/bin/env bash
set -e
set -x

python app/tests_pre_start.py

# Run on the separate test database (MSSQL_TEST_DB), never on the dev database
bash scripts/test-mssql.sh "$@"
