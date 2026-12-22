#!/usr/bin/env bash
# Run the backend tests against the separate SQL Server test database
# (MSSQL_TEST_DB, default "toeic_test"), never against the dev database.
# Usage (from backend/): bash scripts/test-mssql.sh [pytest args]

set -e

# Same server and credentials as DATABASE_URL, only the database name changes
DATABASE_URL="$(uv run python -c "
import os
from dotenv import dotenv_values
from app.core.config import settings
from sqlalchemy.engine import make_url
name = (
    os.environ.get('MSSQL_TEST_DB')
    or dotenv_values('../.env').get('MSSQL_TEST_DB')
    or 'toeic_test'
)
assert name.endswith('_test'), 'MSSQL_TEST_DB must end with _test'
print(make_url(settings.DATABASE_URL).set(database=name).render_as_string(hide_password=False))
")"
export DATABASE_URL

set -x
uv run python app/backend_pre_start.py
uv run alembic upgrade head
FASTAPI_ENV=development uv run python -m coverage run -m pytest tests/ "$@"
uv run python -m coverage report
