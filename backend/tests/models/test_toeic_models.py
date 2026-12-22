"""Database-level checks of the TOEIC models on Microsoft SQL Server.

Each test uses its own session and removes what it created, because the
template's session fixture only cleans the user and item tables.
"""

import uuid
from collections.abc import Generator
from datetime import UTC, datetime, timedelta, timezone

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, delete, select

from app.core.db import engine
from app.models import (
    AttemptAnswer,
    AttemptStatus,
    Exam,
    ExamAttempt,
    ExamPart,
    ExamVersion,
    ExamVersionStatus,
    Passage,
    PassageType,
    Question,
    QuestionGroup,
    QuestionGroupType,
    QuestionOption,
    SubmitReason,
    User,
)
from tests.utils.user import create_random_user

VIETNAMESE = (
    "Gợi ý: chọn đại từ tân ngữ 'her' sau động từ 'help' — ổn định, đúng chuẩn."
)


@pytest.fixture
def session() -> Generator[Session]:
    with Session(engine) as s:
        yield s


@pytest.fixture
def student(session: Session) -> Generator[User]:
    user = create_random_user(session)
    yield user
    # Attempts first (exam_attempt -> exam is NO ACTION), then the user
    session.rollback()
    session.exec(delete(ExamAttempt).where(col(ExamAttempt.user_id) == user.id))
    session.exec(delete(User).where(col(User.id) == user.id))
    session.commit()


@pytest.fixture
def exam_ids(session: Session) -> Generator[list[uuid.UUID]]:
    created: list[uuid.UUID] = []
    yield created
    session.rollback()
    for exam_id in created:
        session.exec(delete(ExamAttempt).where(col(ExamAttempt.exam_id) == exam_id))
        session.exec(delete(Exam).where(col(Exam.id) == exam_id))
    session.commit()


def _options(question: Question, correct: str) -> list[QuestionOption]:
    return [
        QuestionOption(
            question_id=question.id,
            label=label,
            content=f"Option {label}",
            is_correct=label == correct,
            order_index=i,
        )
        for i, label in enumerate("ABCD")
    ]


def build_exam(session: Session, exam_ids: list[uuid.UUID]) -> ExamVersion:
    """Small exam covering Part 5, Part 6 and Part 7 (single, triple, image)."""
    exam = Exam(title="Đề TOEIC Reading mẫu", description=VIETNAMESE)
    exam_ids.append(exam.id)
    version = ExamVersion(exam_id=exam.id, version_no=1)
    session.add_all([exam, version])

    part5 = ExamPart(exam_version_id=version.id, part_number=5, order_index=0)
    part6 = ExamPart(exam_version_id=version.id, part_number=6, order_index=1)
    part7 = ExamPart(exam_version_id=version.id, part_number=7, order_index=2)
    session.add_all([part5, part6, part7])

    # Part 5: one standalone group per question, no passage
    g101 = QuestionGroup(
        exam_part_id=part5.id,
        group_type=QuestionGroupType.STANDALONE,
        question_from=101,
        question_to=101,
    )
    q101 = Question(
        question_group_id=g101.id,
        exam_version_id=version.id,
        question_number=101,
        stem="Ms. Durkin asked for volunteers to help ------- with the program.",
        hint=VIETNAMESE,
    )
    # Part 6: blanks live inside the passage, question has no stem
    g131 = QuestionGroup(
        exam_part_id=part6.id,
        group_type=QuestionGroupType.TEXT_COMPLETION,
        instruction="Questions 131-132 refer to the following advertisement.",
        question_from=131,
        question_to=132,
        allow_shuffle=False,
    )
    p131 = Passage(
        question_group_id=g131.id,
        content="<p>Try our classes. {{131}} You are charged after {{132}} 30 days.</p>",
    )
    q131 = Question(
        question_group_id=g131.id, exam_version_id=version.id, question_number=131
    )
    q132 = Question(
        question_group_id=g131.id,
        exam_version_id=version.id,
        question_number=132,
        order_index=1,
    )
    # Part 7: triple passage with an image
    g147 = QuestionGroup(
        exam_part_id=part7.id,
        group_type=QuestionGroupType.TRIPLE_PASSAGE,
        instruction="Questions 147-147 refer to the following e-mails and form.",
        question_from=147,
        question_to=147,
    )
    passages = [
        Passage(question_group_id=g147.id, order_index=0, title="E-mail", content="A"),
        Passage(question_group_id=g147.id, order_index=1, title="E-mail", content="B"),
        Passage(
            question_group_id=g147.id,
            order_index=2,
            passage_type=PassageType.IMAGE,
            title="Form",
            image_path="media/exam/form-147.png",
        ),
    ]
    q147 = Question(
        question_group_id=g147.id,
        exam_version_id=version.id,
        question_number=147,
        stem="What is the purpose of the first e-mail?",
        allow_shuffle_options=False,
    )
    session.add_all([g101, g131, g147, p131, *passages, q101, q131, q132, q147])
    for q in (q101, q131, q132, q147):
        session.add_all(_options(q, correct="B"))
    version.total_questions = 4
    session.commit()
    session.refresh(version)
    return version


def test_exam_tree_supports_part_5_6_7(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    version = build_exam(session, exam_ids)
    session.expire_all()

    parts = session.exec(
        select(ExamPart)
        .where(ExamPart.exam_version_id == version.id)
        .order_by(col(ExamPart.order_index))
    ).all()
    assert [p.part_number for p in parts] == [5, 6, 7]

    group_types = [g.group_type for p in parts for g in p.groups]
    assert group_types == [
        QuestionGroupType.STANDALONE,
        QuestionGroupType.TEXT_COMPLETION,
        QuestionGroupType.TRIPLE_PASSAGE,
    ]
    triple = parts[2].groups[0]
    assert len(triple.passages) == 3
    assert {p.passage_type for p in triple.passages} == {
        PassageType.TEXT,
        PassageType.IMAGE,
    }
    assert parts[0].groups[0].passages == []
    for p in parts:
        for g in p.groups:
            for q in g.questions:
                assert len(q.options) == 4
                assert sum(o.is_correct for o in q.options) == 1


def test_unicode_and_timezone_round_trip(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    open_at = datetime(2026, 12, 25, 8, 0, tzinfo=timezone(timedelta(hours=7)))
    exam = Exam(
        title="Đề thi giữa kỳ — Tiếng Việt",
        description=VIETNAMESE,
        open_at=open_at,
        close_at=open_at + timedelta(hours=2),
    )
    exam_ids.append(exam.id)
    session.add(exam)
    session.commit()
    session.expire_all()

    loaded = session.get(Exam, exam.id)
    assert loaded is not None
    assert loaded.title == "Đề thi giữa kỳ — Tiếng Việt"
    assert loaded.description == VIETNAMESE
    assert loaded.open_at == open_at
    assert loaded.open_at is not None and loaded.open_at.utcoffset() is not None


def test_template_user_full_name_keeps_vietnamese(session: Session) -> None:
    """The template's VARCHAR columns rely on the UTF-8 database collation."""
    user = create_random_user(session)
    user.full_name = "Nguyễn Thị Ánh Tuyết"
    session.add(user)
    session.commit()
    session.expire_all()
    loaded = session.get(User, user.id)
    assert loaded is not None and loaded.full_name == "Nguyễn Thị Ánh Tuyết"
    session.delete(loaded)
    session.commit()


def test_only_one_correct_option_per_question(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    version = build_exam(session, exam_ids)
    option_a = session.exec(
        select(QuestionOption)
        .join(Question)
        .where(Question.exam_version_id == version.id, Question.question_number == 101)
        .where(QuestionOption.label == "A")
    ).one()
    option_a.is_correct = True
    session.add(option_a)
    with pytest.raises(IntegrityError):
        session.commit()


def test_question_number_unique_inside_version(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    version = build_exam(session, exam_ids)
    group = session.exec(
        select(QuestionGroup)
        .join(ExamPart)
        .where(ExamPart.exam_version_id == version.id, ExamPart.part_number == 5)
    ).one()
    session.add(
        Question(
            question_group_id=group.id,
            exam_version_id=version.id,
            question_number=101,
            order_index=1,
        )
    )
    with pytest.raises(IntegrityError):
        session.commit()


def test_only_reading_parts_allowed(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    version = build_exam(session, exam_ids)
    session.add(ExamPart(exam_version_id=version.id, part_number=4))
    with pytest.raises(IntegrityError):
        session.commit()


def test_only_one_published_version_per_exam(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    version = build_exam(session, exam_ids)
    version.status = ExamVersionStatus.PUBLISHED
    session.add(version)
    session.commit()

    second = ExamVersion(
        exam_id=version.exam_id,
        version_no=2,
        based_on_version_id=version.id,
        status=ExamVersionStatus.PUBLISHED,
    )
    session.add(second)
    with pytest.raises(IntegrityError):
        session.commit()


def _start_attempt(
    session: Session, version: ExamVersion, student: User, attempt_no: int = 1
) -> ExamAttempt:
    now = datetime.now(UTC)
    attempt = ExamAttempt(
        exam_id=version.exam_id,
        exam_version_id=version.id,
        user_id=student.id,
        attempt_no=attempt_no,
        started_at=now,
        deadline_at=now + timedelta(minutes=75),
        total_questions=version.total_questions,
    )
    session.add(attempt)
    session.commit()
    session.refresh(attempt)
    return attempt


def test_only_one_in_progress_attempt_but_retakes_allowed(
    session: Session, exam_ids: list[uuid.UUID], student: User
) -> None:
    version = build_exam(session, exam_ids)
    first = _start_attempt(session, version, student, attempt_no=1)

    # A second unfinished attempt is rejected
    with pytest.raises(IntegrityError):
        _start_attempt(session, version, student, attempt_no=2)
    session.rollback()

    # After submitting, a retake is allowed
    first = session.get(ExamAttempt, first.id)  # type: ignore[assignment]
    first.status = AttemptStatus.SUBMITTED
    first.submit_reason = SubmitReason.USER
    first.submitted_at = datetime.now(UTC)
    session.add(first)
    session.commit()
    retake = _start_attempt(session, version, student, attempt_no=2)
    assert retake.status == AttemptStatus.IN_PROGRESS


def test_deadline_must_be_after_start(
    session: Session, exam_ids: list[uuid.UUID], student: User
) -> None:
    version = build_exam(session, exam_ids)
    now = datetime.now(UTC)
    session.add(
        ExamAttempt(
            exam_id=version.exam_id,
            exam_version_id=version.id,
            user_id=student.id,
            attempt_no=1,
            started_at=now,
            deadline_at=now,
        )
    )
    with pytest.raises(IntegrityError):
        session.commit()


def test_graded_attempt_is_protected(
    session: Session, exam_ids: list[uuid.UUID], student: User
) -> None:
    """A finished attempt keeps its result and blocks deleting its exam."""
    version = build_exam(session, exam_ids)
    attempt = _start_attempt(session, version, student)
    question = session.exec(
        select(Question).where(
            Question.exam_version_id == version.id, Question.question_number == 101
        )
    ).one()
    correct = next(o for o in question.options if o.is_correct)
    session.add(
        AttemptAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_option_id=correct.id,
            correct_option_id=correct.id,
            is_correct=True,
            answered_at=datetime.now(UTC),
        )
    )
    attempt.status = AttemptStatus.SUBMITTED
    attempt.correct_count, attempt.wrong_count, attempt.skipped_count = 1, 0, 3
    session.add(attempt)
    session.commit()

    # Deleting the exam (and its content) is refused by NO ACTION foreign keys
    with pytest.raises(IntegrityError):
        session.exec(delete(Exam).where(col(Exam.id) == version.exam_id))
        session.commit()
    session.rollback()

    session.expire_all()
    kept = session.get(ExamAttempt, attempt.id)
    assert kept is not None and kept.correct_count == 1
    assert kept.answers[0].correct_option_id == correct.id


def test_exam_without_attempts_deletes_whole_tree(
    session: Session, exam_ids: list[uuid.UUID]
) -> None:
    """DB-level cascade (not ORM) removes every version and its content."""
    version = build_exam(session, exam_ids)
    session.add(
        ExamVersion(
            exam_id=version.exam_id, version_no=2, based_on_version_id=version.id
        )
    )
    session.commit()

    exam_id, version_id = version.exam_id, version.id
    session.exec(delete(Exam).where(col(Exam.id) == exam_id))
    session.commit()
    session.expunge_all()

    assert (
        session.exec(select(ExamVersion).where(ExamVersion.exam_id == exam_id)).all()
        == []
    )
    assert (
        session.exec(
            select(Question).where(Question.exam_version_id == version_id)
        ).all()
        == []
    )
    assert session.exec(select(Exam).where(Exam.id == exam_id)).first() is None
    assert (
        session.exec(
            select(QuestionOption)
            .join(Question)
            .where(Question.exam_version_id == version_id)
        ).all()
        == []
    )
