"""Lecturer DOCX import in two steps (preview, confirm) and DOCX pictures."""

import threading
import uuid
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, col, delete, func, select

from app import crud
from app.core.config import settings
from app.models import (
    Exam,
    ExamAttempt,
    ExamImage,
    ExamImportPreview,
    ExamStatus,
    ExamVersion,
    ExamVersionStatus,
    User,
    UserCreate,
)
from app.toeic import docx_parser
from tests.utils.exam import (
    EXAMS,
    P6_PASSAGE_LINE,
    P7_PASSAGE_LINE,
    Q101_LINE,
    VALID,
    confirm,
    delete_exams,
    delete_previews,
    docx_with_pictures,
    import_exam,
    make_png,
    preview_ids,
    upload,
)
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string

IMAGES = f"{settings.API_V1_STR}/images"
RED = make_png((255, 0, 0))
BLUE = make_png((0, 0, 255))


@pytest.fixture
def exams(db: Session) -> Generator[list[uuid.UUID]]:
    ids: list[uuid.UUID] = []
    yield ids
    delete_exams(db, ids)


@pytest.fixture
def previews(db: Session) -> Generator[list[str]]:
    ids: list[str] = []
    yield ids
    delete_previews(db, ids)


@pytest.fixture
def users(db: Session) -> Generator[list[uuid.UUID]]:
    ids: list[uuid.UUID] = []
    yield ids
    db.rollback()
    for user_id in ids:
        db.exec(delete(ExamAttempt).where(col(ExamAttempt.user_id) == user_id))
        db.exec(
            delete(ExamImportPreview).where(
                col(ExamImportPreview.created_by_id) == user_id
            )
        )
        db.exec(delete(User).where(col(User.id) == user_id))
    db.commit()


def _login_new_user(
    client: TestClient, db: Session, users: list[uuid.UUID], *, superuser: bool
) -> dict[str, str]:
    email, password = random_email(), random_lower_string()
    user = crud.create_user(
        session=db,
        user_create=UserCreate(email=email, password=password, is_superuser=superuser),
    )
    users.append(user.id)
    return user_authentication_headers(client=client, email=email, password=password)


def _count(db: Session, model: Any) -> int:
    db.expire_all()
    return db.exec(select(func.count()).select_from(model)).one()


def _preview(
    client: TestClient,
    headers: dict[str, str],
    previews: list[str],
    content: Any = VALID,
) -> dict[str, Any]:
    r = upload(client, headers, content)
    assert r.status_code == 200, r.text
    body: dict[str, Any] = r.json()
    previews.append(body["preview_id"])
    return body


def _passages(detail: dict[str, Any]) -> dict[tuple[int, str | None], dict[str, Any]]:
    return {
        (p["part_number"], ps["title"]): ps
        for p in detail["parts"]
        for g in p["groups"]
        for ps in g["passages"]
    }


# ---------------------------------------------------------------- preview


def test_preview_valid_docx_creates_no_exam_data(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    previews: list[str],
) -> None:
    before = (_count(db, Exam), _count(db, ExamVersion), _count(db, ExamImage))
    body = _preview(client, superuser_token_headers, previews)

    assert body["title"] == "TOEIC Reading – Đề mẫu số 1"
    assert body["total_questions"] == 10
    assert body["duration_minutes"] == 75
    assert [p["part_number"] for p in body["parts"]] == [5, 6, 7]
    assert [p["question_count"] for p in body["parts"]] == [4, 4, 2]
    assert len(body["checksum"]) == 64 and body["image_count"] == 0
    q101 = body["parts"][0]["groups"][0]["questions"][0]
    assert q101["question_number"] == 101 and q101["answer"] == "B"
    assert [o["label"] for o in q101["options"]] == ["A", "B", "C", "D"]
    part6 = body["parts"][1]["groups"][0]
    assert (part6["question_from"], part6["question_to"]) == (131, 134)
    assert "{{131}}" in part6["passages"][0]["content"]

    # Only the uploaded file is kept for step 2: no exam, version or image row
    assert (_count(db, Exam), _count(db, ExamVersion), _count(db, ExamImage)) == before
    stored = db.get(ExamImportPreview, uuid.UUID(body["preview_id"]))
    assert stored is not None and stored.exam_id is None
    assert stored.data == VALID.read_bytes()


def test_preview_invalid_reports_line_errors(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    before = preview_ids(db)
    # a picture in question 101 (not inside a passage)
    content = docx_with_pictures({Q101_LINE: RED})
    r = upload(client, superuser_token_headers, content)
    assert r.status_code == 422, r.text
    detail = r.json()["detail"]
    assert "Không có dữ liệu nào được lưu" in detail["message"]
    [error] = detail["errors"]
    assert error["line"] == Q101_LINE + 1
    assert "Ảnh nằm ngoài PASSAGE" in error["message"]
    assert preview_ids(db) == before


def test_preview_rejects_unsupported_and_large_images(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bmp = (
        b"BM"
        + (58).to_bytes(4, "little")
        + b"\x00\x00\x00\x00"
        + (54).to_bytes(4, "little")
        + (40).to_bytes(4, "little")
        + (1).to_bytes(4, "little", signed=True) * 2
        + (1).to_bytes(2, "little")
        + (24).to_bytes(2, "little")
        + b"\x00" * 24
        + b"\x00\x00\xff\x00"
    )
    r = upload(
        client, superuser_token_headers, docx_with_pictures({P7_PASSAGE_LINE: bmp})
    )
    assert r.status_code == 422
    assert "Định dạng ảnh không hỗ trợ" in r.json()["detail"]["errors"][0]["message"]

    monkeypatch.setattr(docx_parser, "MAX_IMAGE_BYTES", 10)
    r = upload(
        client, superuser_token_headers, docx_with_pictures({P7_PASSAGE_LINE: RED})
    )
    assert r.status_code == 422
    assert "Ảnh quá lớn" in r.json()["detail"]["errors"][0]["message"]


def test_preview_rejects_too_large_file(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    r = upload(client, superuser_token_headers, b"0" * (10 * 1024 * 1024 + 1))
    assert r.status_code == 413


# ---------------------------------------------------------------- confirm


def test_confirm_creates_draft_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    previews: list[str],
    exams: list[uuid.UUID],
) -> None:
    preview = _preview(client, superuser_token_headers, previews)
    r = confirm(client, superuser_token_headers, preview)
    assert r.status_code == 201, r.text
    body = r.json()
    exams.append(uuid.UUID(body["exam_id"]))
    assert body["already_imported"] is False
    assert body["total_questions"] == 10 and body["parts"] == [5, 6, 7]

    db.expire_all()
    exam = db.get(Exam, uuid.UUID(body["exam_id"]))
    version = db.get(ExamVersion, uuid.UUID(body["version_id"]))
    assert exam is not None and version is not None
    assert exam.status == ExamStatus.DRAFT and exam.title == preview["title"]
    assert version.version_no == 1 and version.status == ExamVersionStatus.DRAFT
    assert version.source_checksum == preview["checksum"]
    assert version.source_filename == VALID.name

    detail = client.get(f"{EXAMS}/{exam.id}", headers=superuser_token_headers).json()
    q = {
        q["question_number"]: q
        for p in detail["parts"]
        for g in p["groups"]
        for q in g["questions"]
    }
    for part in preview["parts"]:
        for group in part["groups"]:
            for pq in group["questions"]:
                saved = q[pq["question_number"]]
                assert saved["stem"] == pq["stem"]
                assert [o["content"] for o in saved["options"]] == [
                    o["content"] for o in pq["options"]
                ]
                assert [o["label"] for o in saved["options"] if o["is_correct"]] == [
                    pq["answer"]
                ]
    stored = db.get(ExamImportPreview, uuid.UUID(preview["preview_id"]))
    assert stored is not None and stored.exam_id == exam.id
    assert stored.confirmed_at is not None


def test_confirm_twice_returns_same_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    previews: list[str],
    exams: list[uuid.UUID],
) -> None:
    before = _count(db, Exam)
    preview = _preview(client, superuser_token_headers, previews)
    first = confirm(client, superuser_token_headers, preview)
    assert first.status_code == 201
    exams.append(uuid.UUID(first.json()["exam_id"]))
    again = confirm(client, superuser_token_headers, preview)
    assert again.status_code == 200, again.text
    assert again.json()["already_imported"] is True
    assert again.json()["exam_id"] == first.json()["exam_id"]
    assert _count(db, Exam) == before + 1


def test_concurrent_confirms_create_one_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    previews: list[str],
    exams: list[uuid.UUID],
) -> None:
    before = _count(db, Exam)
    preview = _preview(client, superuser_token_headers, previews)
    results: list[Any] = []

    def run() -> None:
        results.append(confirm(client, superuser_token_headers, preview))

    threads = [threading.Thread(target=run) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(r.status_code for r in results) == [200, 200, 201]
    exam_ids = {r.json()["exam_id"] for r in results}
    assert len(exam_ids) == 1
    exams.append(uuid.UUID(exam_ids.pop()))
    assert _count(db, Exam) == before + 1


def test_confirm_checks_identity_and_integrity(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    previews: list[str],
    users: list[uuid.UUID],
) -> None:
    before = _count(db, Exam)
    preview = _preview(client, superuser_token_headers, previews)
    preview_id = uuid.UUID(preview["preview_id"])

    # checksum of another file
    r = confirm(client, superuser_token_headers, {**preview, "checksum": "0" * 64})
    assert r.status_code == 409
    # malformed checksum / unknown preview
    r = confirm(client, superuser_token_headers, {**preview, "checksum": "x"})
    assert r.status_code == 422
    r = confirm(
        client, superuser_token_headers, {**preview, "preview_id": str(uuid.uuid4())}
    )
    assert r.status_code == 404
    # another lecturer cannot confirm (or see) it
    other = _login_new_user(client, db, users, superuser=True)
    assert confirm(client, other, preview).status_code == 404
    assert (
        client.get(
            f"{EXAMS}/import/previews/{preview_id}/images/0", headers=other
        ).status_code
        == 404
    )

    # stored file changed after preview (integrity check)
    stored = db.get(ExamImportPreview, preview_id)
    assert stored is not None
    stored.data = stored.data + b"tampered"
    db.add(stored)
    db.commit()
    r = confirm(client, superuser_token_headers, preview)
    assert r.status_code == 409

    # expired
    db.refresh(stored)
    stored.data = VALID.read_bytes()
    stored.expires_at = datetime.now(UTC) - timedelta(minutes=1)
    db.add(stored)
    db.commit()
    assert confirm(client, superuser_token_headers, preview).status_code == 410
    assert _count(db, Exam) == before


# ---------------------------------------------------------------- images


def test_images_extracted_and_linked_to_their_passage(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    previews: list[str],
    exams: list[uuid.UUID],
) -> None:
    content = docx_with_pictures({P6_PASSAGE_LINE: RED, P7_PASSAGE_LINE: BLUE})
    images_before = _count(db, ExamImage)
    preview = _preview(client, superuser_token_headers, previews, content)
    assert preview["image_count"] == 2
    in_preview = _passages(preview)
    red_url = in_preview[(6, "Advertisement")]["image_url"]
    blue_url = in_preview[(7, "E-mail")]["image_url"]
    assert red_url and blue_url and red_url != blue_url
    assert client.get(red_url, headers=superuser_token_headers).content == RED
    assert client.get(blue_url, headers=superuser_token_headers).content == BLUE
    assert _count(db, ExamImage) == images_before  # nothing stored by preview

    r = confirm(client, superuser_token_headers, preview)
    assert r.status_code == 201, r.text
    exam_id = r.json()["exam_id"]
    exams.append(uuid.UUID(exam_id))
    assert _count(db, ExamImage) == images_before + 2

    detail = client.get(f"{EXAMS}/{exam_id}", headers=superuser_token_headers).json()
    saved = _passages(detail)
    part6, part7 = saved[(6, "Advertisement")], saved[(7, "E-mail")]
    # the text stays: these passages are text + picture
    assert part6["content"] and part7["content"]
    # an API path with the image id: never a path on the server's disk
    for ps in (part6, part7):
        assert ps["image_path"] is None
        prefix, image_id = ps["image_url"].rsplit("/", 1)
        assert prefix == IMAGES and uuid.UUID(image_id)
    r6 = client.get(part6["image_url"], headers=superuser_token_headers)
    r7 = client.get(part7["image_url"], headers=superuser_token_headers)
    assert (r6.status_code, r6.headers["content-type"], r6.content) == (
        200,
        "image/png",
        RED,
    )
    assert r7.content == BLUE
    assert r6.headers["x-content-type-options"] == "nosniff"
    # no other passage got a picture
    assert [k for k, ps in saved.items() if ps["image_url"]] == [
        (6, "Advertisement"),
        (7, "E-mail"),
    ]
    # preview pictures are no longer served once confirmed
    assert client.get(red_url, headers=superuser_token_headers).status_code == 404


def test_same_picture_stored_once_and_cleaned_with_exam(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    exams: list[uuid.UUID],
) -> None:
    before = _count(db, ExamImage)
    content = docx_with_pictures({P6_PASSAGE_LINE: RED, P7_PASSAGE_LINE: RED})
    first = import_exam(client, superuser_token_headers, content)
    second = import_exam(client, superuser_token_headers, content)
    exams.extend([uuid.UUID(first["exam_id"]), uuid.UUID(second["exam_id"])])
    assert _count(db, ExamImage) == before + 1

    d1 = client.get(f"{EXAMS}/{first['exam_id']}", headers=superuser_token_headers)
    urls = {ps["image_url"] for ps in _passages(d1.json()).values() if ps["image_url"]}
    assert len(urls) == 1

    # deleting one exam keeps the picture still used by the other
    r = client.delete(f"{EXAMS}/{first['exam_id']}", headers=superuser_token_headers)
    assert r.status_code == 200
    assert _count(db, ExamImage) == before + 1
    r = client.delete(f"{EXAMS}/{second['exam_id']}", headers=superuser_token_headers)
    assert r.status_code == 200
    assert _count(db, ExamImage) == before


def test_image_access_rules(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    normal_user_token_headers: dict[str, str],
    db: Session,
    exams: list[uuid.UUID],
    users: list[uuid.UUID],
) -> None:
    content = docx_with_pictures({P7_PASSAGE_LINE: BLUE})
    exam_id = import_exam(client, superuser_token_headers, content)["exam_id"]
    exams.append(uuid.UUID(exam_id))
    detail = client.get(f"{EXAMS}/{exam_id}", headers=superuser_token_headers).json()
    url = _passages(detail)[(7, "E-mail")]["image_url"]

    assert client.get(url).status_code == 401
    student = _login_new_user(client, db, users, superuser=False)
    # draft exam / no attempt: a student cannot read it
    assert client.get(url, headers=student).status_code == 404
    assert (
        client.get(
            f"{IMAGES}/{uuid.uuid4()}", headers=superuser_token_headers
        ).status_code
        == 404
    )

    now = datetime.now(UTC)
    r = client.post(
        f"{EXAMS}/{exam_id}/publish",
        headers=superuser_token_headers,
        json={"open_at": (now - timedelta(minutes=1)).isoformat()},
    )
    assert r.status_code == 200
    r = client.post(
        f"{settings.API_V1_STR}/student/exams/{exam_id}/attempts", headers=student
    )
    assert r.status_code == 201, r.text
    paper = r.json()
    student_url = _passages(paper)[(7, "E-mail")]["image_url"]
    assert student_url == url
    got = client.get(student_url, headers=student)
    assert got.status_code == 200 and got.content == BLUE
    # another student without an attempt still cannot
    assert client.get(url, headers=normal_user_token_headers).status_code == 404


# ---------------------------------------------------------------- authorization


def test_students_cannot_call_import_or_edit_api(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    normal_user_token_headers: dict[str, str],
    previews: list[str],
    exams: list[uuid.UUID],
) -> None:
    preview = _preview(client, superuser_token_headers, previews)
    student = normal_user_token_headers
    assert upload(client, student, VALID).status_code == 403
    assert confirm(client, student, preview).status_code == 403
    assert (
        client.get(
            f"{EXAMS}/import/previews/{preview['preview_id']}/images/0", headers=student
        ).status_code
        == 403
    )
    exam_id = import_exam(client, superuser_token_headers)["exam_id"]
    exams.append(uuid.UUID(exam_id))
    detail = client.get(f"{EXAMS}/{exam_id}", headers=superuser_token_headers).json()
    group = detail["parts"][2]["groups"][0]
    calls = [
        client.patch(f"{EXAMS}/{exam_id}", headers=student, json={"title": "x"}),
        client.put(
            f"{EXAMS}/{exam_id}/passages/{group['passages'][0]['id']}",
            headers=student,
            json={"title": "x"},
        ),
        client.put(
            f"{EXAMS}/{exam_id}/questions/{group['questions'][0]['id']}",
            headers=student,
            json={"stem": "x"},
        ),
        client.post(f"{EXAMS}/{exam_id}/publish", headers=student, json={}),
        client.post(f"{EXAMS}/{exam_id}/close", headers=student),
        client.delete(f"{EXAMS}/{exam_id}", headers=student),
        client.get(f"{EXAMS}/{exam_id}/analytics", headers=student),
    ]
    assert [c.status_code for c in calls] == [403] * len(calls)
    unauthenticated = client.post(f"{EXAMS}/import/confirm", json={})
    assert unauthenticated.status_code == 401
