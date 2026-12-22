"""Student exam flow: list, start, answer, submit (manual / automatic), result.

Time rules: the server clock is the only authority.

- deadline_at, stored when the attempt starts:
      MIN(started_at + exam.duration_minutes, exam.close_at)
- effective end, evaluated on every request:
      MIN(deadline_at, exam.close_at as it is now)
  so an exam that is closed (or whose close time is moved earlier) while a
  student is working ends the attempt as well.
- An attempt past its effective end is finalized (graded and locked) by the
  first request that touches it: any student call on it, the student's exam
  list, the lecturer's analytics / close action, or the finalize_expired
  script that can be scheduled. Nothing runs exactly at the deadline, so:
      submitted_at = effective end (when the attempt legally ended)
      finalized_at = when the backend actually graded it
  Answers can never be saved after the effective end, so grading later gives
  the same result as grading at the deadline.

Concurrency: every write on an attempt starts with
    UPDATE exam_attempt SET status = status WHERE id = :id AND status = 'IN_PROGRESS'
which takes the row lock on SQL Server until commit. Saving answers and
submitting are therefore serialized, and once an attempt is SUBMITTED no
request can change it again (submit is idempotent).
"""

import json
import random
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import QueryableAttribute, selectinload
from sqlmodel import Session, col, func, select

from app.models import (
    AttemptAnswer,
    AttemptStatus,
    Exam,
    ExamAttempt,
    ExamPart,
    ExamStatus,
    ExamVersion,
    ExamVersionStatus,
    Question,
    QuestionGroup,
    QuestionOption,
    SubmitReason,
    User,
)
from app.toeic.service import image_url
from app.toeic.student_schemas import (
    AnswerIn,
    AnswerResult,
    AnswersSaveResult,
    AnswerState,
    AttemptPaper,
    AttemptResult,
    AttemptReview,
    ExamAvailability,
    GroupPaper,
    GroupReview,
    OptionPaper,
    OptionReview,
    PartPaper,
    PartReview,
    PassagePaper,
    QuestionPaper,
    QuestionReview,
    StudentExamPublic,
    StudentLastResult,
)

_rng = random.SystemRandom()


class StudentExamError(HTTPException):
    """HTTP error with a machine readable code for the mobile app."""

    def __init__(
        self, status_code: int, code: str, message: str, **extra: object
    ) -> None:
        super().__init__(
            status_code=status_code,
            detail={"code": code, "message": message, **extra},
        )


# ------------------------------------------------------------------ helpers


def utcnow() -> datetime:
    return datetime.now(UTC)


def as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def accuracy(correct: int | None, total: int) -> float | None:
    if correct is None:
        return None
    return round(correct * 100 / total, 1) if total else 0.0


def published_version(session: Session, exam_id: uuid.UUID) -> ExamVersion | None:
    return session.exec(
        select(ExamVersion).where(
            ExamVersion.exam_id == exam_id,
            ExamVersion.status == ExamVersionStatus.PUBLISHED,
        )
    ).first()


def availability(exam: Exam, now: datetime) -> ExamAvailability:
    if exam.status != ExamStatus.PUBLISHED:
        return ExamAvailability.CLOSED
    if exam.close_at is not None and now >= as_utc(exam.close_at):
        return ExamAvailability.CLOSED
    if exam.open_at is not None and now < as_utc(exam.open_at):
        return ExamAvailability.UPCOMING
    return ExamAvailability.OPEN


def effective_end(
    attempt: ExamAttempt, exam: Exam, now: datetime
) -> tuple[datetime, SubmitReason]:
    """When this attempt ends and why, as of now."""
    end, reason = as_utc(attempt.deadline_at), SubmitReason.TIME_UP
    if exam.close_at is not None and as_utc(exam.close_at) <= end:
        end, reason = as_utc(exam.close_at), SubmitReason.EXAM_CLOSED
    if exam.status != ExamStatus.PUBLISHED and now < end:
        # Closed by the lecturer without a close time (older data): ends now
        end, reason = now, SubmitReason.EXAM_CLOSED
    return max(end, as_utc(attempt.started_at)), reason


def _lock_in_progress(session: Session, attempt_id: uuid.UUID) -> bool:
    """Row-lock the attempt if it is still in progress (see module doc)."""
    result = session.exec(
        update(ExamAttempt)
        .where(
            col(ExamAttempt.id) == attempt_id,
            col(ExamAttempt.status) == AttemptStatus.IN_PROGRESS,
        )
        .values(status=AttemptStatus.IN_PROGRESS)
    )
    return bool(result.rowcount == 1)


def _get_exam(session: Session, exam_id: uuid.UUID) -> Exam:
    exam = session.get(Exam, exam_id)
    if exam is None:  # pragma: no cover - FK guarantees it
        raise StudentExamError(404, "EXAM_NOT_FOUND", "Không tìm thấy đề thi")
    return exam


def get_owned_attempt(
    session: Session, user: User, attempt_id: uuid.UUID
) -> ExamAttempt:
    """404 for a missing attempt and for another student's attempt alike."""
    attempt = session.get(ExamAttempt, attempt_id)
    if attempt is None or attempt.user_id != user.id:
        raise StudentExamError(404, "ATTEMPT_NOT_FOUND", "Không tìm thấy lượt thi")
    return attempt


# ------------------------------------------------------------------ grading


def _grade(
    session: Session,
    attempt: ExamAttempt,
    *,
    reason: SubmitReason,
    ended_at: datetime,
    now: datetime,
) -> None:
    """Grade against the correct options stored in the database (never the
    client) and lock the attempt. Caller holds the row lock and commits."""
    question_ids = session.exec(
        select(Question.id).where(Question.exam_version_id == attempt.exam_version_id)
    ).all()
    correct_by_question: dict[uuid.UUID, uuid.UUID] = dict(
        session.exec(
            select(QuestionOption.question_id, QuestionOption.id)
            .join(Question, col(Question.id) == col(QuestionOption.question_id))
            .where(
                Question.exam_version_id == attempt.exam_version_id,
                col(QuestionOption.is_correct) == True,  # noqa: E712
            )
        ).all()
    )
    answers = {
        a.question_id: a
        for a in session.exec(
            select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)
        ).all()
    }
    correct = wrong = skipped = 0
    for question_id in question_ids:
        answer = answers.get(question_id) or AttemptAnswer(
            attempt_id=attempt.id, question_id=question_id
        )
        answer.correct_option_id = correct_by_question.get(question_id)
        if answer.selected_option_id is None:
            answer.is_correct = None
            skipped += 1
        elif answer.selected_option_id == answer.correct_option_id:
            answer.is_correct = True
            correct += 1
        else:
            answer.is_correct = False
            wrong += 1
        session.add(answer)
    attempt.status = AttemptStatus.SUBMITTED
    attempt.submit_reason = reason
    attempt.submitted_at = ended_at
    attempt.finalized_at = now
    attempt.total_questions = len(question_ids)
    attempt.correct_count, attempt.wrong_count = correct, wrong
    attempt.skipped_count = skipped
    session.add(attempt)


def finalize_if_expired(session: Session, attempt: ExamAttempt) -> bool:
    """Auto-submit an expired in-progress attempt. Returns True if it is (now)
    submitted. Commits on its own."""
    if attempt.status != AttemptStatus.IN_PROGRESS:
        return True
    exam = _get_exam(session, attempt.exam_id)
    if utcnow() < effective_end(attempt, exam, utcnow())[0]:
        return False
    if not _lock_in_progress(session, attempt.id):
        session.rollback()  # another request finalized it meanwhile
        session.refresh(attempt)
        return True
    session.refresh(attempt)
    session.refresh(exam)
    now = utcnow()
    end, reason = effective_end(attempt, exam, now)
    if now < end:  # close time moved later meanwhile
        session.rollback()
        return False
    _grade(session, attempt, reason=reason, ended_at=end, now=now)
    session.commit()
    session.refresh(attempt)
    return True


def finalize_expired(
    session: Session,
    *,
    user_id: uuid.UUID | None = None,
    exam_id: uuid.UUID | None = None,
) -> int:
    """Auto-submit every expired in-progress attempt (optionally filtered)."""
    query = select(ExamAttempt).where(ExamAttempt.status == AttemptStatus.IN_PROGRESS)
    if user_id is not None:
        query = query.where(ExamAttempt.user_id == user_id)
    if exam_id is not None:
        query = query.where(ExamAttempt.exam_id == exam_id)
    count = 0
    for attempt in session.exec(query).all():
        if finalize_if_expired(session, attempt):
            count += 1
    return count


# ------------------------------------------------------------------ paper


def _rel(attribute: object) -> QueryableAttribute[Any]:
    """A relationship attribute for loader options (SQLModel types it as the
    related list, SQLAlchemy needs the instrumented attribute)."""
    assert isinstance(attribute, QueryableAttribute)
    return attribute


def _load_parts(session: Session, version_id: uuid.UUID) -> list[ExamPart]:
    """Whole content tree of a version in a few queries (no N+1)."""
    groups = _rel(ExamPart.groups)
    return list(
        session.exec(
            select(ExamPart)
            .where(ExamPart.exam_version_id == version_id)
            .order_by(col(ExamPart.order_index))
            .options(
                selectinload(groups).selectinload(_rel(QuestionGroup.passages)),
                selectinload(groups)
                .selectinload(_rel(QuestionGroup.questions))
                .selectinload(_rel(Question.options)),
            )
        ).all()
    )


def build_layout(exam: Exam, parts: list[ExamPart]) -> dict[str, Any]:
    """Order of groups and options for one attempt.

    Groups move inside their part when the exam and the group allow it (groups
    that forbid it keep their position); questions inside a group keep their
    order (Part 6/7 refer to them). Options move when the exam and the
    question allow it.
    """
    groups: dict[str, list[str]] = {}
    options: dict[str, list[str]] = {}
    for part in parts:
        ordered = sorted(part.groups, key=lambda g: g.order_index)
        movable = [
            i
            for i, g in enumerate(ordered)
            if exam.shuffle_questions and g.allow_shuffle
        ]
        moved = [ordered[i] for i in movable]
        _rng.shuffle(moved)
        for slot, group in zip(movable, moved, strict=True):
            ordered[slot] = group
        groups[str(part.id)] = [str(g.id) for g in ordered]
        for group in ordered:
            for question in group.questions:
                opts = sorted(question.options, key=lambda o: o.order_index)
                if exam.shuffle_options and question.allow_shuffle_options:
                    _rng.shuffle(opts)
                options[str(question.id)] = [str(o.id) for o in opts]
    return {"groups": groups, "options": options}


def _ordered(
    parts: list[ExamPart], layout_json: str | None
) -> list[tuple[ExamPart, list[tuple[QuestionGroup, list[Question]]]]]:
    """Apply the attempt's stored layout; fall back to document order."""
    layout = json.loads(layout_json) if layout_json else {}
    group_order: dict[str, list[str]] = layout.get("groups", {})
    result = []
    for part in parts:
        rank = {gid: i for i, gid in enumerate(group_order.get(str(part.id), []))}
        groups = sorted(
            part.groups, key=lambda g: (rank.get(str(g.id), len(rank)), g.order_index)
        )
        result.append(
            (
                part,
                [(g, sorted(g.questions, key=lambda q: q.order_index)) for g in groups],
            )
        )
    return result


def _ordered_options(
    question: Question, layout_json: str | None
) -> list[QuestionOption]:
    layout = json.loads(layout_json) if layout_json else {}
    order: list[str] = layout.get("options", {}).get(str(question.id), [])
    rank = {oid: i for i, oid in enumerate(order)}
    return sorted(
        question.options, key=lambda o: (rank.get(str(o.id), len(rank)), o.order_index)
    )


def _passages(group: QuestionGroup) -> list[PassagePaper]:
    return [
        PassagePaper.model_validate(p, update={"image_url": image_url(p.image_id)})
        for p in sorted(group.passages, key=lambda p: p.order_index)
    ]


def _current_answers(session: Session, attempt_id: uuid.UUID) -> list[AnswerState]:
    rows = session.exec(
        select(AttemptAnswer).where(
            AttemptAnswer.attempt_id == attempt_id,
            col(AttemptAnswer.selected_option_id).is_not(None),
        )
    ).all()
    return [
        AnswerState(question_id=a.question_id, option_id=a.selected_option_id)
        for a in rows
        if a.selected_option_id is not None
    ]


def _state(
    attempt: ExamAttempt, exam: Exam, answered: int, now: datetime
) -> dict[str, Any]:
    end, _ = effective_end(attempt, exam, now)
    if attempt.status == AttemptStatus.SUBMITTED and attempt.submitted_at:
        end = min(end, as_utc(attempt.submitted_at))
    remaining = (
        max(0, int((end - now).total_seconds()))
        if attempt.status == AttemptStatus.IN_PROGRESS
        else 0
    )
    return {
        "id": attempt.id,
        "exam_id": attempt.exam_id,
        "exam_title": exam.title,
        "attempt_no": attempt.attempt_no,
        "status": attempt.status,
        "started_at": as_utc(attempt.started_at),
        "deadline_at": end,
        "server_time": now,
        "remaining_seconds": remaining,
        "submitted_at": attempt.submitted_at,
        "submit_reason": attempt.submit_reason,
        "total_questions": attempt.total_questions,
        "answered_count": answered,
    }


def build_paper(session: Session, attempt: ExamAttempt) -> AttemptPaper:
    exam = _get_exam(session, attempt.exam_id)
    parts = _load_parts(session, attempt.exam_version_id)
    answers = _current_answers(session, attempt.id)
    paper_parts = [
        PartPaper(
            part_number=part.part_number,
            directions=part.directions,
            groups=[
                GroupPaper(
                    id=group.id,
                    group_type=group.group_type,
                    instruction=group.instruction,
                    passages=_passages(group),
                    questions=[
                        QuestionPaper(
                            id=q.id,
                            question_number=q.question_number,
                            stem=q.stem,
                            options=[
                                OptionPaper(id=o.id, content=o.content)
                                for o in _ordered_options(q, attempt.layout_json)
                            ],
                        )
                        for q in questions
                    ],
                )
                for group, questions in groups
            ],
        )
        for part, groups in _ordered(parts, attempt.layout_json)
    ]
    return AttemptPaper(
        **_state(attempt, exam, len(answers), utcnow()),
        parts=paper_parts,
        answers=answers,
    )


# ------------------------------------------------------------------ list


def list_exams_for_student(
    session: Session, user: User
) -> tuple[list[StudentExamPublic], datetime]:
    finalize_expired(session, user_id=user.id)
    now = utcnow()
    exams = session.exec(
        select(Exam)
        .where(col(Exam.status).in_([ExamStatus.PUBLISHED, ExamStatus.CLOSED]))
        .order_by(col(Exam.open_at).desc(), col(Exam.created_at).desc())
    ).all()
    attempts_by_exam: dict[uuid.UUID, list[ExamAttempt]] = {}
    for a in session.exec(
        select(ExamAttempt)
        .where(ExamAttempt.user_id == user.id)
        .order_by(col(ExamAttempt.attempt_no))
    ).all():
        attempts_by_exam.setdefault(a.exam_id, []).append(a)
    data = []
    for exam in exams:
        version = published_version(session, exam.id)
        mine = attempts_by_exam.get(exam.id, [])
        state = availability(exam, now)
        # Drafts / archived are never listed; a closed exam only for students
        # who took it (to reach their results)
        if version is None or (state == ExamAvailability.CLOSED and not mine):
            continue
        submitted = [a for a in mine if a.status == AttemptStatus.SUBMITTED]
        in_progress = next(
            (a for a in mine if a.status == AttemptStatus.IN_PROGRESS), None
        )
        last = submitted[-1] if submitted else None
        data.append(
            StudentExamPublic(
                id=exam.id,
                title=exam.title,
                description=exam.description,
                duration_minutes=exam.duration_minutes,
                total_questions=version.total_questions,
                open_at=exam.open_at,
                close_at=exam.close_at,
                availability=state,
                can_start=state == ExamAvailability.OPEN and in_progress is None,
                attempt_count=len(mine),
                submitted_count=len(submitted),
                in_progress_attempt_id=in_progress.id if in_progress else None,
                last_result=StudentLastResult(
                    attempt_id=last.id,
                    submitted_at=last.submitted_at,
                    total_questions=last.total_questions,
                    correct_count=last.correct_count or 0,
                    accuracy_percent=accuracy(
                        last.correct_count or 0, last.total_questions
                    )
                    or 0.0,
                )
                if last
                else None,
            )
        )
    return data, now


def list_attempts(
    session: Session, user: User, exam_id: uuid.UUID | None
) -> list[AttemptResult]:
    finalize_expired(session, user_id=user.id, exam_id=exam_id)
    query = select(ExamAttempt).where(ExamAttempt.user_id == user.id)
    if exam_id is not None:
        query = query.where(ExamAttempt.exam_id == exam_id)
    attempts = session.exec(query.order_by(col(ExamAttempt.started_at).desc())).all()
    return [attempt_result(session, a) for a in attempts]


# ------------------------------------------------------------------ start


def start_attempt(session: Session, user: User, exam_id: uuid.UUID) -> ExamAttempt:
    exam = session.get(Exam, exam_id)
    version = published_version(session, exam_id) if exam else None
    if (
        exam is None
        or version is None
        or exam.status not in (ExamStatus.PUBLISHED, ExamStatus.CLOSED)
    ):
        # Drafts are not revealed: same answer as a missing exam
        raise StudentExamError(404, "EXAM_NOT_FOUND", "Không tìm thấy đề thi")
    finalize_expired(session, user_id=user.id, exam_id=exam_id)
    now = utcnow()
    state = availability(exam, now)
    if state == ExamAvailability.UPCOMING:
        raise StudentExamError(
            409, "EXAM_NOT_OPEN", "Đề thi chưa đến giờ mở", open_at=str(exam.open_at)
        )
    if state == ExamAvailability.CLOSED:
        raise StudentExamError(409, "EXAM_CLOSED", "Đề thi đã đóng")
    running = session.exec(
        select(ExamAttempt).where(
            ExamAttempt.user_id == user.id,
            ExamAttempt.exam_id == exam_id,
            ExamAttempt.status == AttemptStatus.IN_PROGRESS,
        )
    ).first()
    if running is not None:
        raise StudentExamError(
            409,
            "ATTEMPT_IN_PROGRESS",
            "Bạn đang có một lượt thi chưa nộp cho đề này",
            attempt_id=str(running.id),
        )
    last_no = session.exec(
        select(func.max(ExamAttempt.attempt_no)).where(
            ExamAttempt.user_id == user.id, ExamAttempt.exam_id == exam_id
        )
    ).one()
    deadline = now + timedelta(minutes=exam.duration_minutes)
    if exam.close_at is not None:
        deadline = min(deadline, as_utc(exam.close_at))
    parts = _load_parts(session, version.id)
    attempt = ExamAttempt(
        exam_id=exam.id,
        exam_version_id=version.id,
        user_id=user.id,
        attempt_no=(last_no or 0) + 1,
        status=AttemptStatus.IN_PROGRESS,
        started_at=now,
        deadline_at=deadline,
        total_questions=version.total_questions,
        layout_json=json.dumps(build_layout(exam, parts)),
    )
    if version.locked_at is None:
        # Content of this version is frozen from now on (edits make a new one)
        version.locked_at = now
        session.add(version)
    session.add(attempt)
    try:
        session.commit()
    except IntegrityError:
        # Concurrent start: the unique index allows one in-progress attempt;
        # return the one the other request created so the client can resume
        session.rollback()
        winner = session.exec(
            select(ExamAttempt.id).where(
                ExamAttempt.user_id == user.id,
                ExamAttempt.exam_id == exam_id,
                ExamAttempt.status == AttemptStatus.IN_PROGRESS,
            )
        ).first()
        extra = {"attempt_id": str(winner)} if winner is not None else {}
        raise StudentExamError(
            409,
            "ATTEMPT_IN_PROGRESS",
            "Bạn đang có một lượt thi chưa nộp cho đề này",
            **extra,
        )
    session.refresh(attempt)
    return attempt


# ------------------------------------------------------------------ answers


def save_answers(
    session: Session, user: User, attempt_id: uuid.UUID, items: list[AnswerIn]
) -> AnswersSaveResult:
    attempt = get_owned_attempt(session, user, attempt_id)
    if not _lock_in_progress(session, attempt.id):
        session.rollback()
        raise StudentExamError(409, "ATTEMPT_SUBMITTED", "Bài thi đã được nộp")
    session.refresh(attempt)
    exam = _get_exam(session, attempt.exam_id)
    session.refresh(exam)
    now = utcnow()
    end, reason = effective_end(attempt, exam, now)
    if now >= end:
        _grade(session, attempt, reason=reason, ended_at=end, now=now)
        session.commit()
        raise StudentExamError(
            409,
            "ATTEMPT_EXPIRED",
            "Đã hết thời gian làm bài, bài thi đã được nộp tự động",
            submit_reason=str(reason),
        )

    question_ids = [item.question_id for item in items]
    if len(set(question_ids)) != len(question_ids):
        session.rollback()
        raise StudentExamError(
            422, "DUPLICATE_QUESTION", "Mỗi câu hỏi chỉ được gửi một lần"
        )
    valid_questions = set(
        session.exec(
            select(Question.id).where(
                Question.exam_version_id == attempt.exam_version_id,
                col(Question.id).in_(question_ids),
            )
        ).all()
    )
    option_ids = [item.option_id for item in items if item.option_id is not None]
    option_owner: dict[uuid.UUID, uuid.UUID] = (
        dict(
            session.exec(
                select(QuestionOption.id, QuestionOption.question_id).where(
                    col(QuestionOption.id).in_(option_ids)
                )
            ).all()
        )
        if option_ids
        else {}
    )
    for item in items:
        if item.question_id not in valid_questions:
            session.rollback()
            raise StudentExamError(
                422,
                "INVALID_QUESTION",
                "Câu hỏi không thuộc bài thi này",
                question_id=str(item.question_id),
            )
        if (
            item.option_id is not None
            and option_owner.get(item.option_id) != item.question_id
        ):
            session.rollback()
            raise StudentExamError(
                422,
                "INVALID_OPTION",
                "Đáp án không thuộc câu hỏi này",
                question_id=str(item.question_id),
            )

    existing = {
        a.question_id: a
        for a in session.exec(
            select(AttemptAnswer).where(
                AttemptAnswer.attempt_id == attempt.id,
                col(AttemptAnswer.question_id).in_(question_ids),
            )
        ).all()
    }
    applied = ignored = 0
    for item in items:
        answer = existing.get(item.question_id)
        if (
            answer is not None
            and item.client_seq is not None
            and answer.client_seq is not None
            and item.client_seq <= answer.client_seq
        ):
            ignored += 1  # an older (retried) request: keep the newer choice
            continue
        if answer is None:
            answer = AttemptAnswer(attempt_id=attempt.id, question_id=item.question_id)
        answer.selected_option_id = item.option_id
        answer.answered_at = now
        if item.client_seq is not None:
            answer.client_seq = item.client_seq
        session.add(answer)
        applied += 1
    session.commit()
    session.refresh(attempt)
    answers = _current_answers(session, attempt.id)
    return AnswersSaveResult(
        **_state(attempt, exam, len(answers), utcnow()),
        applied=applied,
        ignored=ignored,
        answers=answers,
    )


# ------------------------------------------------------------------ submit


def submit_attempt(session: Session, user: User, attempt_id: uuid.UUID) -> ExamAttempt:
    """Idempotent: an attempt that is already submitted is returned as is."""
    attempt = get_owned_attempt(session, user, attempt_id)
    if attempt.status == AttemptStatus.SUBMITTED:
        return attempt
    if not _lock_in_progress(session, attempt.id):
        session.rollback()
        session.refresh(attempt)
        return attempt
    session.refresh(attempt)
    exam = _get_exam(session, attempt.exam_id)
    session.refresh(exam)
    now = utcnow()
    end, reason = effective_end(attempt, exam, now)
    if now >= end:
        # Arrived after the deadline: it is an automatic submit at the deadline
        _grade(session, attempt, reason=reason, ended_at=end, now=now)
    else:
        _grade(session, attempt, reason=SubmitReason.USER, ended_at=now, now=now)
    session.commit()
    session.refresh(attempt)
    return attempt


# ------------------------------------------------------------------ result


def attempt_result(session: Session, attempt: ExamAttempt) -> AttemptResult:
    exam = _get_exam(session, attempt.exam_id)
    submitted = attempt.status == AttemptStatus.SUBMITTED
    return AttemptResult(
        attempt_id=attempt.id,
        exam_id=attempt.exam_id,
        exam_title=exam.title,
        attempt_no=attempt.attempt_no,
        status=attempt.status,
        submit_reason=attempt.submit_reason,
        started_at=as_utc(attempt.started_at),
        deadline_at=as_utc(attempt.deadline_at),
        submitted_at=attempt.submitted_at,
        total_questions=attempt.total_questions,
        correct_count=attempt.correct_count if submitted else None,
        wrong_count=attempt.wrong_count if submitted else None,
        skipped_count=attempt.skipped_count if submitted else None,
        accuracy_percent=accuracy(attempt.correct_count, attempt.total_questions)
        if submitted
        else None,
    )


def attempt_review(session: Session, attempt: ExamAttempt) -> AttemptReview:
    """Full review with correct answers and hints: submitted attempts only."""
    if attempt.status != AttemptStatus.SUBMITTED:
        raise StudentExamError(
            409, "ATTEMPT_NOT_SUBMITTED", "Bài thi chưa nộp, chưa thể xem kết quả"
        )
    answers = {
        a.question_id: a
        for a in session.exec(
            select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)
        ).all()
    }
    parts = _load_parts(session, attempt.exam_version_id)
    review_parts = []
    for part, groups in _ordered(parts, attempt.layout_json):
        review_groups = []
        for group, questions in groups:
            review_questions = []
            for q in questions:
                answer = answers.get(q.id)
                selected = answer.selected_option_id if answer else None
                # Snapshot taken at grading time
                correct = answer.correct_option_id if answer else None
                result = (
                    AnswerResult.SKIPPED
                    if selected is None
                    else AnswerResult.CORRECT
                    if selected == correct
                    else AnswerResult.WRONG
                )
                review_questions.append(
                    QuestionReview(
                        id=q.id,
                        question_number=q.question_number,
                        stem=q.stem,
                        hint=q.hint,
                        result=result,
                        selected_option_id=selected,
                        correct_option_id=correct,
                        options=[
                            OptionReview(
                                id=o.id,
                                content=o.content,
                                is_correct=o.id == correct,
                                selected=o.id == selected,
                            )
                            for o in _ordered_options(q, attempt.layout_json)
                        ],
                    )
                )
            review_groups.append(
                GroupReview(
                    id=group.id,
                    group_type=group.group_type,
                    instruction=group.instruction,
                    passages=_passages(group),
                    questions=review_questions,
                )
            )
        review_parts.append(
            PartReview(
                part_number=part.part_number,
                directions=part.directions,
                groups=review_groups,
            )
        )
    return AttemptReview(
        **attempt_result(session, attempt).model_dump(), parts=review_parts
    )
