import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import EmailStr
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Index,
    LargeBinary,
    String,
    Unicode,
    UnicodeText,
    UniqueConstraint,
    text,
)
from sqlalchemy.types import TypeEngine
from sqlmodel import Field, Relationship, SQLModel

# Deterministic constraint names: SQL Server needs the name to drop or alter a
# constraint, so names must not depend on what the database generates.
SQLModel.metadata.naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def get_datetime_utc() -> datetime:
    return datetime.now(UTC)


def sa_instance(column_type: TypeEngine[Any]) -> Any:
    """Pass a configured column type such as Unicode(255) (NVARCHAR(255) on
    SQL Server) as sa_type. SQLAlchemy accepts an instance; SQLModel's type
    hints only declare a class, so this keeps the type checkers accurate."""
    return column_type


# Shared properties
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on update, all are optional
class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    items: list[Item] = Relationship(back_populates="owner", cascade_delete=True)


# Properties to return via API, id is always required
class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


# Shared properties
class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Properties to receive on item creation
class ItemCreate(ItemBase):
    pass


# Properties to receive on item update
class ItemUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Database model, database table inferred from class name
class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="items")


# Properties to return via API, id is always required
class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int


# Generic message
class Message(SQLModel):
    message: str


# JSON payload containing access token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


# Contents of JWT token
class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


# ---------------------------------------------------------------------------
# TOEIC Reading examination
#
# Exam -> ExamVersion -> ExamPart -> QuestionGroup -> Passage / Question -> QuestionOption
# ExamAttempt -> AttemptAnswer (always bound to one immutable ExamVersion)
#
# Cascade rule for SQL Server (no multiple cascade paths): content tables
# cascade along one chain only (exam -> version -> part -> group -> ...);
# every foreign key from attempts to content uses NO ACTION, so an exam that
# already has attempts cannot be deleted and graded results are never lost.
# ---------------------------------------------------------------------------


class ExamStatus(StrEnum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    CLOSED = "CLOSED"
    ARCHIVED = "ARCHIVED"


class ExamVersionStatus(StrEnum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"


class QuestionGroupType(StrEnum):
    STANDALONE = "STANDALONE"  # Part 5: one question, no passage
    TEXT_COMPLETION = "TEXT_COMPLETION"  # Part 6: blanks inside the passage
    SINGLE_PASSAGE = "SINGLE_PASSAGE"  # Part 7
    DOUBLE_PASSAGE = "DOUBLE_PASSAGE"  # Part 7
    TRIPLE_PASSAGE = "TRIPLE_PASSAGE"  # Part 7


class PassageType(StrEnum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"


class AttemptStatus(StrEnum):
    IN_PROGRESS = "IN_PROGRESS"
    SUBMITTED = "SUBMITTED"


class SubmitReason(StrEnum):
    USER = "USER"  # student pressed submit
    TIME_UP = "TIME_UP"  # start + duration reached
    EXAM_CLOSED = "EXAM_CLOSED"  # exam close_at reached first


class Exam(SQLModel, table=True):
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="duration_positive"),
        CheckConstraint(
            "open_at IS NULL OR close_at IS NULL OR close_at > open_at",
            name="open_before_close",
        ),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(max_length=255, sa_type=sa_instance(Unicode(255)))
    description: str | None = Field(default=None, sa_type=UnicodeText)
    duration_minutes: int = Field(default=75)
    status: ExamStatus = Field(default=ExamStatus.DRAFT, index=True)
    open_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    close_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    # Master switches; each group / question can still forbid shuffling
    shuffle_questions: bool = True
    shuffle_options: bool = True
    created_by_id: uuid.UUID | None = Field(default=None, foreign_key="user.id")
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )

    versions: list[ExamVersion] = Relationship(
        back_populates="exam", cascade_delete=True
    )


class ExamVersion(SQLModel, table=True):
    """Immutable snapshot of an exam's content once students have used it.

    A version gets locked_at when its first attempt starts; from then on its
    content and correct answers are never edited in place. Editing creates a
    new version (based_on_version_id) and old attempts keep grading against
    their own version.
    """

    __tablename__ = "exam_version"
    __table_args__ = (
        UniqueConstraint("exam_id", "version_no"),
        # At most one published version per exam
        Index(
            "ux_exam_version_one_published",
            "exam_id",
            unique=True,
            mssql_where=text("status = 'PUBLISHED'"),
        ),
        CheckConstraint("version_no > 0", name="version_no_positive"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    exam_id: uuid.UUID = Field(
        foreign_key="exam.id", nullable=False, ondelete="CASCADE"
    )
    version_no: int
    status: ExamVersionStatus = Field(default=ExamVersionStatus.DRAFT)
    based_on_version_id: uuid.UUID | None = Field(
        default=None, foreign_key="exam_version.id"
    )
    source_filename: str | None = Field(
        default=None, max_length=255, sa_type=sa_instance(Unicode(255))
    )
    source_checksum: str | None = Field(default=None, max_length=64)
    total_questions: int = 0
    change_note: str | None = Field(
        default=None, max_length=500, sa_type=sa_instance(Unicode(500))
    )
    created_by_id: uuid.UUID | None = Field(default=None, foreign_key="user.id")
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    published_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    locked_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )

    exam: Exam | None = Relationship(back_populates="versions")
    parts: list[ExamPart] = Relationship(
        back_populates="exam_version", cascade_delete=True
    )


class ExamPart(SQLModel, table=True):
    __tablename__ = "exam_part"
    __table_args__ = (
        UniqueConstraint("exam_version_id", "part_number"),
        CheckConstraint("part_number IN (5, 6, 7)", name="reading_part"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    exam_version_id: uuid.UUID = Field(
        foreign_key="exam_version.id", nullable=False, ondelete="CASCADE"
    )
    part_number: int
    title: str | None = Field(
        default=None, max_length=255, sa_type=sa_instance(Unicode(255))
    )
    directions: str | None = Field(default=None, sa_type=UnicodeText)
    order_index: int = 0

    exam_version: ExamVersion | None = Relationship(back_populates="parts")
    groups: list[QuestionGroup] = Relationship(
        back_populates="exam_part", cascade_delete=True
    )


class QuestionGroup(SQLModel, table=True):
    """A set of questions sharing the same reading material.

    Part 5: one STANDALONE group per question (no passage).
    Part 6: one TEXT_COMPLETION group, one passage with blanks {{131}}...
    Part 7: SINGLE / DOUBLE / TRIPLE_PASSAGE group with 1-3 passages.
    Question shuffling moves whole groups inside a part.
    """

    __tablename__ = "question_group"
    __table_args__ = (
        UniqueConstraint("exam_part_id", "order_index"),
        CheckConstraint("question_to >= question_from", name="question_range"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    exam_part_id: uuid.UUID = Field(
        foreign_key="exam_part.id", nullable=False, ondelete="CASCADE"
    )
    group_type: QuestionGroupType
    # e.g. "Questions 131-134 refer to the following advertisement."
    instruction: str | None = Field(
        default=None, max_length=500, sa_type=sa_instance(Unicode(500))
    )
    question_from: int
    question_to: int
    order_index: int = 0
    allow_shuffle: bool = True

    exam_part: ExamPart | None = Relationship(back_populates="groups")
    passages: list[Passage] = Relationship(
        back_populates="question_group", cascade_delete=True
    )
    questions: list[Question] = Relationship(
        back_populates="question_group", cascade_delete=True
    )


class ExamImage(SQLModel, table=True):
    """An image extracted from an imported DOCX, stored in the database so it
    is saved / rolled back in the same transaction as the exam. Rows are
    shared by the versions of an exam (a cloned passage keeps the image_id)
    and served by GET /api/v1/images/{id}."""

    __tablename__ = "exam_image"
    __table_args__ = (
        Index("ix_exam_image_sha256", "sha256"),
        CheckConstraint("size_bytes > 0", name="size_positive"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    sha256: str = Field(max_length=64)
    content_type: str = Field(max_length=50)
    size_bytes: int
    data: bytes = Field(sa_type=LargeBinary)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )


class Passage(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint("question_group_id", "order_index"),
        CheckConstraint(
            "content IS NOT NULL OR image_path IS NOT NULL OR image_id IS NOT NULL",
            name="has_content",
        ),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    question_group_id: uuid.UUID = Field(
        foreign_key="question_group.id", nullable=False, ondelete="CASCADE"
    )
    order_index: int = 0
    passage_type: PassageType = Field(default=PassageType.TEXT)
    # e.g. "E-mail", "Advertisement", "Invoice"
    title: str | None = Field(
        default=None, max_length=255, sa_type=sa_instance(Unicode(255))
    )
    # Sanitized HTML; Part 6 blanks are written as {{131}}
    content: str | None = Field(default=None, sa_type=UnicodeText)
    # Legacy free-text reference (before images were extracted from the DOCX)
    image_path: str | None = Field(
        default=None, max_length=500, sa_type=sa_instance(Unicode(500))
    )
    # Image extracted from the DOCX. NO ACTION: images are shared by versions
    image_id: uuid.UUID | None = Field(
        default=None, foreign_key="exam_image.id", index=True
    )

    question_group: QuestionGroup | None = Relationship(back_populates="passages")


class Question(SQLModel, table=True):
    __table_args__ = (
        # Question numbers (101-200 in a full test) are unique inside a version
        UniqueConstraint("exam_version_id", "question_number"),
        UniqueConstraint("question_group_id", "order_index"),
        CheckConstraint("question_number > 0", name="number_positive"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    question_group_id: uuid.UUID = Field(
        foreign_key="question_group.id", nullable=False, ondelete="CASCADE"
    )
    # Denormalized for the unique numbering and for statistics.
    # NO ACTION: rows are removed through the question_group cascade.
    exam_version_id: uuid.UUID = Field(foreign_key="exam_version.id", nullable=False)
    question_number: int
    order_index: int = 0
    # Empty for Part 6 (the blank is inside the passage)
    stem: str | None = Field(default=None, sa_type=UnicodeText)
    # Shown to students only after submitting
    hint: str | None = Field(default=None, sa_type=UnicodeText)
    allow_shuffle_options: bool = True

    question_group: QuestionGroup | None = Relationship(back_populates="questions")
    options: list[QuestionOption] = Relationship(
        back_populates="question", cascade_delete=True
    )


class QuestionOption(SQLModel, table=True):
    __tablename__ = "question_option"
    __table_args__ = (
        UniqueConstraint("question_id", "label"),
        # Exactly one correct option per question (at most one enforced here,
        # "at least one" is checked by the importer)
        Index(
            "ux_question_option_one_correct",
            "question_id",
            unique=True,
            mssql_where=text("is_correct = 1"),
        ),
        CheckConstraint("label IN ('A', 'B', 'C', 'D')", name="label_abcd"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    question_id: uuid.UUID = Field(
        foreign_key="question.id", nullable=False, ondelete="CASCADE"
    )
    # Original label from the DOCX; grading uses the option id, never the label
    label: str = Field(max_length=1, sa_type=sa_instance(String(1)))
    content: str = Field(sa_type=UnicodeText)
    is_correct: bool = False
    order_index: int = 0

    question: Question | None = Relationship(back_populates="options")


class ExamAttempt(SQLModel, table=True):
    """One try of one student on one exam version (retakes allowed).

    deadline_at = MIN(started_at + duration, exam.close_at), decided by the
    backend; the mobile clock is only a display.

    submitted_at is the moment the attempt legally ended (the student's submit,
    or the deadline / exam close for an automatic submit); finalized_at is when
    the backend actually graded it, which can be later because expired
    attempts are finalized on the next request or by the finalize script.
    """

    __tablename__ = "exam_attempt"
    __table_args__ = (
        UniqueConstraint("user_id", "exam_id", "attempt_no"),
        # Only one unfinished attempt per student and exam
        Index(
            "ux_exam_attempt_one_in_progress",
            "user_id",
            "exam_id",
            unique=True,
            mssql_where=text("status = 'IN_PROGRESS'"),
        ),
        Index("ix_exam_attempt_exam_status", "exam_id", "status"),
        CheckConstraint("deadline_at > started_at", name="deadline_after_start"),
        CheckConstraint("attempt_no > 0", name="attempt_no_positive"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    exam_id: uuid.UUID = Field(foreign_key="exam.id", nullable=False)
    exam_version_id: uuid.UUID = Field(foreign_key="exam_version.id", nullable=False)
    user_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    attempt_no: int
    status: AttemptStatus = Field(default=AttemptStatus.IN_PROGRESS)
    started_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    deadline_at: datetime = Field(sa_type=DateTime(timezone=True))  # type: ignore
    submitted_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    submit_reason: SubmitReason | None = None
    finalized_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    # Order of groups / questions / options shown to this student (shuffle result)
    layout_json: str | None = Field(default=None, sa_type=UnicodeText)
    # Grading snapshot, written once at submit time
    total_questions: int = 0
    correct_count: int | None = None
    wrong_count: int | None = None
    skipped_count: int | None = None

    answers: list[AttemptAnswer] = Relationship(
        back_populates="attempt", cascade_delete=True
    )


class AttemptAnswer(SQLModel, table=True):
    """Answer of one question in one attempt.

    selected_option_id is null when skipped. correct_option_id and is_correct
    are copied at grading time so a finished result never depends on later
    edits of the exam.
    """

    __tablename__ = "attempt_answer"
    __table_args__ = (UniqueConstraint("attempt_id", "question_id"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    attempt_id: uuid.UUID = Field(
        foreign_key="exam_attempt.id", nullable=False, ondelete="CASCADE"
    )
    question_id: uuid.UUID = Field(
        foreign_key="question.id", nullable=False, index=True
    )
    selected_option_id: uuid.UUID | None = Field(
        default=None, foreign_key="question_option.id"
    )
    answered_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    correct_option_id: uuid.UUID | None = Field(
        default=None, foreign_key="question_option.id"
    )
    is_correct: bool | None = None
    # Client-side sequence number of the last applied change: a retried
    # request that is older than what is stored is ignored
    client_seq: int | None = None

    attempt: ExamAttempt | None = Relationship(back_populates="answers")


class ExamImportPreview(SQLModel, table=True):
    """A validated DOCX waiting for the lecturer's confirmation.

    Holds the uploaded file only (no exam rows exist until confirm). Confirm
    re-parses these exact bytes (checked against sha256), never data sent back
    by the browser. exam_id is set in the same transaction that creates the
    exam, so a repeated confirm returns that exam instead of a duplicate.
    """

    __tablename__ = "exam_import_preview"
    __table_args__ = (Index("ix_exam_import_preview_expires_at", "expires_at"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_by_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    filename: str = Field(max_length=255, sa_type=sa_instance(Unicode(255)))
    sha256: str = Field(max_length=64)
    data: bytes = Field(sa_type=LargeBinary)
    created_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    expires_at: datetime = Field(sa_type=DateTime(timezone=True))  # type: ignore
    confirmed_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    exam_id: uuid.UUID | None = Field(
        default=None, foreign_key="exam.id", ondelete="SET NULL"
    )
