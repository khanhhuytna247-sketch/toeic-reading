@echo off
rem Submit every attempt whose time is over (see app/toeic/finalize_expired.py).
rem Meant for Windows Task Scheduler, every minute (docs/DEMO.md, section 8).
rem Uses the database of ..\.env (DATABASE_URL); output goes to finalize-expired.log.
cd /d "%~dp0.."
set PYTHONUTF8=1
uv run python -m app.toeic.finalize_expired >> finalize-expired.log 2>&1
