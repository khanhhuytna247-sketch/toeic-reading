# ruff: noqa: T201 - a report script prints its results
"""Edge cases of the exam rules, checked over real HTTP against a running backend.

Run it ONLY against a backend on the TEST database (it creates exams and users):

    cd backend
    EDGE_API=http://127.0.0.1:8001 \
    EDGE_TEACHER_EMAIL=gv.demo@example.com EDGE_TEACHER_PASSWORD=... \
    EDGE_STUDENT_EMAIL=sv.demo@example.com EDGE_STUDENT_PASSWORD=... \
    uv run python ../docs/testing/edge_cases_api.py

Every exam it creates is imported from docs/samples/TOEIC_Reading_DEMO_Practice_3.docx
(title "[DEMO] ...", file name TOEIC_Reading_DEMO_...), so `seed_demo_exams remove`
deletes them. Passwords come from the environment, never from this file.
"""

from __future__ import annotations

import os
import secrets
import sys
import time
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

API = os.environ.get("EDGE_API", "http://127.0.0.1:8001").rstrip("/") + "/api/v1"
SAMPLE = (
    Path(__file__).resolve().parents[1]
    / "samples"
    / "TOEIC_Reading_DEMO_Practice_3.docx"
)
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

client = httpx.Client(timeout=120)
results: list[tuple[str, bool, str]] = []


def login(email: str, password: str) -> dict[str, str]:
    r = client.post(
        f"{API}/login/access-token", data={"username": email, "password": password}
    )
    r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def now() -> datetime:
    return datetime.now(UTC)


def iso(t: datetime) -> str:
    return t.isoformat()


def code(r: httpx.Response) -> str | None:
    try:
        detail = r.json().get("detail")
    except ValueError:
        return None
    return detail.get("code") if isinstance(detail, dict) else None


def check(name: str) -> Callable[[Callable[[], str]], Callable[[], str]]:
    """Run the scenario now and record PASS / FAIL with its evidence."""

    def run(fn: Callable[[], str]) -> Callable[[], str]:
        try:
            evidence = fn()
            results.append((name, True, evidence))
        except AssertionError as e:
            results.append((name, False, f"FAIL: {e}"))
        except Exception as e:  # noqa: BLE001 - report, keep going
            results.append((name, False, f"ERROR: {type(e).__name__}: {e}"))
        return fn

    return run


# ------------------------------------------------------------------ setup
T = login(os.environ["EDGE_TEACHER_EMAIL"], os.environ["EDGE_TEACHER_PASSWORD"])
S = login(os.environ["EDGE_STUDENT_EMAIL"], os.environ["EDGE_STUDENT_PASSWORD"])

# a second, throw-away student account (test database only)
other_email = f"edge.student.{secrets.token_hex(4)}@example.com"
other_password = secrets.token_urlsafe(16)
r = client.post(
    f"{API}/users/signup",
    json={"email": other_email, "password": other_password, "full_name": "Edge test"},
)
assert r.status_code == 200, r.text
S2 = login(other_email, other_password)


def new_exam(label: str, *, duration: int | None = None) -> str:
    """Import the sample DOCX as a new DRAFT exam and return its id."""
    with SAMPLE.open("rb") as f:
        r = client.post(
            f"{API}/exams/import/preview",
            headers=T,
            files={"file": (SAMPLE.name, f, DOCX)},
        )
    assert r.status_code == 200, r.text
    p = r.json()
    r = client.post(
        f"{API}/exams/import/confirm",
        headers=T,
        json={"preview_id": p["preview_id"], "checksum": p["checksum"]},
    )
    assert r.status_code in (200, 201), r.text
    exam_id: str = r.json()["exam_id"]
    body: dict[str, Any] = {"title": f"[DEMO] Edge case – {label}"}
    if duration:
        body["duration_minutes"] = duration
    r = client.patch(f"{API}/exams/{exam_id}", headers=T, json=body)
    assert r.status_code == 200, r.text
    return exam_id


def publish(exam_id: str, open_at: datetime, close_at: datetime | None = None) -> None:
    body = {"open_at": iso(open_at), "close_at": iso(close_at) if close_at else None}
    r = client.post(f"{API}/exams/{exam_id}/publish", headers=T, json=body)
    assert r.status_code == 200, r.text


def questions(paper: dict[str, Any]) -> Iterator[dict[str, Any]]:
    for part in paper["parts"]:
        for group in part["groups"]:
            yield from group["questions"]


def start(exam_id: str, headers: dict[str, str] = S) -> httpx.Response:
    return client.post(f"{API}/student/exams/{exam_id}/attempts", headers=headers)


def save(
    attempt_id: str,
    items: list[tuple[str, str | None, int]],
    headers: dict[str, str] = S,
) -> httpx.Response:
    body = {
        "answers": [
            {"question_id": q, "option_id": o, "client_seq": seq} for q, o, seq in items
        ]
    }
    return client.put(
        f"{API}/student/attempts/{attempt_id}/answers", headers=headers, json=body
    )


def submit(attempt_id: str, headers: dict[str, str] = S) -> httpx.Response:
    return client.post(f"{API}/student/attempts/{attempt_id}/submit", headers=headers)


def student_list() -> dict[str, dict[str, Any]]:
    r = client.get(f"{API}/student/exams", headers=S)
    assert r.status_code == 200, r.text
    return {e["id"]: e for e in r.json()["data"]}


# ------------------------------------------------------------------ scenarios


@check("Đề chưa mở: thấy trong danh sách (sắp mở) nhưng không bắt đầu được")
def _() -> str:
    eid = new_exam("chưa mở")
    publish(eid, now() + timedelta(hours=1))
    listed = student_list().get(eid)
    assert listed is not None, "upcoming exam missing from the list"
    r = start(eid)
    assert r.status_code == 409 and code(r) == "EXAM_NOT_OPEN", r.text
    return f"có trong danh sách; POST start → {r.status_code} {code(r)}"


@check("Đề đã đóng: không còn trong danh sách, không bắt đầu được")
def _() -> str:
    eid = new_exam("đã đóng")
    publish(eid, now() - timedelta(minutes=1))
    r = client.post(f"{API}/exams/{eid}/close", headers=T)
    assert r.status_code == 200, r.text
    assert eid not in student_list(), "closed exam still listed"
    r = start(eid)
    assert r.status_code in (404, 409) and code(r) in (
        "EXAM_CLOSED",
        "EXAM_NOT_FOUND",
    ), r.text
    return f"không có trong danh sách; POST start → {r.status_code} {code(r)}"


@check("Giảng viên đóng đề khi SV đang làm: bài tự nộp, không lưu thêm được")
def _() -> str:
    eid = new_exam("đóng giữa giờ")
    publish(eid, now() - timedelta(minutes=1))
    r = start(eid)
    assert r.status_code == 201, r.text
    paper = r.json()
    q = next(questions(paper))
    assert save(paper["id"], [(q["id"], q["options"][0]["id"], 1)]).status_code == 200
    r = client.post(f"{API}/exams/{eid}/close", headers=T)
    assert r.status_code == 200, r.text
    r = save(paper["id"], [(q["id"], q["options"][1]["id"], 2)])
    assert r.status_code == 409 and code(r) in (
        "ATTEMPT_EXPIRED",
        "ATTEMPT_SUBMITTED",
    ), r.text
    res = client.get(f"{API}/student/attempts/{paper['id']}/result", headers=S)
    assert res.status_code == 200, res.text
    result = res.json()
    assert result["status"] == "SUBMITTED", result
    assert result["submit_reason"] == "EXAM_CLOSED", result
    assert result["skipped_count"] == 99, result  # the first choice was kept
    return (
        f"lưu sau khi đóng → {r.status_code} {code(r)}; "
        f"kết quả SUBMITTED/EXAM_CLOSED, 1 câu đã chọn được giữ"
    )


@check("Hết thời gian làm bài: không lưu được, bài tự nộp (TIME_UP)")
def _() -> str:
    eid = new_exam("hết giờ", duration=1)
    publish(eid, now() - timedelta(minutes=1))
    r = start(eid)
    assert r.status_code == 201, r.text
    paper = r.json()
    q = next(questions(paper))
    assert save(paper["id"], [(q["id"], q["options"][0]["id"], 1)]).status_code == 200
    deadline = datetime.fromisoformat(paper["deadline_at"])
    time.sleep(max(0.0, (deadline - now()).total_seconds()) + 3)
    r = save(paper["id"], [(q["id"], q["options"][1]["id"], 2)])
    assert r.status_code == 409 and code(r) == "ATTEMPT_EXPIRED", r.text
    result = client.get(
        f"{API}/student/attempts/{paper['id']}/result", headers=S
    ).json()
    assert result["submit_reason"] == "TIME_UP", result
    assert result["skipped_count"] == 99, result
    return "lưu sau hạn → 409 ATTEMPT_EXPIRED; kết quả TIME_UP, 1 câu đã chọn được giữ"


@check("Hạn nộp = min(bắt đầu + thời lượng, giờ đóng đề)")
def _() -> str:
    eid = new_exam("đóng sớm hơn thời lượng")
    close = now() + timedelta(minutes=10)
    publish(eid, now() - timedelta(minutes=1), close)
    r = start(eid)
    assert r.status_code == 201, r.text
    deadline = datetime.fromisoformat(r.json()["deadline_at"])
    assert abs((deadline - close).total_seconds()) < 2, (deadline, close)
    submit(r.json()["id"])
    return "đề 75 phút, đóng sau 10 phút → deadline_at = giờ đóng"


@check("Token sai / hết hạn bị từ chối")
def _() -> str:
    bad = {"Authorization": "Bearer not-a-valid-token"}
    r = client.get(f"{API}/student/exams", headers=bad)
    assert r.status_code in (401, 403), r.text
    r2 = client.get(f"{API}/student/exams")
    assert r2.status_code == 401, r2.text
    return f"token sai → {r.status_code}; không token → {r2.status_code}"


@check("Sinh viên gọi API giảng viên bị chặn; giảng viên gọi API sinh viên bị chặn")
def _() -> str:
    r = client.get(f"{API}/exams/", headers=S)
    assert r.status_code == 403, r.text
    r2 = client.post(
        f"{API}/exams/import/preview",
        headers=S,
        files={"file": ("x.docx", b"x", DOCX)},
    )
    assert r2.status_code == 403, r2.text
    r3 = client.get(f"{API}/student/exams", headers=T)
    assert r3.status_code == 403, r3.text
    return f"SV → /exams {r.status_code}, import {r2.status_code}; GV → /student/exams {r3.status_code}"


@check("Không xem/sửa/nộp được lượt thi của sinh viên khác")
def _() -> str:
    eid = new_exam("lượt thi người khác")
    publish(eid, now() - timedelta(minutes=1))
    paper = start(eid).json()
    q = next(questions(paper))
    codes = [
        client.get(f"{API}/student/attempts/{paper['id']}", headers=S2).status_code,
        save(paper["id"], [(q["id"], q["options"][0]["id"], 1)], S2).status_code,
        submit(paper["id"], S2).status_code,
        client.get(
            f"{API}/student/attempts/{paper['id']}/result", headers=S2
        ).status_code,
    ]
    assert codes == [404, 404, 404, 404], codes
    submit(paper["id"])
    return f"xem / lưu / nộp / kết quả bằng tài khoản khác → {codes}"


@check("Mở lại khi đang có lượt thi dở: không tạo lượt mới, trả attempt_id để làm tiếp")
def _() -> str:
    eid = new_exam("mở lại")
    publish(eid, now() - timedelta(minutes=1))
    paper = start(eid).json()
    q = next(questions(paper))
    save(paper["id"], [(q["id"], q["options"][2]["id"], 1)])
    r = start(eid)
    assert r.status_code == 409 and code(r) == "ATTEMPT_IN_PROGRESS", r.text
    assert r.json()["detail"]["attempt_id"] == paper["id"], r.text
    resumed = client.get(f"{API}/student/attempts/{paper['id']}", headers=S).json()
    saved = {a["question_id"]: a["option_id"] for a in resumed["answers"]}
    assert saved == {q["id"]: q["options"][2]["id"]}, saved
    assert resumed["deadline_at"] == paper["deadline_at"]
    submit(paper["id"])
    return "start lần 2 → 409 ATTEMPT_IN_PROGRESS + đúng attempt_id; đáp án và hạn giữ nguyên"


@check("Nộp nhiều lần / mất mạng khi nộp rồi gửi lại: chấm đúng 1 lần, cùng kết quả")
def _() -> str:
    eid = new_exam("nộp nhiều lần")
    publish(eid, now() - timedelta(minutes=1))
    paper = start(eid).json()
    qs = list(questions(paper))
    save(
        paper["id"],
        [(q["id"], q["options"][0]["id"], i + 1) for i, q in enumerate(qs[:5])],
    )
    first = submit(paper["id"])
    assert first.status_code == 200, first.text
    again = [submit(paper["id"]) for _ in range(3)]
    assert all(r.status_code == 200 for r in again), [r.text for r in again]
    assert all(r.json() == first.json() for r in again), "result changed"
    late = save(paper["id"], [(qs[6]["id"], qs[6]["options"][0]["id"], 99)])
    assert late.status_code == 409 and code(late) == "ATTEMPT_SUBMITTED", late.text
    hist = client.get(f"{API}/student/attempts", headers=S).json()["data"]
    assert sum(1 for a in hist if a["attempt_id"] == paper["id"]) == 1
    res = first.json()
    total = res["correct_count"] + res["wrong_count"] + res["skipped_count"]
    assert total == 100 and res["skipped_count"] == 95, res
    return (
        f"4 lần nộp → cùng kết quả {res['correct_count']}/100; "
        f"lưu sau khi nộp → 409 ATTEMPT_SUBMITTED; lịch sử có 1 lượt"
    )


@check("Lưu đáp án: request cũ gửi lại không ghi đè; client_seq > INT32 bị từ chối")
def _() -> str:
    eid = new_exam("thứ tự lưu")
    publish(eid, now() - timedelta(minutes=1))
    paper = start(eid).json()
    q = next(questions(paper))
    a, b = q["options"][0]["id"], q["options"][1]["id"]
    assert save(paper["id"], [(q["id"], b, 5)]).json()["applied"] == 1
    stale = save(paper["id"], [(q["id"], a, 3)]).json()
    resumed = client.get(f"{API}/student/attempts/{paper['id']}", headers=S).json()
    assert {x["question_id"]: x["option_id"] for x in resumed["answers"]} == {
        q["id"]: b
    }
    big = save(paper["id"], [(q["id"], a, 2**31)])
    assert big.status_code == 422, big.text
    submit(paper["id"])
    return f"seq 3 sau seq 5 → applied={stale['applied']}, đáp án giữ B; seq 2^31 → 422"


@check("Sửa đề sau khi đã có lượt thi: tạo phiên bản mới, kết quả cũ không đổi")
def _() -> str:
    eid = new_exam("sửa sau khi có lượt thi")
    publish(eid, now() - timedelta(minutes=1))
    paper = start(eid).json()
    q101 = next(q for q in questions(paper) if q["question_number"] == 101)
    save(paper["id"], [(q101["id"], q101["options"][0]["id"], 1)])
    before = submit(paper["id"]).json()
    detail = client.get(f"{API}/exams/{eid}", headers=T).json()

    def walk(o: Any) -> Iterator[dict[str, Any]]:
        if isinstance(o, dict):
            if o.get("question_number") == 101 and "options" in o:
                yield o
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)

    tq = next(walk(detail))
    correct = next(o["label"] for o in tq["options"] if o["is_correct"])
    other = next(lbl for lbl in "ABCD" if lbl != correct)
    r = client.put(
        f"{API}/exams/{eid}/questions/{tq['id']}",
        headers=T,
        json={"correct_label": other},
    )
    assert r.status_code == 200, r.text
    upd = r.json()
    assert upd["new_version_created"] and upd["version_no"] == 2, upd
    after = client.get(f"{API}/student/attempts/{paper['id']}/result", headers=S).json()
    assert after["correct_count"] == before["correct_count"], (before, after)
    # a new attempt uses version 2: its question 101 is a new row, and the
    # option that is correct now (matched by its text) is graded as correct
    new_correct = next(o["content"] for o in tq["options"] if o["label"] == other)
    new_paper = start(eid).json()
    nq = next(q for q in questions(new_paper) if q["question_number"] == 101)
    assert nq["id"] != q101["id"], "new attempt still on version 1"
    pick = next(o["id"] for o in nq["options"] if o["content"] == new_correct)
    save(new_paper["id"], [(nq["id"], pick, 1)])
    graded = submit(new_paper["id"]).json()
    assert graded["correct_count"] == 1, graded
    return (
        f"sửa đáp án câu 101 → phiên bản {upd['version_no']}; lượt cũ vẫn "
        f"{before['correct_count']} đúng; lượt mới chấm theo đáp án mới (1 đúng)"
    )


# ------------------------------------------------------------------ report
width = max(len(n) for n, _, _ in results)
failed = 0
for name, ok, evidence in results:
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}  {evidence}")
print(f"\n{len(results) - failed}/{len(results)} passed")
sys.exit(1 if failed else 0)
