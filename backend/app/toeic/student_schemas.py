"""Response / request models of the student API.

Paper* models are sent while the attempt is running: they deliberately have no
is_correct, no original option label, no hint and no correct option id, so
nothing in the payload reveals an answer. Review* models are only built for a
submitted attempt.
"""

import uuid
from datetime import datetime
from enum import StrEnum

from sqlmodel import Field, SQLModel

from app.models import AttemptStatus, PassageType, QuestionGroupType, SubmitReason


class ExamAvailability(StrEnum):
    UPCOMING = "UPCOMING"  # published, open_at not reached yet
    OPEN = "OPEN"
    CLOSED = "CLOSED"  # close_at passed or closed by the lecturer


class AnswerResult(StrEnum):
    CORRECT = "CORRECT"
    WRONG = "WRONG"
    SKIPPED = "SKIPPED"


# ---------------------------------------------------------------- exam list


class StudentLastResult(SQLModel):
    attempt_id: uuid.UUID
    submitted_at: datetime | None
    total_questions: int
    correct_count: int
    accuracy_percent: float


class StudentExamPublic(SQLModel):
    id: uuid.UUID
    title: str
    description: str | None = None
    duration_minutes: int
    total_questions: int
    open_at: datetime | None = None
    close_at: datetime | None = None
    availability: ExamAvailability
    can_start: bool
    attempt_count: int
    submitted_count: int
    in_progress_attempt_id: uuid.UUID | None = None
    last_result: StudentLastResult | None = None


class StudentExamsPublic(SQLModel):
    data: list[StudentExamPublic]
    count: int
    server_time: datetime


# ---------------------------------------------------------------- exam paper


class OptionPaper(SQLModel):
    id: uuid.UUID
    content: str


class QuestionPaper(SQLModel):
    id: uuid.UUID
    question_number: int
    stem: str | None = None
    options: list[OptionPaper]


class PassagePaper(SQLModel):
    id: uuid.UUID
    title: str | None = None
    passage_type: PassageType
    content: str | None = None
    image_path: str | None = None
    # GET with the student's bearer token
    image_url: str | None = None


class GroupPaper(SQLModel):
    id: uuid.UUID
    group_type: QuestionGroupType
    instruction: str | None = None
    passages: list[PassagePaper]
    questions: list[QuestionPaper]


class PartPaper(SQLModel):
    part_number: int
    directions: str | None = None
    groups: list[GroupPaper]


class AnswerState(SQLModel):
    question_id: uuid.UUID
    option_id: uuid.UUID


class AttemptState(SQLModel):
    id: uuid.UUID
    exam_id: uuid.UUID
    exam_title: str
    attempt_no: int
    status: AttemptStatus
    started_at: datetime
    # Effective deadline: MIN(started_at + duration, exam.close_at), server side
    deadline_at: datetime
    server_time: datetime
    remaining_seconds: int
    submitted_at: datetime | None = None
    submit_reason: SubmitReason | None = None
    total_questions: int
    answered_count: int


class AttemptPaper(AttemptState):
    parts: list[PartPaper]
    answers: list[AnswerState]


# ---------------------------------------------------------------- answers


class AnswerIn(SQLModel):
    question_id: uuid.UUID
    # null clears the choice
    option_id: uuid.UUID | None = None
    # Increasing number per attempt on the client; an older retry is ignored.
    # Stored in a 32-bit INT column.
    client_seq: int | None = Field(default=None, ge=0, le=2_147_483_647)


class AnswersSave(SQLModel):
    answers: list[AnswerIn] = Field(min_length=1, max_length=200)


class AnswersSaveResult(AttemptState):
    applied: int
    ignored: int
    answers: list[AnswerState]


# ---------------------------------------------------------------- results


class AttemptResult(SQLModel):
    attempt_id: uuid.UUID
    exam_id: uuid.UUID
    exam_title: str
    attempt_no: int
    status: AttemptStatus
    submit_reason: SubmitReason | None = None
    started_at: datetime
    deadline_at: datetime
    submitted_at: datetime | None = None
    total_questions: int
    correct_count: int | None = None
    wrong_count: int | None = None
    skipped_count: int | None = None
    # correct_count / total_questions * 100 (no official TOEIC score conversion)
    accuracy_percent: float | None = None


class AttemptsPublic(SQLModel):
    data: list[AttemptResult]
    count: int


class OptionReview(SQLModel):
    id: uuid.UUID
    content: str
    is_correct: bool
    selected: bool


class QuestionReview(SQLModel):
    id: uuid.UUID
    question_number: int
    stem: str | None = None
    hint: str | None = None
    result: AnswerResult
    selected_option_id: uuid.UUID | None = None
    correct_option_id: uuid.UUID | None = None
    options: list[OptionReview]


class GroupReview(SQLModel):
    id: uuid.UUID
    group_type: QuestionGroupType
    instruction: str | None = None
    passages: list[PassagePaper]
    questions: list[QuestionReview]


class PartReview(SQLModel):
    part_number: int
    directions: str | None = None
    groups: list[GroupReview]


class AttemptReview(AttemptResult):
    parts: list[PartReview]
