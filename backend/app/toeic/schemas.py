import uuid
from datetime import datetime
from typing import Annotated

from pydantic import StringConstraints
from sqlmodel import Field, SQLModel

from app.models import ExamStatus, ExamVersionStatus


class ImportIssuePublic(SQLModel):
    line: int | None = None
    question: int | None = None
    message: str


class ExamImportResult(SQLModel):
    exam_id: uuid.UUID
    version_id: uuid.UUID
    title: str
    total_questions: int
    parts: list[int]
    warnings: list[ImportIssuePublic]
    # True when this preview had already been confirmed (no new exam created)
    already_imported: bool = False


# ---- DOCX import: step 1 preview, step 2 confirm


class PreviewOption(SQLModel):
    label: str
    content: str


class PreviewQuestion(SQLModel):
    question_number: int
    stem: str | None = None
    options: list[PreviewOption]
    answer: str | None = None
    hint: str | None = None
    shuffle_options: bool


class PreviewPassage(SQLModel):
    title: str | None = None
    content: str | None = None
    image_url: str | None = None


class PreviewGroup(SQLModel):
    group_type: str
    instruction: str | None = None
    allow_shuffle: bool
    question_from: int | None = None
    question_to: int | None = None
    passages: list[PreviewPassage]
    questions: list[PreviewQuestion]


class PreviewPart(SQLModel):
    part_number: int
    directions: str | None = None
    question_count: int
    groups: list[PreviewGroup]


class ImportPreview(SQLModel):
    preview_id: uuid.UUID
    # SHA-256 of the uploaded file: sent back with the confirmation
    checksum: str
    filename: str
    size_bytes: int
    expires_at: datetime
    title: str
    duration_minutes: int
    shuffle_questions: bool
    total_questions: int
    image_count: int
    parts: list[PreviewPart]
    warnings: list[ImportIssuePublic]


class ImportConfirm(SQLModel):
    preview_id: uuid.UUID
    checksum: Annotated[str, StringConstraints(pattern="^[0-9a-f]{64}$")]


class ExamSummaryPublic(SQLModel):
    id: uuid.UUID
    title: str
    status: ExamStatus
    duration_minutes: int
    total_questions: int
    version_no: int | None = None
    version_count: int
    attempt_count: int
    open_at: datetime | None = None
    close_at: datetime | None = None
    created_at: datetime | None = None


class ExamsPublic(SQLModel):
    data: list[ExamSummaryPublic]
    count: int


class OptionAdmin(SQLModel):
    id: uuid.UUID
    label: str
    content: str
    is_correct: bool


class QuestionAdmin(SQLModel):
    id: uuid.UUID
    question_number: int
    stem: str | None = None
    hint: str | None = None
    allow_shuffle_options: bool
    options: list[OptionAdmin]


class PassageAdmin(SQLModel):
    id: uuid.UUID
    title: str | None = None
    passage_type: str
    content: str | None = None
    image_path: str | None = None
    # GET it with the bearer token (see /images)
    image_url: str | None = None


class GroupAdmin(SQLModel):
    id: uuid.UUID
    group_type: str
    instruction: str | None = None
    allow_shuffle: bool
    passages: list[PassageAdmin]
    questions: list[QuestionAdmin]


class PartAdmin(SQLModel):
    id: uuid.UUID
    part_number: int
    directions: str | None = None
    groups: list[GroupAdmin]


class ExamDetail(SQLModel):
    id: uuid.UUID
    title: str
    description: str | None = None
    status: ExamStatus
    duration_minutes: int
    open_at: datetime | None = None
    close_at: datetime | None = None
    version_id: uuid.UUID
    version_no: int
    version_status: ExamVersionStatus
    version_locked: bool
    version_count: int
    source_filename: str | None = None
    total_questions: int
    parts: list[PartAdmin]


class OptionUpdate(SQLModel):
    label: str = Field(regex="^[ABCD]$")
    content: str = Field(min_length=1)


class QuestionUpdate(SQLModel):
    stem: str | None = Field(default=None, max_length=4000)
    hint: str | None = Field(default=None, max_length=4000)
    options: list[OptionUpdate] | None = None
    correct_label: str | None = Field(default=None, regex="^[ABCD]$")


class QuestionUpdateResult(SQLModel):
    question_id: uuid.UUID
    version_id: uuid.UUID
    version_no: int
    new_version_created: bool
    message: str


class ExamPublish(SQLModel):
    open_at: datetime | None = None
    close_at: datetime | None = None


class ExamUpdate(SQLModel):
    """Exam settings (not versioned: they are not part of the graded content).
    Send only the fields to change; null clears open_at / close_at."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    duration_minutes: int | None = Field(default=None, ge=1, le=300)
    open_at: datetime | None = None
    close_at: datetime | None = None


class PassageUpdate(SQLModel):
    title: str | None = Field(default=None, max_length=255)
    content: str | None = Field(default=None, max_length=20000)


class PassageUpdateResult(SQLModel):
    passage_id: uuid.UUID
    version_id: uuid.UUID
    version_no: int
    new_version_created: bool
    message: str


class TopWrongQuestion(SQLModel):
    question_number: int
    part_number: int
    stem: str | None = None
    wrong_count: int
    answered_count: int
    wrong_rate: float


class ExamAnalytics(SQLModel):
    exam_id: uuid.UUID
    title: str
    total_questions: int
    attempt_count: int
    submitted_count: int
    average_correct: float | None = None
    average_percent: float | None = None
    # Attempts of demo.student* accounts created by seed_demo_attempts (fake data)
    demo_attempt_count: int = 0
    top_wrong: list[TopWrongQuestion]
