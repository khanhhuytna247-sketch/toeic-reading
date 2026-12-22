"""Lecturer editing: exam settings, passages, questions, and versioning.

Content of a version a student has started is never changed: the edit goes
to a new version, and attempts (finished or running) keep the old one.
"""

import uuid
from collections.abc import Callable, Generator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, col, delete

from app.core.config import settings
from app.models import ExamAttempt, ExamVersion, User
from tests.utils.exam import (
    EXAMS,
    P7_PASSAGE_LINE,
    delete_exams,
    docx_with_pictures,
    import_exam,
    make_png,
)
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string

STUDENT = f"{settings.API_V1_STR}/student"
NEW_TEXT = "Dear Ms. Tran,\nThe meeting has moved to Room 5."


@pytest.fixture
def exams(db: Session) -> Generator[list[uuid.UUID]]:
    ids: list[uuid.UUID] = []
    yield ids
    delete_exams(db, ids)


@pytest.fixture
def new_student(client: TestClient, db: Session) -> Generator[Callable[[], Any]]:
    created: list[uuid.UUID] = []

    def make() -> dict[str, str]:
        email, password = random_email(), random_lower_string()
        r = client.post(
            f"{settings.API_V1_STR}/users/signup",
            json={"email": email, "password": password},
        )
        assert r.status_code == 200, r.text
        created.append(uuid.UUID(r.json()["id"]))
        return user_authentication_headers(
            client=client, email=email, password=password
        )

    yield make
    db.rollback()
    for user_id in created:
        db.exec(delete(ExamAttempt).where(col(ExamAttempt.user_id) == user_id))
        db.exec(delete(User).where(col(User.id) == user_id))
    db.commit()


def _new_exam(
    client: TestClient,
    headers: dict[str, str],
    exams: list[uuid.UUID],
    *,
    publish: bool = False,
    content: bytes | None = None,
) -> str:
    exam_id: str = (
        import_exam(client, headers, content)
        if content
        else import_exam(client, headers)
    )["exam_id"]
    exams.append(uuid.UUID(exam_id))
    if publish:
        r = client.post(
            f"{EXAMS}/{exam_id}/publish",
            headers=headers,
            json={
                "open_at": (datetime.now(UTC) - timedelta(minutes=5)).isoformat(),
                "close_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
            },
        )
        assert r.status_code == 200, r.text
    return exam_id


def _detail(client: TestClient, headers: dict[str, str], exam_id: str) -> Any:
    r = client.get(f"{EXAMS}/{exam_id}", headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


def _part7(detail: dict[str, Any]) -> dict[str, Any]:
    group: dict[str, Any] = detail["parts"][2]["groups"][0]
    return group


def _paper_part7(paper: dict[str, Any]) -> dict[str, Any]:
    part = next(p for p in paper["parts"] if p["part_number"] == 7)
    group: dict[str, Any] = part["groups"][0]
    return group


def _correct_option(detail: dict[str, Any], number: int) -> tuple[str, str]:
    for part in detail["parts"]:
        for group in part["groups"]:
            for q in group["questions"]:
                if q["question_number"] == number:
                    right = next(o for o in q["options"] if o["is_correct"])
                    return q["id"], right["id"]
    raise AssertionError(number)


def _edit_passage(
    client: TestClient,
    headers: dict[str, str],
    exam_id: str,
    passage_id: str,
    body: dict[str, Any],
) -> Any:
    return client.put(
        f"{EXAMS}/{exam_id}/passages/{passage_id}", headers=headers, json=body
    )


# ---------------------------------------------------------------- settings


def test_update_exam_settings_with_validation(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    exams: list[uuid.UUID],
) -> None:
    h = superuser_token_headers
    exam_id = _new_exam(client, h, exams)
    open_at = datetime.now(UTC) + timedelta(days=1)
    r = client.patch(
        f"{EXAMS}/{exam_id}",
        headers=h,
        json={
            "title": "  Đề luyện tập tuần 3  ",
            "description": "Ôn Part 5-7",
            "duration_minutes": 60,
            "open_at": open_at.isoformat(),
            "close_at": (open_at + timedelta(hours=2)).isoformat(),
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["title"] == "Đề luyện tập tuần 3"
    assert r.json()["duration_minutes"] == 60 and r.json()["status"] == "DRAFT"
    detail = _detail(client, h, exam_id)
    assert detail["description"] == "Ôn Part 5-7" and detail["close_at"]

    for body in (
        {"title": "   "},
        {"duration_minutes": 0},
        {"duration_minutes": 301},
        {"close_at": (open_at - timedelta(minutes=1)).isoformat()},
    ):
        r = client.patch(f"{EXAMS}/{exam_id}", headers=h, json=body)
        assert r.status_code == 422, body
    # nothing was changed by the refused requests
    assert _detail(client, h, exam_id)["duration_minutes"] == 60

    # null clears the close time
    r = client.patch(f"{EXAMS}/{exam_id}", headers=h, json={"close_at": None})
    assert r.status_code == 200 and r.json()["close_at"] is None
    assert r.json()["open_at"] is not None
    assert (
        client.patch(f"{EXAMS}/{uuid.uuid4()}", headers=h, json={}).status_code == 404
    )


def test_earlier_close_time_ends_running_attempt(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    exams: list[uuid.UUID],
    new_student: Callable[[], dict[str, str]],
) -> None:
    h = superuser_token_headers
    exam_id = _new_exam(client, h, exams, publish=True)
    student = new_student()
    attempt = client.post(f"{STUDENT}/exams/{exam_id}/attempts", headers=student)
    assert attempt.status_code == 201
    closed_at = datetime.now(UTC) - timedelta(seconds=30)
    r = client.patch(
        f"{EXAMS}/{exam_id}", headers=h, json={"close_at": closed_at.isoformat()}
    )
    assert r.status_code == 200, r.text
    result = client.get(
        f"{STUDENT}/attempts/{attempt.json()['id']}/result", headers=student
    )
    assert result.status_code == 200, result.text
    assert result.json()["status"] == "SUBMITTED"
    assert result.json()["submit_reason"] == "EXAM_CLOSED"


# ---------------------------------------------------------------- content


def test_edit_draft_in_place_with_validation(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    exams: list[uuid.UUID],
) -> None:
    h = superuser_token_headers
    exam_id = _new_exam(client, h, exams)
    detail = _detail(client, h, exam_id)
    passage = _part7(detail)["passages"][0]

    r = _edit_passage(
        client, h, exam_id, passage["id"], {"title": "Memo", "content": NEW_TEXT}
    )
    assert r.status_code == 200, r.text
    assert r.json()["new_version_created"] is False and r.json()["version_no"] == 1
    after = _part7(_detail(client, h, exam_id))["passages"][0]
    assert (after["id"], after["title"], after["content"]) == (
        passage["id"],
        "Memo",
        NEW_TEXT,
    )

    # a text passage cannot be emptied
    r = _edit_passage(client, h, exam_id, passage["id"], {"content": "  "})
    assert r.status_code == 422
    # Part 6 blanks must still match questions 131-134
    part6 = detail["parts"][1]["groups"][0]["passages"][0]
    r = _edit_passage(
        client, h, exam_id, part6["id"], {"content": "No blanks {{131}} {{132}}"}
    )
    assert r.status_code == 422
    assert "131, 132, 133, 134" in r.json()["detail"]
    # Part 5/7 questions need a stem, options cannot be blank
    q_id = _part7(detail)["questions"][0]["id"]
    for body in (
        {"stem": " "},
        {"options": [{"label": "A", "content": " "}]},
        {"options": [{"label": "A", "content": "x"}, {"label": "A", "content": "y"}]},
    ):
        r = client.put(f"{EXAMS}/{exam_id}/questions/{q_id}", headers=h, json=body)
        assert r.status_code == 422, body
    # passage of another exam
    other = _new_exam(client, h, exams)
    assert (
        _edit_passage(client, h, other, passage["id"], {"title": "x"}).status_code
        == 404
    )
    assert _detail(client, h, exam_id)["version_count"] == 1


def test_edit_published_without_attempts_in_place(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    exams: list[uuid.UUID],
) -> None:
    h = superuser_token_headers
    exam_id = _new_exam(client, h, exams, publish=True)
    detail = _detail(client, h, exam_id)
    assert detail["version_locked"] is False
    passage = _part7(detail)["passages"][0]
    r = _edit_passage(client, h, exam_id, passage["id"], {"content": NEW_TEXT})
    assert r.status_code == 200 and r.json()["new_version_created"] is False
    after = _detail(client, h, exam_id)
    assert after["version_no"] == 1 and after["version_status"] == "PUBLISHED"
    assert _part7(after)["passages"][0]["content"] == NEW_TEXT


def test_edit_after_submitted_attempt_creates_version_and_keeps_result(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    exams: list[uuid.UUID],
    new_student: Callable[[], dict[str, str]],
) -> None:
    h = superuser_token_headers
    exam_id = _new_exam(client, h, exams, publish=True)
    detail = _detail(client, h, exam_id)
    old_passage = _part7(detail)["passages"][0]
    q_id, right_id = _correct_option(detail, 147)

    student = new_student()
    attempt = client.post(f"{STUDENT}/exams/{exam_id}/attempts", headers=student).json()
    r = client.put(
        f"{STUDENT}/attempts/{attempt['id']}/answers",
        headers=student,
        json={"answers": [{"question_id": q_id, "option_id": right_id}]},
    )
    assert r.status_code == 200, r.text
    assert (
        client.post(
            f"{STUDENT}/attempts/{attempt['id']}/submit", headers=student
        ).status_code
        == 200
    )
    before = client.get(f"{STUDENT}/attempts/{attempt['id']}/result", headers=student)
    assert before.status_code == 200 and before.json()["correct_count"] == 1
    assert _detail(client, h, exam_id)["version_locked"] is True

    # passage edit -> version 2; then the answer of 147 changes in version 2
    r = _edit_passage(client, h, exam_id, old_passage["id"], {"content": NEW_TEXT})
    assert r.status_code == 200, r.text
    assert r.json()["new_version_created"] is True and r.json()["version_no"] == 2
    v2 = _detail(client, h, exam_id)
    new_q = next(q for q in _part7(v2)["questions"] if q["question_number"] == 147)
    wrong_label = next(o["label"] for o in new_q["options"] if not o["is_correct"])
    r = client.put(
        f"{EXAMS}/{exam_id}/questions/{new_q['id']}",
        headers=h,
        json={"correct_label": wrong_label},
    )
    # version 2 has no attempts yet: edited in place, no version 3
    assert r.status_code == 200 and r.json()["new_version_created"] is False
    v2 = _detail(client, h, exam_id)
    assert v2["version_no"] == 2 and v2["version_count"] == 2
    assert _part7(v2)["passages"][0]["content"] == NEW_TEXT

    # the finished attempt still shows and scores the old version
    after = client.get(f"{STUDENT}/attempts/{attempt['id']}/result", headers=student)
    assert after.json() == before.json()
    db.expire_all()
    old_version = db.get(ExamVersion, uuid.UUID(detail["version_id"]))
    assert old_version is not None and old_version.status == "ARCHIVED"
    stored = db.get(ExamAttempt, uuid.UUID(attempt["id"]))
    assert stored is not None and stored.exam_version_id == old_version.id
    assert stored.correct_count == 1

    # a new student gets version 2
    other = new_student()
    paper = client.post(f"{STUDENT}/exams/{exam_id}/attempts", headers=other).json()
    assert _paper_part7(paper)["passages"][0]["content"] == NEW_TEXT


def test_edit_while_student_is_taking_the_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    exams: list[uuid.UUID],
    new_student: Callable[[], dict[str, str]],
) -> None:
    h = superuser_token_headers
    exam_id = _new_exam(client, h, exams, publish=True)
    detail = _detail(client, h, exam_id)
    old_text = _part7(detail)["passages"][0]["content"]
    q_id, right_id = _correct_option(detail, 147)

    student = new_student()
    attempt = client.post(f"{STUDENT}/exams/{exam_id}/attempts", headers=student).json()
    # started but nothing answered yet: the version is already frozen
    assert _detail(client, h, exam_id)["version_locked"] is True

    new_label = "A" if right_id != _option_id(detail, 147, "A") else "B"
    r = client.put(
        f"{EXAMS}/{exam_id}/questions/{q_id}",
        headers=h,
        json={"correct_label": new_label},
    )
    assert r.status_code == 200 and r.json()["new_version_created"] is True
    # ids from the page loaded before the edit belong to version 1: refused
    old_passage_id = _part7(detail)["passages"][0]["id"]
    r = _edit_passage(client, h, exam_id, old_passage_id, {"content": NEW_TEXT})
    assert r.status_code == 409
    r = client.put(f"{EXAMS}/{exam_id}/questions/{q_id}", headers=h, json={"hint": "x"})
    assert r.status_code == 409
    v2 = _detail(client, h, exam_id)
    r = _edit_passage(
        client, h, exam_id, _part7(v2)["passages"][0]["id"], {"content": NEW_TEXT}
    )
    assert r.status_code == 200 and r.json()["version_no"] == 2
    assert _detail(client, h, exam_id)["version_count"] == 2

    # the running attempt still sees version 1 and is graded with its key
    paper = client.get(f"{STUDENT}/attempts/{attempt['id']}", headers=student).json()
    assert _paper_part7(paper)["passages"][0]["content"] == old_text
    r = client.put(
        f"{STUDENT}/attempts/{attempt['id']}/answers",
        headers=student,
        json={"answers": [{"question_id": q_id, "option_id": right_id}]},
    )
    assert r.status_code == 200, r.text
    result = client.post(f"{STUDENT}/attempts/{attempt['id']}/submit", headers=student)
    assert result.status_code == 200 and result.json()["correct_count"] == 1


def _option_id(detail: dict[str, Any], number: int, label: str) -> str:
    for part in detail["parts"]:
        for group in part["groups"]:
            for q in group["questions"]:
                if q["question_number"] == number:
                    return str(
                        next(o["id"] for o in q["options"] if o["label"] == label)
                    )
    raise AssertionError(number)


def test_new_version_keeps_the_passage_picture(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    exams: list[uuid.UUID],
    new_student: Callable[[], dict[str, str]],
) -> None:
    h = superuser_token_headers
    png = make_png((0, 128, 0))
    exam_id = _new_exam(
        client,
        h,
        exams,
        publish=True,
        content=docx_with_pictures({P7_PASSAGE_LINE: png}),
    )
    detail = _detail(client, h, exam_id)
    passage = _part7(detail)["passages"][0]
    student = new_student()
    attempt = client.post(f"{STUDENT}/exams/{exam_id}/attempts", headers=student).json()

    r = _edit_passage(client, h, exam_id, passage["id"], {"title": "Notice"})
    assert r.status_code == 200 and r.json()["new_version_created"] is True
    new_passage = _part7(_detail(client, h, exam_id))["passages"][0]
    assert new_passage["id"] != passage["id"]
    assert new_passage["title"] == "Notice"
    assert new_passage["image_url"] == passage["image_url"]
    # the student on version 1 still gets the picture
    paper = client.get(f"{STUDENT}/attempts/{attempt['id']}", headers=student).json()
    url = _paper_part7(paper)["passages"][0]["image_url"]
    assert client.get(url, headers=student).content == png
