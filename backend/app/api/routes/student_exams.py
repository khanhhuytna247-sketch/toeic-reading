import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser, SessionDep
from app.models import User
from app.toeic import student_service as service
from app.toeic.student_schemas import (
    AnswersSave,
    AnswersSaveResult,
    AttemptPaper,
    AttemptResult,
    AttemptReview,
    AttemptsPublic,
    StudentExamsPublic,
)


def get_current_student(current_user: CurrentUser) -> User:
    """Exams are taken by student accounts; lecturer (superuser) accounts use
    the /exams API, so their tries never mix with the statistics."""
    if current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="Tài khoản giảng viên không làm bài thi"
        )
    return current_user


CurrentStudent = Annotated[User, Depends(get_current_student)]

router = APIRouter(
    prefix="/student",
    tags=["student"],
    dependencies=[Depends(get_current_student)],
)

ERRORS: dict[int | str, dict[str, Any]] = {
    404: {"description": "Not found, or not this student's"},
    409: {"description": "Not allowed in the current state (see detail.code)"},
}


@router.get("/exams", response_model=StudentExamsPublic)
def read_student_exams(session: SessionDep, student: CurrentStudent) -> Any:
    """
    Published exams the student can see: open, upcoming, and closed ones the
    student has taken. Includes the student's own attempt status.
    """
    data, now = service.list_exams_for_student(session, student)
    return StudentExamsPublic(data=data, count=len(data), server_time=now)


@router.post(
    "/exams/{exam_id}/attempts",
    response_model=AttemptPaper,
    status_code=status.HTTP_201_CREATED,
    responses=ERRORS,
)
def start_attempt(
    session: SessionDep, student: CurrentStudent, exam_id: uuid.UUID
) -> Any:
    """
    Start an attempt. The deadline is set by the server:
    MIN(start + duration, exam close time). Returns the paper without answers.
    """
    attempt = service.start_attempt(session, student, exam_id)
    return service.build_paper(session, attempt)


@router.get("/attempts", response_model=AttemptsPublic)
def read_attempts(
    session: SessionDep, student: CurrentStudent, exam_id: uuid.UUID | None = None
) -> Any:
    """
    The student's own attempts (newest first), optionally for one exam.
    """
    data = service.list_attempts(session, student, exam_id)
    return AttemptsPublic(data=data, count=len(data))


@router.get("/attempts/{attempt_id}", response_model=AttemptPaper, responses=ERRORS)
def read_attempt(
    session: SessionDep, student: CurrentStudent, attempt_id: uuid.UUID
) -> Any:
    """
    Paper and saved answers of an attempt (to resume after leaving the app).
    An attempt past its deadline is submitted automatically first.
    """
    attempt = service.get_owned_attempt(session, student, attempt_id)
    service.finalize_if_expired(session, attempt)
    return service.build_paper(session, attempt)


@router.put(
    "/attempts/{attempt_id}/answers",
    response_model=AnswersSaveResult,
    responses={
        **ERRORS,
        422: {"description": "Question or option not in this attempt"},
    },
)
def save_answers(
    session: SessionDep,
    student: CurrentStudent,
    attempt_id: uuid.UUID,
    body: AnswersSave,
) -> Any:
    """
    Choose, change (send another option) or clear (option_id null) answers.
    Safe to retry: the same request gives the same state, and a request with a
    client_seq lower than the stored one is ignored.
    """
    return service.save_answers(session, student, attempt_id, body.answers)


@router.post(
    "/attempts/{attempt_id}/submit", response_model=AttemptResult, responses=ERRORS
)
def submit_attempt(
    session: SessionDep, student: CurrentStudent, attempt_id: uuid.UUID
) -> Any:
    """
    Submit and grade on the server. Idempotent: submitting again returns the
    result that was already recorded.
    """
    attempt = service.submit_attempt(session, student, attempt_id)
    return service.attempt_result(session, attempt)


@router.get(
    "/attempts/{attempt_id}/result", response_model=AttemptReview, responses=ERRORS
)
def read_attempt_result(
    session: SessionDep, student: CurrentStudent, attempt_id: uuid.UUID
) -> Any:
    """
    Result with correct / wrong / skipped questions, correct answers and
    explanations. Only after the attempt is submitted.
    """
    attempt = service.get_owned_attempt(session, student, attempt_id)
    service.finalize_if_expired(session, attempt)
    return service.attempt_review(session, attempt)
