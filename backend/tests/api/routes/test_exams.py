import uuid
from collections.abc import Generator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, col, delete, func, select

from app.models import (
    AttemptAnswer,
    AttemptStatus,
    Exam,
    ExamAttempt,
    ExamVersion,
    Question,
)
from tests.utils.exam import (
    BROKEN,
    EXAMS,
    VALID,
    delete_exams,
    import_exam,
    preview_ids,
    upload,
)
from tests.utils.user import create_random_user

URL = EXAMS


@pytest.fixture
def cleanup(db: Session) -> Generator[list[uuid.UUID]]:
    ids: list[uuid.UUID] = []
    yield ids
    delete_exams(db, ids)


def _exam_count(db: Session) -> int:
    db.expire_all()
    return db.exec(select(func.count()).select_from(Exam)).one()


def test_import_valid_docx(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    cleanup: list[uuid.UUID],
) -> None:
    body = import_exam(client, superuser_token_headers, VALID)
    cleanup.append(uuid.UUID(body["exam_id"]))
    assert body["total_questions"] == 10
    assert body["parts"] == [5, 6, 7]

    detail = client.get(f"{URL}/{body['exam_id']}", headers=superuser_token_headers)
    assert detail.status_code == 200
    d = detail.json()
    assert d["title"] == "TOEIC Reading – Đề mẫu số 1"
    assert [p["part_number"] for p in d["parts"]] == [5, 6, 7]
    part6 = d["parts"][1]["groups"][0]
    assert "{{131}}" in part6["passages"][0]["content"]
    q101 = d["parts"][0]["groups"][0]["questions"][0]
    assert [o["label"] for o in q101["options"] if o["is_correct"]] == ["B"]
    assert q101["hint"].startswith("Sau động từ")


def test_import_invalid_docx_saves_nothing(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    before, previews = _exam_count(db), preview_ids(db)
    r = upload(client, superuser_token_headers, BROKEN)
    assert r.status_code == 422
    detail = r.json()["detail"]
    messages = " | ".join(e["message"] for e in detail["errors"])
    assert "Câu 103 thiếu đáp án đúng" in messages
    assert "không liên tục" in messages
    assert all(e["line"] for e in detail["errors"])
    assert _exam_count(db) == before
    # not even the uploaded file is kept
    assert preview_ids(db) == previews


def test_import_rejects_non_docx(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    r = upload(client, superuser_token_headers, b"hello", "exam.txt")
    assert r.status_code == 422
    # .docx name but not a Word file
    r = upload(client, superuser_token_headers, b"not a zip", "exam.docx")
    assert r.status_code == 422
    assert r.json()["detail"]["errors"]


def test_students_cannot_use_lecturer_api(
    client: TestClient, normal_user_token_headers: dict[str, str]
) -> None:
    assert client.get(f"{URL}/", headers=normal_user_token_headers).status_code == 403
    assert upload(client, normal_user_token_headers, VALID).status_code == 403


def test_edit_publish_and_versioning(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    cleanup: list[uuid.UUID],
) -> None:
    exam_id = import_exam(client, superuser_token_headers, VALID)["exam_id"]
    cleanup.append(uuid.UUID(exam_id))
    d = client.get(f"{URL}/{exam_id}", headers=superuser_token_headers).json()
    q101 = d["parts"][0]["groups"][0]["questions"][0]

    # 1) No attempts yet: edited in place
    r = client.put(
        f"{URL}/{exam_id}/questions/{q101['id']}",
        headers=superuser_token_headers,
        json={"stem": "Edited stem -------.", "correct_label": "A"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["new_version_created"] is False

    r = client.post(
        f"{URL}/{exam_id}/publish",
        headers=superuser_token_headers,
        json={
            "open_at": datetime.now(UTC).isoformat(),
            "close_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
        },
    )
    assert r.status_code == 200 and r.json()["status"] == "PUBLISHED"

    # 2) A student finishes an attempt on version 1 (answers A, graded correct)
    student = create_random_user(db)
    version1 = db.get(ExamVersion, uuid.UUID(d["version_id"]))
    assert version1 is not None
    question = db.get(Question, uuid.UUID(q101["id"]))
    assert question is not None
    option_a = next(o for o in question.options if o.label == "A")
    now = datetime.now(UTC)
    attempt = ExamAttempt(
        exam_id=version1.exam_id,
        exam_version_id=version1.id,
        user_id=student.id,
        attempt_no=1,
        started_at=now,
        deadline_at=now + timedelta(minutes=75),
        status=AttemptStatus.SUBMITTED,
        total_questions=10,
        correct_count=1,
        wrong_count=0,
        skipped_count=9,
    )
    db.add(attempt)
    db.add(
        AttemptAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_option_id=option_a.id,
            correct_option_id=option_a.id,
            is_correct=True,
        )
    )
    db.commit()

    # 3) Lecturer changes the correct answer again -> new version 2
    r = client.put(
        f"{URL}/{exam_id}/questions/{q101['id']}",
        headers=superuser_token_headers,
        json={"correct_label": "B", "hint": "Đáp án đúng là B"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["new_version_created"] is True
    assert r.json()["version_no"] == 2

    d2 = client.get(f"{URL}/{exam_id}", headers=superuser_token_headers).json()
    assert d2["version_no"] == 2 and d2["version_status"] == "PUBLISHED"
    new_q101 = d2["parts"][0]["groups"][0]["questions"][0]
    assert [o["label"] for o in new_q101["options"] if o["is_correct"]] == ["B"]

    # Old version and the finished attempt are untouched
    db.expire_all()
    old_q = db.get(Question, uuid.UUID(q101["id"]))
    assert old_q is not None
    assert [o.label for o in old_q.options if o.is_correct] == ["A"]
    kept = db.get(ExamAttempt, attempt.id)
    assert kept is not None and kept.correct_count == 1
    assert kept.answers[0].correct_option_id == option_a.id

    # 4) Analytics
    r = client.get(f"{URL}/{exam_id}/analytics", headers=superuser_token_headers)
    assert r.status_code == 200
    a = r.json()
    assert a["attempt_count"] == 1 and a["average_correct"] == 1
    assert a["average_percent"] == 10.0

    db.exec(delete(ExamAttempt).where(col(ExamAttempt.user_id) == student.id))
    db.delete(student)
    db.commit()
