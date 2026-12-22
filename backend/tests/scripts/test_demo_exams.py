"""DEMO practice tests: content checks, seeding and a full graded attempt."""

import collections
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, col, select

from app import crud
from app.core.config import settings
from app.models import Exam, ExamAttempt, ExamStatus, Question, UserUpdate
from app.toeic import seed_demo_exams
from app.toeic.demo import all_exams
from app.toeic.demo.docx_builder import IMAGES, build_docx
from app.toeic.demo.model import DEMO_TITLE_PREFIX
from app.toeic.docx_parser import parse_docx

STUDENT = f"{settings.API_V1_STR}/student"
EXAMS = all_exams()


@pytest.mark.parametrize("exam", EXAMS, ids=[e.key for e in EXAMS])
def test_demo_exam_is_a_complete_valid_test(exam: seed_demo_exams.DemoExam) -> None:
    result = parse_docx(build_docx(exam))
    assert result.errors == [] and result.warnings == []
    parsed = result.exam
    assert parsed.title is not None and parsed.title.startswith(DEMO_TITLE_PREFIX)
    assert parsed.duration_minutes == 75
    assert [q.number for q in parsed.questions] == list(range(101, 201))
    per_part = {p.number: sum(len(g.questions) for g in p.groups) for p in parsed.parts}
    assert per_part == {5: 30, 6: 16, 7: 54}
    part6, part7 = parsed.parts[1], parsed.parts[2]
    assert [len(g.questions) for g in part6.groups] == [4, 4, 4, 4]
    kinds = collections.Counter(g.group_type for g in part7.groups)
    assert kinds == {"SINGLE_PASSAGE": 10, "DOUBLE_PASSAGE": 2, "TRIPLE_PASSAGE": 3}
    for g in part7.groups:
        expected = {"SINGLE_PASSAGE": 1, "DOUBLE_PASSAGE": 2, "TRIPLE_PASSAGE": 3}
        assert len(g.passages) == expected[g.group_type]
    assert len(parsed.image_passages) == 1
    for q in parsed.questions:
        options = [q.options[label] for label in "ABCD"]
        assert all(o.strip() for o in options), q.number
        assert len(set(options)) == 4, f"duplicate option in {q.number}"
        assert q.answer in "ABCD" and (q.hint or "").strip()
    # the answer key is spread over the four letters
    letters = collections.Counter(q.answer for q in parsed.questions)
    assert min(letters[x] for x in "ABCD") >= 15


def test_demo_content_is_not_repeated() -> None:
    stems = [q.stem for e in EXAMS for q in e.part5]
    assert len(stems) == len(set(stems)) == 150
    questions = [q.stem for e in EXAMS for g in e.part7 for q in g.questions]
    assert len(questions) == 270
    passages = [
        p.text
        for e in EXAMS
        for g in (*e.part6, *e.part7)
        for p in g.passages
        if p.text
    ]
    assert len(passages) == len(set(passages))
    images = [p.image for e in EXAMS for g in e.part7 for p in g.passages if p.image]
    assert len(images) == len(set(images)) == 5
    assert all((IMAGES / name).is_file() for name in images if name)


@pytest.fixture
def seeded(db: Session, monkeypatch: pytest.MonkeyPatch) -> Generator[dict[str, str]]:
    monkeypatch.setenv("DEMO_TEACHER_PASSWORD", "teacher-demo-pass-1")
    monkeypatch.setenv("DEMO_STUDENT_PASSWORD", "student-demo-pass-1")
    seed_demo_exams.remove(force=True)
    seed_demo_exams.seed()
    # the DEMO accounts may already exist in the test database (seed keeps an
    # existing account as it is): give the student the password of this test
    student = crud.get_user_by_email(session=db, email=seed_demo_exams.STUDENT_EMAIL)
    assert student is not None
    crud.update_user(
        session=db, db_user=student, user_in=UserUpdate(password="student-demo-pass-1")
    )
    yield {"email": seed_demo_exams.STUDENT_EMAIL, "password": "student-demo-pass-1"}
    seed_demo_exams.remove(force=True)
    db.expire_all()


def _demo_exams(db: Session) -> list[Exam]:
    db.expire_all()
    ids = seed_demo_exams.demo_exam_ids(db)
    return list(db.exec(select(Exam).where(col(Exam.id).in_(ids))).all())


@pytest.mark.usefixtures("seeded")
def test_seed_is_idempotent_and_marks_demo_data(db: Session) -> None:
    exams = _demo_exams(db)
    assert len(exams) == 5
    for exam in exams:
        assert exam.title.startswith(DEMO_TITLE_PREFIX)
        assert exam.description and "DEMO" in exam.description
        assert exam.status == ExamStatus.PUBLISHED and exam.close_at is None
    seed_demo_exams.seed()  # second run: nothing new
    assert {e.id for e in _demo_exams(db)} == {e.id for e in exams}


def test_student_takes_a_demo_exam_and_server_grades_it(
    client: TestClient, db: Session, seeded: dict[str, str]
) -> None:
    token = client.post(
        f"{settings.API_V1_STR}/login/access-token",
        data={"username": seeded["email"], "password": seeded["password"]},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    listed = client.get(f"{STUDENT}/exams", headers=headers).json()["data"]
    demo = [e for e in listed if e["title"].startswith(DEMO_TITLE_PREFIX)]
    assert len(demo) == 5 and all(e["total_questions"] == 100 for e in demo)

    paper = client.post(
        f"{STUDENT}/exams/{demo[0]['id']}/attempts", headers=headers
    ).json()
    items = [q for p in paper["parts"] for g in p["groups"] for q in g["questions"]]
    assert len(items) == 100 == len({q["id"] for q in items})
    assert sorted(q["question_number"] for q in items) == list(range(101, 201))
    passages = [ps for p in paper["parts"] for g in p["groups"] for ps in g["passages"]]
    assert sum(1 for ps in passages if ps["image_url"]) == 1

    # answer 70 correctly, 20 wrongly, skip 10: the server must count exactly
    correct = {
        str(q.id): {str(o.id): o.is_correct for o in q.options}
        for q in db.exec(
            select(Question).where(col(Question.id).in_([item["id"] for item in items]))
        ).all()
    }
    answers = []
    for i, item in enumerate(items[:90]):
        right = next(o for o, ok in correct[item["id"]].items() if ok)
        wrong = next(o for o, ok in correct[item["id"]].items() if not ok)
        answers.append(
            {
                "question_id": item["id"],
                "option_id": right if i < 70 else wrong,
                "client_seq": 1,
            }
        )
    r = client.put(
        f"{STUDENT}/attempts/{paper['id']}/answers",
        headers=headers,
        json={"answers": answers},
    )
    assert r.status_code == 200 and r.json()["answered_count"] == 90
    result = client.post(
        f"{STUDENT}/attempts/{paper['id']}/submit", headers=headers
    ).json()
    assert (
        result["correct_count"],
        result["wrong_count"],
        result["skipped_count"],
    ) == (70, 20, 10)
    assert result["accuracy_percent"] == 70.0
    review = client.get(
        f"{STUDENT}/attempts/{paper['id']}/result", headers=headers
    ).json()
    reviewed = [q for p in review["parts"] for g in p["groups"] for q in g["questions"]]
    assert len(reviewed) == 100 and all(q["hint"] for q in reviewed)


@pytest.mark.usefixtures("seeded")
def test_remove_protects_real_attempts(
    client: TestClient,
    db: Session,
    normal_user_token_headers: dict[str, str],
) -> None:
    exam_id = _demo_exams(db)[0].id
    r = client.post(
        f"{STUDENT}/exams/{exam_id}/attempts", headers=normal_user_token_headers
    )
    assert r.status_code == 201
    with pytest.raises(SystemExit):
        seed_demo_exams.remove()
    assert len(_demo_exams(db)) == 5
    seed_demo_exams.remove(force=True)
    assert _demo_exams(db) == []
    db.expire_all()
    assert (
        db.exec(select(ExamAttempt).where(ExamAttempt.exam_id == exam_id)).first()
        is None
    )
