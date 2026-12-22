"""Student exam API: list, start, answers, submit (manual / automatic), result.

Time is simulated by moving deadline_at / close_at in the test database.
"""

import threading
import uuid
from collections.abc import Generator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, col, delete, select

from app.core.config import settings
from app.core.db import engine
from app.models import (
    AttemptAnswer,
    AttemptStatus,
    Exam,
    ExamAttempt,
    SubmitReason,
    User,
)
from app.toeic import student_service
from app.toeic.student_service import StudentExamError
from tests.utils.exam import delete_exams, import_exam
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string

SAMPLES = Path(__file__).resolve().parents[4] / "docs" / "samples"
VALID = SAMPLES / "TOEIC_Reading_DeMau_Tags.docx"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
EXAMS = f"{settings.API_V1_STR}/exams"
STUDENT = f"{settings.API_V1_STR}/student"
# Never allowed in a paper sent before submitting
FORBIDDEN_KEYS = {"is_correct", "correct_option_id", "hint", "label", "layout_json"}


@dataclass
class Student:
    user: User
    headers: dict[str, str]


@dataclass
class ExamInfo:
    id: uuid.UUID
    # question_number -> (question id, correct option id, a wrong option id)
    key: dict[int, tuple[str, str, str]]


def _iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def _keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


@pytest.fixture
def make_student(client: TestClient, db: Session) -> Generator[Any]:
    created: list[uuid.UUID] = []

    def make() -> Student:
        email, password = random_email(), random_lower_string()
        r = client.post(
            f"{settings.API_V1_STR}/users/signup",
            json={"email": email, "password": password},
        )
        assert r.status_code == 200, r.text
        user = db.get(User, uuid.UUID(r.json()["id"]))
        assert user is not None
        created.append(user.id)
        return Student(
            user,
            user_authentication_headers(client=client, email=email, password=password),
        )

    yield make
    db.rollback()
    for user_id in created:
        db.exec(delete(ExamAttempt).where(col(ExamAttempt.user_id) == user_id))
        db.exec(delete(User).where(col(User.id) == user_id))
    db.commit()


@pytest.fixture
def make_exam(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> Generator[Any]:
    created: list[uuid.UUID] = []

    def make(
        *,
        publish: bool = True,
        open_in: timedelta = timedelta(minutes=-5),
        close_in: timedelta | None = timedelta(days=1),
    ) -> ExamInfo:
        exam_id = uuid.UUID(import_exam(client, superuser_token_headers)["exam_id"])
        created.append(exam_id)
        detail = client.get(f"{EXAMS}/{exam_id}", headers=superuser_token_headers)
        key = {}
        for part in detail.json()["parts"]:
            for group in part["groups"]:
                for q in group["questions"]:
                    right = next(o["id"] for o in q["options"] if o["is_correct"])
                    wrong = next(o["id"] for o in q["options"] if not o["is_correct"])
                    key[q["question_number"]] = (q["id"], right, wrong)
        if publish:
            now = datetime.now(UTC)
            body: dict[str, str] = {"open_at": (now + open_in).isoformat()}
            if close_in is not None:
                body["close_at"] = (now + close_in).isoformat()
            r = client.post(
                f"{EXAMS}/{exam_id}/publish", headers=superuser_token_headers, json=body
            )
            assert r.status_code == 200, r.text
        return ExamInfo(exam_id, key)

    yield make
    delete_exams(db, created)


def _start(client: TestClient, s: Student, exam: ExamInfo) -> dict[str, Any]:
    r = client.post(f"{STUDENT}/exams/{exam.id}/attempts", headers=s.headers)
    assert r.status_code == 201, r.text
    return r.json()  # type: ignore[no-any-return]


def _save(
    client: TestClient, s: Student, attempt_id: str, *answers: dict[str, Any]
) -> Any:
    return client.put(
        f"{STUDENT}/attempts/{attempt_id}/answers",
        headers=s.headers,
        json={"answers": list(answers)},
    )


def _expire(db: Session, attempt_id: str) -> datetime:
    """Move the attempt's deadline 5 minutes into the past."""
    attempt = db.get(ExamAttempt, uuid.UUID(attempt_id))
    assert attempt is not None
    now = datetime.now(UTC)
    attempt.started_at = now - timedelta(minutes=80)
    attempt.deadline_at = now - timedelta(minutes=5)
    db.add(attempt)
    db.commit()
    return attempt.deadline_at


def _attempt(db: Session, attempt_id: str) -> ExamAttempt:
    db.expire_all()
    attempt = db.get(ExamAttempt, uuid.UUID(attempt_id))
    assert attempt is not None
    return attempt


# 1 ---------------------------------------------------------------- list


def test_list_shows_open_and_upcoming_not_drafts(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    make_student: Any,
    make_exam: Any,
) -> None:
    s = make_student()
    draft = make_exam(publish=False)
    open_exam = make_exam()
    upcoming = make_exam(open_in=timedelta(hours=2), close_in=timedelta(days=1))
    closed_untaken = make_exam(open_in=timedelta(days=-2), close_in=timedelta(days=1))

    r = client.post(
        f"{EXAMS}/{closed_untaken.id}/close", headers=superuser_token_headers
    )
    assert r.status_code == 200

    r = client.get(f"{STUDENT}/exams", headers=s.headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert "server_time" in body
    by_id = {e["id"]: e for e in body["data"]}
    assert str(draft.id) not in by_id
    assert str(closed_untaken.id) not in by_id
    assert by_id[str(open_exam.id)]["availability"] == "OPEN"
    assert by_id[str(open_exam.id)]["can_start"] is True
    assert by_id[str(open_exam.id)]["duration_minutes"] == 75
    assert by_id[str(open_exam.id)]["total_questions"] == 10
    assert by_id[str(open_exam.id)]["attempt_count"] == 0
    assert by_id[str(upcoming.id)]["availability"] == "UPCOMING"
    assert by_id[str(upcoming.id)]["can_start"] is False
    assert by_id[str(upcoming.id)]["open_at"] is not None


def test_list_shows_my_attempt_status(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s, other = make_student(), make_student()
    exam = make_exam()
    attempt = _start(client, s, exam)
    _start(client, other, exam)

    mine = next(
        e
        for e in client.get(f"{STUDENT}/exams", headers=s.headers).json()["data"]
        if e["id"] == str(exam.id)
    )
    assert mine["attempt_count"] == 1  # the other student's attempt is not counted
    assert mine["in_progress_attempt_id"] == attempt["id"]
    assert mine["can_start"] is False

    client.post(f"{STUDENT}/attempts/{attempt['id']}/submit", headers=s.headers)
    mine = next(
        e
        for e in client.get(f"{STUDENT}/exams", headers=s.headers).json()["data"]
        if e["id"] == str(exam.id)
    )
    assert mine["submitted_count"] == 1 and mine["in_progress_attempt_id"] is None
    assert mine["last_result"]["attempt_id"] == attempt["id"]
    assert mine["can_start"] is True  # retakes are allowed


# 2 ---------------------------------------------------------------- auth


def test_student_api_requires_login(client: TestClient) -> None:
    some = uuid.uuid4()
    calls = [
        client.get(f"{STUDENT}/exams"),
        client.post(f"{STUDENT}/exams/{some}/attempts"),
        client.get(f"{STUDENT}/attempts"),
        client.get(f"{STUDENT}/attempts/{some}"),
        client.put(f"{STUDENT}/attempts/{some}/answers", json={"answers": []}),
        client.post(f"{STUDENT}/attempts/{some}/submit"),
        client.get(f"{STUDENT}/attempts/{some}/result"),
    ]
    assert [r.status_code for r in calls] == [401] * len(calls)


def test_roles_are_separated(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    make_student: Any,
) -> None:
    s = make_student()
    # Student cannot call the lecturer API
    assert client.get(f"{EXAMS}/", headers=s.headers).status_code == 403
    # Lecturer accounts do not take exams
    r = client.get(f"{STUDENT}/exams", headers=superuser_token_headers)
    assert r.status_code == 403


# 3 ---------------------------------------------------------------- ownership


def test_cannot_access_another_students_attempt(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    owner, intruder = make_student(), make_student()
    exam = make_exam()
    paper = _start(client, owner, exam)
    aid = paper["id"]
    qid, right, _ = exam.key[101]

    assert (
        client.get(f"{STUDENT}/attempts/{aid}", headers=intruder.headers).status_code
        == 404
    )
    r = _save(client, intruder, aid, {"question_id": qid, "option_id": right})
    assert r.status_code == 404
    r = client.post(f"{STUDENT}/attempts/{aid}/submit", headers=intruder.headers)
    assert r.status_code == 404
    r = client.get(f"{STUDENT}/attempts/{aid}/result", headers=intruder.headers)
    assert r.status_code == 404
    listed = client.get(f"{STUDENT}/attempts", headers=intruder.headers).json()
    assert aid not in [a["attempt_id"] for a in listed["data"]]

    # The owner's attempt is untouched
    attempt = _attempt(db, aid)
    assert attempt.status == AttemptStatus.IN_PROGRESS
    assert (
        db.exec(
            select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)
        ).all()
        == []
    )

    # Same 404 after submitting
    client.post(f"{STUDENT}/attempts/{aid}/submit", headers=owner.headers)
    r = client.get(f"{STUDENT}/attempts/{aid}/result", headers=intruder.headers)
    assert r.status_code == 404


# 4-6 ---------------------------------------------------------------- start rules


def test_cannot_start_unpublished_exam(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    draft = make_exam(publish=False)
    r = client.post(f"{STUDENT}/exams/{draft.id}/attempts", headers=s.headers)
    assert r.status_code == 404
    assert r.json()["detail"]["code"] == "EXAM_NOT_FOUND"
    r = client.post(f"{STUDENT}/exams/{uuid.uuid4()}/attempts", headers=s.headers)
    assert r.status_code == 404


def test_cannot_start_before_open(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam = make_exam(open_in=timedelta(hours=1), close_in=timedelta(days=1))
    r = client.post(f"{STUDENT}/exams/{exam.id}/attempts", headers=s.headers)
    assert r.status_code == 409
    assert r.json()["detail"]["code"] == "EXAM_NOT_OPEN"


def test_cannot_start_closed_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    make_student: Any,
    make_exam: Any,
    db: Session,
) -> None:
    s = make_student()
    # a) closed by the lecturer
    exam = make_exam()
    client.post(f"{EXAMS}/{exam.id}/close", headers=superuser_token_headers)
    r = client.post(f"{STUDENT}/exams/{exam.id}/attempts", headers=s.headers)
    assert r.status_code == 409
    assert r.json()["detail"]["code"] == "EXAM_CLOSED"
    # b) close time passed
    exam2 = make_exam()
    row = db.get(Exam, exam2.id)
    assert row is not None
    row.open_at = datetime.now(UTC) - timedelta(days=2)
    row.close_at = datetime.now(UTC) - timedelta(minutes=1)
    db.add(row)
    db.commit()
    r = client.post(f"{STUDENT}/exams/{exam2.id}/attempts", headers=s.headers)
    assert r.status_code == 409
    assert r.json()["detail"]["code"] == "EXAM_CLOSED"


# 7 ---------------------------------------------------------------- one attempt at a time


def test_cannot_start_two_attempts(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam = make_exam()
    first = _start(client, s, exam)
    r = client.post(f"{STUDENT}/exams/{exam.id}/attempts", headers=s.headers)
    assert r.status_code == 409
    detail = r.json()["detail"]
    assert detail["code"] == "ATTEMPT_IN_PROGRESS"
    assert detail["attempt_id"] == first["id"]

    # After submitting, a retake gets attempt_no 2
    client.post(f"{STUDENT}/attempts/{first['id']}/submit", headers=s.headers)
    second = _start(client, s, exam)
    assert second["attempt_no"] == 2


def test_concurrent_starts_create_one_attempt(
    make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    barrier = threading.Barrier(4)
    outcomes: list[str] = []
    returned_ids: list[str | None] = []
    lock = threading.Lock()

    def run() -> None:
        attempt_id: str | None
        with Session(engine) as session:
            user = session.get(User, s.user.id)
            assert user is not None
            barrier.wait()
            try:
                attempt_id = str(
                    student_service.start_attempt(session, user, exam.id).id
                )
                result = "created"
            except StudentExamError as e:
                result = e.detail["code"]  # type: ignore[index]
                attempt_id = e.detail.get("attempt_id")  # type: ignore[union-attr]
        with lock:
            outcomes.append(result)
            returned_ids.append(attempt_id)

    threads = [threading.Thread(target=run) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert outcomes.count("created") == 1, outcomes
    assert set(outcomes) <= {"created", "ATTEMPT_IN_PROGRESS"}
    db.expire_all()
    rows = db.exec(
        select(ExamAttempt).where(
            ExamAttempt.user_id == s.user.id, ExamAttempt.exam_id == exam.id
        )
    ).all()
    assert len(rows) == 1
    # every refused start points to the attempt to resume
    assert returned_ids == [str(rows[0].id)] * 4


# 8 ---------------------------------------------------------------- paper


def test_paper_does_not_reveal_answers(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam = make_exam()
    paper = _start(client, s, exam)

    assert not (_keys(paper) & FORBIDDEN_KEYS), _keys(paper) & FORBIDDEN_KEYS
    assert [p["part_number"] for p in paper["parts"]] == [5, 6, 7]
    questions = [q for p in paper["parts"] for g in p["groups"] for q in g["questions"]]
    assert sorted(q["question_number"] for q in questions) == sorted(exam.key)
    assert all(len(q["options"]) == 4 for q in questions)
    part6 = paper["parts"][1]["groups"][0]
    assert part6["group_type"] == "TEXT_COMPLETION"
    assert "{{131}}" in part6["passages"][0]["content"]
    assert paper["status"] == "IN_PROGRESS" and paper["answers"] == []

    # Deadline is set by the server: start + 75 minutes
    started, deadline = _iso(paper["started_at"]), _iso(paper["deadline_at"])
    assert abs((deadline - started) - timedelta(minutes=75)) < timedelta(seconds=1)
    assert 74 * 60 <= paper["remaining_seconds"] <= 75 * 60

    # Resuming returns the same paper, same order
    again = client.get(f"{STUDENT}/attempts/{paper['id']}", headers=s.headers).json()
    assert again["parts"] == paper["parts"]


def test_deadline_is_exam_close_when_earlier(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam = make_exam(close_in=timedelta(minutes=10))
    paper = _start(client, s, exam)
    remaining = paper["remaining_seconds"]
    assert 9 * 60 <= remaining <= 10 * 60


# 9-11 ---------------------------------------------------------------- answers


def test_save_change_and_clear_answer(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    qid, right, wrong = exam.key[101]

    # 9: choose
    r = _save(client, s, aid, {"question_id": qid, "option_id": wrong})
    assert r.status_code == 200, r.text
    assert r.json()["applied"] == 1
    assert r.json()["answers"] == [{"question_id": qid, "option_id": wrong}]
    # retry of the same request: same state
    r = _save(client, s, aid, {"question_id": qid, "option_id": wrong})
    assert r.json()["answers"] == [{"question_id": qid, "option_id": wrong}]

    # 10: change
    r = _save(client, s, aid, {"question_id": qid, "option_id": right})
    assert r.json()["answers"] == [{"question_id": qid, "option_id": right}]
    assert r.json()["answered_count"] == 1

    # 11: clear
    r = _save(client, s, aid, {"question_id": qid, "option_id": None})
    assert r.status_code == 200
    assert r.json()["answers"] == [] and r.json()["answered_count"] == 0
    paper = client.get(f"{STUDENT}/attempts/{aid}", headers=s.headers).json()
    assert paper["answers"] == []

    # Grading fields sent by the client are ignored
    r = _save(
        client,
        s,
        aid,
        {
            "question_id": qid,
            "option_id": wrong,
            "is_correct": True,
            "correct_option_id": wrong,
        },
    )
    assert r.status_code == 200
    stored = db.exec(
        select(AttemptAnswer).where(AttemptAnswer.attempt_id == uuid.UUID(aid))
    ).one()
    assert stored.is_correct is None and stored.correct_option_id is None


def test_retried_older_request_does_not_overwrite(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    qid, right, wrong = exam.key[101]
    _save(client, s, aid, {"question_id": qid, "option_id": wrong, "client_seq": 1})
    _save(client, s, aid, {"question_id": qid, "option_id": right, "client_seq": 2})
    # the first request is re-sent after a network error and arrives late
    r = _save(client, s, aid, {"question_id": qid, "option_id": wrong, "client_seq": 1})
    assert r.status_code == 200
    assert r.json()["ignored"] == 1
    assert r.json()["answers"] == [{"question_id": qid, "option_id": right}]


def test_invalid_answers_are_rejected_and_nothing_saved(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam, other_exam = make_exam(), make_exam()
    aid = _start(client, s, exam)["id"]
    q101, right101, _ = exam.key[101]
    q102, right102, _ = exam.key[102]
    foreign_q, foreign_opt, _ = other_exam.key[101]

    # option of another question; the valid item in the same batch is not saved
    r = _save(
        client,
        s,
        aid,
        {"question_id": q101, "option_id": right101},
        {"question_id": q102, "option_id": right101},
    )
    assert r.status_code == 422 and r.json()["detail"]["code"] == "INVALID_OPTION"
    # question of another exam
    r = _save(client, s, aid, {"question_id": foreign_q, "option_id": foreign_opt})
    assert r.status_code == 422 and r.json()["detail"]["code"] == "INVALID_QUESTION"
    # same question twice
    r = _save(
        client,
        s,
        aid,
        {"question_id": q102, "option_id": right102},
        {"question_id": q102, "option_id": None},
    )
    assert r.status_code == 422 and r.json()["detail"]["code"] == "DUPLICATE_QUESTION"
    paper = client.get(f"{STUDENT}/attempts/{aid}", headers=s.headers).json()
    assert paper["answers"] == []


# 12 ---------------------------------------------------------------- after deadline


def test_save_after_deadline_is_refused_and_auto_submits(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    qid, right, wrong = exam.key[101]
    assert (
        _save(client, s, aid, {"question_id": qid, "option_id": right}).status_code
        == 200
    )
    deadline = _expire(db, aid)

    r = _save(client, s, aid, {"question_id": qid, "option_id": wrong})
    assert r.status_code == 409
    assert r.json()["detail"]["code"] == "ATTEMPT_EXPIRED"

    attempt = _attempt(db, aid)
    assert attempt.status == AttemptStatus.SUBMITTED
    assert attempt.submit_reason == SubmitReason.TIME_UP
    # ended at the deadline, graded later
    assert student_service.as_utc(attempt.submitted_at) == student_service.as_utc(
        deadline
    )  # type: ignore[arg-type]
    assert attempt.finalized_at is not None
    assert student_service.as_utc(attempt.finalized_at) > student_service.as_utc(
        deadline
    )
    # the answer saved in time counts, the late one was not stored
    assert attempt.correct_count == 1 and attempt.skipped_count == 9

    # once submitted, saving is refused
    r = _save(client, s, aid, {"question_id": qid, "option_id": wrong})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "ATTEMPT_SUBMITTED"


# 13 ---------------------------------------------------------------- manual submit


def test_manual_submit_grades_on_server(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    q101, right101, _ = exam.key[101]
    q102, _, wrong102 = exam.key[102]
    q131, right131, _ = exam.key[131]
    _save(
        client,
        s,
        aid,
        {"question_id": q101, "option_id": right101},
        {"question_id": q102, "option_id": wrong102},
        {"question_id": q131, "option_id": right131},
    )
    r = client.post(f"{STUDENT}/attempts/{aid}/submit", headers=s.headers)
    assert r.status_code == 200, r.text
    result = r.json()
    assert result["status"] == "SUBMITTED"
    assert result["submit_reason"] == "USER"
    assert result["total_questions"] == 10
    assert (
        result["correct_count"],
        result["wrong_count"],
        result["skipped_count"],
    ) == (2, 1, 7)
    assert result["accuracy_percent"] == 20.0
    assert result["submitted_at"] is not None

    attempt = _attempt(db, aid)
    answers = db.exec(
        select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)
    ).all()
    assert len(answers) == 10  # skipped questions are recorded too
    assert all(a.correct_option_id is not None for a in answers)


# 14 ---------------------------------------------------------------- automatic submit


def test_auto_submit_when_time_is_up_without_the_app(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    deadline = _expire(db, aid)
    # The app never comes back: the scheduled finalize script ends it
    with Session(engine) as session:
        assert student_service.finalize_expired(session, exam_id=exam.id) == 1
    attempt = _attempt(db, aid)
    assert attempt.status == AttemptStatus.SUBMITTED
    assert attempt.submit_reason == SubmitReason.TIME_UP
    assert student_service.as_utc(attempt.submitted_at) == student_service.as_utc(
        deadline
    )  # type: ignore[arg-type]
    assert attempt.skipped_count == 10


def test_auto_submit_when_lecturer_closes_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    make_student: Any,
    make_exam: Any,
    db: Session,
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    qid, right, _ = exam.key[101]
    _save(client, s, aid, {"question_id": qid, "option_id": right})

    r = client.post(f"{EXAMS}/{exam.id}/close", headers=superuser_token_headers)
    assert r.status_code == 200
    closed_at = _iso(r.json()["close_at"])

    attempt = _attempt(db, aid)
    assert attempt.status == AttemptStatus.SUBMITTED
    assert attempt.submit_reason == SubmitReason.EXAM_CLOSED
    assert attempt.correct_count == 1
    assert abs(student_service.as_utc(attempt.submitted_at) - closed_at) < timedelta(
        seconds=1
    )  # type: ignore[arg-type]
    paper = client.get(f"{STUDENT}/attempts/{aid}", headers=s.headers).json()
    assert paper["status"] == "SUBMITTED" and paper["remaining_seconds"] == 0


def test_auto_submit_when_close_time_passes(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam(close_in=timedelta(minutes=30))
    aid = _start(client, s, exam)["id"]
    # close time reached while the student is working
    row = db.get(Exam, exam.id)
    assert row is not None
    row.open_at = datetime.now(UTC) - timedelta(hours=1)
    row.close_at = datetime.now(UTC) - timedelta(seconds=30)
    db.add(row)
    db.commit()

    r = client.get(f"{STUDENT}/attempts/{aid}", headers=s.headers)
    assert r.status_code == 200
    assert r.json()["status"] == "SUBMITTED"
    assert r.json()["submit_reason"] == "EXAM_CLOSED"


def test_submit_after_deadline_counts_as_automatic(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    _expire(db, aid)
    r = client.post(f"{STUDENT}/attempts/{aid}/submit", headers=s.headers)
    assert r.status_code == 200
    assert r.json()["submit_reason"] == "TIME_UP"


# 15 ---------------------------------------------------------------- idempotent submit


def test_submit_twice_keeps_the_first_result(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    qid, right, _ = exam.key[101]
    _save(client, s, aid, {"question_id": qid, "option_id": right})

    first = client.post(f"{STUDENT}/attempts/{aid}/submit", headers=s.headers).json()
    second = client.post(f"{STUDENT}/attempts/{aid}/submit", headers=s.headers)
    assert second.status_code == 200
    assert second.json() == first
    finalized = _attempt(db, aid).finalized_at

    # time passes, the exam closes: the recorded result never changes
    _expire(db, aid)
    third = client.post(f"{STUDENT}/attempts/{aid}/submit", headers=s.headers).json()
    assert third["correct_count"] == first["correct_count"] == 1
    assert third["submit_reason"] == "USER"
    assert _attempt(db, aid).finalized_at == finalized


def test_concurrent_submits_grade_once(
    client: TestClient, make_student: Any, make_exam: Any, db: Session
) -> None:
    s = make_student()
    exam = make_exam()
    aid = uuid.UUID(_start(client, s, exam)["id"])
    qid, right, _ = exam.key[101]
    _save(client, s, str(aid), {"question_id": qid, "option_id": right})
    barrier = threading.Barrier(4)
    finalized: list[datetime | None] = []
    lock = threading.Lock()

    def run() -> None:
        with Session(engine) as session:
            user = session.get(User, s.user.id)
            assert user is not None
            barrier.wait()
            attempt = student_service.submit_attempt(session, user, aid)
            with lock:
                finalized.append(attempt.finalized_at)

    threads = [threading.Thread(target=run) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(finalized) == 4 and len(set(finalized)) == 1
    attempt = _attempt(db, str(aid))
    assert attempt.correct_count == 1
    answers = db.exec(
        select(AttemptAnswer).where(AttemptAnswer.attempt_id == aid)
    ).all()
    assert len(answers) == 10


# 16 ---------------------------------------------------------------- result


def test_result_and_review(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    exam = make_exam()
    aid = _start(client, s, exam)["id"]
    q101, right101, _ = exam.key[101]
    q102, right102, wrong102 = exam.key[102]
    _save(
        client,
        s,
        aid,
        {"question_id": q101, "option_id": right101},
        {"question_id": q102, "option_id": wrong102},
    )
    # not before submitting
    r = client.get(f"{STUDENT}/attempts/{aid}/result", headers=s.headers)
    assert r.status_code == 409
    assert r.json()["detail"]["code"] == "ATTEMPT_NOT_SUBMITTED"

    client.post(f"{STUDENT}/attempts/{aid}/submit", headers=s.headers)
    r = client.get(f"{STUDENT}/attempts/{aid}/result", headers=s.headers)
    assert r.status_code == 200, r.text
    review = r.json()
    assert (
        review["correct_count"],
        review["wrong_count"],
        review["skipped_count"],
    ) == (1, 1, 8)
    assert review["accuracy_percent"] == 10.0
    questions = {
        q["question_number"]: q
        for p in review["parts"]
        for g in p["groups"]
        for q in g["questions"]
    }
    assert questions[101]["result"] == "CORRECT"
    assert questions[102]["result"] == "WRONG"
    assert questions[102]["selected_option_id"] == wrong102
    assert questions[102]["correct_option_id"] == right102
    assert [o["id"] for o in questions[102]["options"] if o["is_correct"]] == [right102]
    assert [o["id"] for o in questions[102]["options"] if o["selected"]] == [wrong102]
    assert questions[103]["result"] == "SKIPPED"
    assert questions[101]["hint"]  # explanation shown after submitting

    history = client.get(
        f"{STUDENT}/attempts", headers=s.headers, params={"exam_id": str(exam.id)}
    ).json()
    assert history["count"] == 1
    assert history["data"][0]["accuracy_percent"] == 10.0


def test_client_seq_must_fit_the_database_column(
    client: TestClient, make_student: Any, make_exam: Any
) -> None:
    s = make_student()
    paper = _start(client, s, make_exam())
    question = paper["parts"][0]["groups"][0]["questions"][0]
    body = {
        "answers": [
            {
                "question_id": question["id"],
                "option_id": question["options"][0]["id"],
                "client_seq": 2**31,
            }
        ]
    }
    r = client.put(
        f"{STUDENT}/attempts/{paper['id']}/answers", headers=s.headers, json=body
    )
    assert r.status_code == 422
    body["answers"][0]["client_seq"] = 2**31 - 1
    r = client.put(
        f"{STUDENT}/attempts/{paper['id']}/answers", headers=s.headers, json=body
    )
    assert r.status_code == 200 and r.json()["applied"] == 1
