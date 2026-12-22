# ruff: noqa: T201 - a report script prints its results
"""CP4: check `python -m app.toeic.finalize_expired` against a real database.

Run it ONLY against a backend on an isolated TEST database (default
toeic_it_test, backend on port 8001). It creates "[DEMO] ..." exams and one
throw-away student; it never changes the deadline of an existing attempt.

    cd backend
    FIN_API=http://127.0.0.1:8001 FIN_DB=toeic_it_test \
    uv run python ../docs/testing/finalize_expired_check.py

A throw-away teacher account is created in FIN_DB (random password, never
printed); logging in with it through FIN_API proves the API uses FIN_DB. The finalize script is started as a subprocess with
DATABASE_URL pointing at FIN_DB, exactly like Task Scheduler would run it.
"""

from __future__ import annotations

import os
import secrets
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy import create_engine, make_url, text

from app.core.config import settings

API = os.environ.get("FIN_API", "http://127.0.0.1:8001").rstrip("/") + "/api/v1"
DB = os.environ.get("FIN_DB", "toeic_it_test")
assert DB != make_url(settings.DATABASE_URL).database, "refusing to run on the dev DB"
DB_URL = make_url(settings.DATABASE_URL).set(database=DB)
SAMPLE = (
    Path(__file__).resolve().parents[1] / "samples" / "TOEIC_Reading_DEMO_Practice_3.docx"
)
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
client = httpx.Client(timeout=120)
engine = create_engine(DB_URL)
results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, evidence: str) -> None:
    results.append((name, ok, evidence))
    print(("PASS " if ok else "FAIL ") + name + " | " + evidence, flush=True)


def login(email: str, password: str) -> dict[str, str]:
    r = client.post(
        f"{API}/login/access-token", data={"username": email, "password": password}
    )
    r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def now() -> datetime:
    return datetime.now(UTC)


# throw-away teacher (superuser) created straight in the TEST database
from sqlmodel import Session  # noqa: E402

from app import crud  # noqa: E402
from app.models import UserCreate  # noqa: E402

teacher_email = f"fin.teacher.{secrets.token_hex(4)}@example.com"
teacher_password = secrets.token_urlsafe(16)
with Session(engine) as _s:
    crud.create_user(
        session=_s,
        user_create=UserCreate(
            email=teacher_email, password=teacher_password, is_superuser=True,
            full_name="CP4 test teacher",
        ),
    )
T = login(teacher_email, teacher_password)  # proves the API uses FIN_DB
student_email = f"fin.student.{secrets.token_hex(4)}@example.com"
student_password = secrets.token_urlsafe(16)
r = client.post(
    f"{API}/users/signup",
    json={"email": student_email, "password": student_password, "full_name": "CP4 test"},
)
assert r.status_code == 200, r.text
S = login(student_email, student_password)


def new_exam(label: str, duration: int, close_at: datetime | None = None) -> str:
    with SAMPLE.open("rb") as f:
        r = client.post(
            f"{API}/exams/import/preview", headers=T, files={"file": (SAMPLE.name, f, DOCX)}
        )
    assert r.status_code == 200, r.text
    p = r.json()
    r = client.post(
        f"{API}/exams/import/confirm",
        headers=T,
        json={"preview_id": p["preview_id"], "checksum": p["checksum"]},
    )
    assert r.status_code in (200, 201), r.text
    eid: str = r.json()["exam_id"]
    r = client.patch(
        f"{API}/exams/{eid}",
        headers=T,
        json={"title": f"[DEMO] CP4 finalize – {label}", "duration_minutes": duration},
    )
    assert r.status_code == 200, r.text
    body = {
        "open_at": (now() - timedelta(minutes=1)).isoformat(),
        "close_at": close_at.isoformat() if close_at else None,
    }
    r = client.post(f"{API}/exams/{eid}/publish", headers=T, json=body)
    assert r.status_code == 200, r.text
    return eid


def start_and_answer(eid: str) -> str:
    r = client.post(f"{API}/student/exams/{eid}/attempts", headers=S)
    assert r.status_code == 201, r.text
    paper: dict[str, Any] = r.json()
    qs = [q for p in paper["parts"] for g in p["groups"] for q in g["questions"]]
    items = [
        {"question_id": q["id"], "option_id": q["options"][i % 4]["id"], "client_seq": i + 1}
        for i, q in enumerate(qs[:10])
    ]
    r = client.put(
        f"{API}/student/attempts/{paper['id']}/answers", headers=S, json={"answers": items}
    )
    assert r.status_code == 200, r.text
    return str(paper["id"])


def row(attempt_id: str) -> dict[str, Any]:
    """Read the attempt straight from the DB (an API GET would finalize it)."""
    with engine.connect() as c:
        m = (
            c.execute(
                text(
                    "SELECT status, submit_reason, submitted_at, finalized_at, "
                    "total_questions, correct_count, wrong_count, skipped_count "
                    "FROM exam_attempt WHERE id = :id"
                ),
                {"id": attempt_id},
            )
            .mappings()
            .one()
        )
    return dict(m)


def run_script() -> tuple[int, str]:
    env = dict(os.environ, DATABASE_URL=DB_URL.render_as_string(hide_password=False))
    env["PYTHONUTF8"] = "1"
    p = subprocess.run(
        [sys.executable, "-m", "app.toeic.finalize_expired"],
        env=env,
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[2] / "backend",
    )
    return p.returncode, (p.stdout + p.stderr).strip()


# ------------------------------------------------------------------ setup
print(f"API={API} DB={DB}", flush=True)
exam_time_up = new_exam("hết giờ (1 phút)", duration=1)
exam_running = new_exam("còn giờ (120 phút)", duration=120)
exam_close_at = new_exam("đóng theo lịch", duration=120, close_at=now() + timedelta(seconds=50))
exam_closed_now = new_exam("GV đóng sớm", duration=120)

a_time_up = start_and_answer(exam_time_up)
a_running = start_and_answer(exam_running)
a_close_at = start_and_answer(exam_close_at)
a_closed_now = start_and_answer(exam_closed_now)

# 0. before any deadline: the script must not touch anything of ours
rc, out = run_script()
ours = [a_time_up, a_running, a_close_at, a_closed_now]
record(
    "Chạy khi chưa hết giờ: không finalize attempt còn thời gian",
    rc == 0 and all(row(a)["status"] == "IN_PROGRESS" for a in ours),
    f"exit={rc}; log='{out.splitlines()[-1] if out else ''}'; 4 attempt vẫn in_progress",
)

# lecturer closes one exam early: the close endpoint grades at once
r = client.post(f"{API}/exams/{exam_closed_now}/close", headers=T)
assert r.status_code == 200, r.text
closed_before = row(a_closed_now)
record(
    "GV đóng đề sớm: attempt tự nộp ngay (reason exam_closed)",
    closed_before["status"] == "SUBMITTED" and closed_before["submit_reason"] == "EXAM_CLOSED",
    f"status={closed_before['status']} reason={closed_before['submit_reason']} "
    f"correct={closed_before['correct_count']}/{closed_before['total_questions']}",
)

print("waiting 75 s for the 1-minute deadline and the scheduled close …", flush=True)
time.sleep(75)
before = {a: row(a) for a in ours}
record(
    "Sau deadline, trước khi chạy script: attempt vẫn in_progress (không ai gọi API)",
    before[a_time_up]["status"] == "IN_PROGRESS" and before[a_close_at]["status"] == "IN_PROGRESS",
    f"time_up={before[a_time_up]['status']} close_at={before[a_close_at]['status']}",
)

# 1. first run
rc, out = run_script()
after1 = {a: row(a) for a in ours}
record(
    "Lần 1: finalize attempt hết deadline (reason time_up)",
    rc == 0 and after1[a_time_up]["status"] == "SUBMITTED"
    and after1[a_time_up]["submit_reason"] == "TIME_UP",
    f"exit={rc}; log='{out.splitlines()[-1]}'; "
    f"{after1[a_time_up]['submit_reason']} correct={after1[a_time_up]['correct_count']} "
    f"wrong={after1[a_time_up]['wrong_count']} skipped={after1[a_time_up]['skipped_count']}"
    f"/{after1[a_time_up]['total_questions']}",
)
record(
    "Lần 1: finalize attempt của đề đã tới giờ đóng (reason exam_closed)",
    after1[a_close_at]["status"] == "SUBMITTED"
    and after1[a_close_at]["submit_reason"] == "EXAM_CLOSED",
    f"{after1[a_close_at]['submit_reason']} submitted_at={after1[a_close_at]['submitted_at']}",
)
record(
    "Lần 1: KHÔNG finalize attempt còn thời gian",
    after1[a_running]["status"] == "IN_PROGRESS",
    f"status={after1[a_running]['status']}",
)
record(
    "Lần 1: attempt GV đã đóng không bị chấm lại",
    after1[a_closed_now] == closed_before,
    f"finalized_at giữ nguyên {closed_before['finalized_at']}",
)

# 2. second run: idempotent
rc2, out2 = run_script()
after2 = {a: row(a) for a in ours}
record(
    "Lần 2: không chấm lại, kết quả & finalized_at không đổi, exit 0",
    rc2 == 0 and after2 == after1,
    f"exit={rc2}; log='{out2.splitlines()[-1]}'",
)

# 3. result + history visible to the student
r = client.get(f"{API}/student/attempts/{a_time_up}/result", headers=S)
hist = client.get(f"{API}/student/attempts", headers=S)
record(
    "Kết quả & lịch sử của SV hiển thị attempt tự nộp",
    r.status_code == 200 and hist.status_code == 200 and a_time_up in hist.text,
    f"GET result → {r.status_code}; GET history → {hist.status_code}, chứa attempt",
)

passed = sum(ok for _, ok, _ in results)
print(f"\n{passed}/{len(results)} PASS")
sys.exit(0 if passed == len(results) else 1)
