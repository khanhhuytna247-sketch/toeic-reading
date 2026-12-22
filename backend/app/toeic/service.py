"""Exam persistence: import, versioned editing, publishing and analytics.

Versioning rule for every content edit (question, passage): the version row is
locked first; if a student has ever started it (locked_at set, or any
attempt), the edit goes to a copy (new version) and the old version with its
attempts, answers and graded snapshots is never modified. Otherwise (draft,
or published but not taken yet) it is edited in place.
"""

import hashlib
import uuid
from datetime import UTC, datetime

from sqlalchemy import delete, update
from sqlmodel import Session, col, func, select

from app.core.config import settings
from app.models import (
    AttemptAnswer,
    AttemptStatus,
    Exam,
    ExamAttempt,
    ExamImage,
    ExamPart,
    ExamStatus,
    ExamVersion,
    ExamVersionStatus,
    Passage,
    PassageType,
    Question,
    QuestionGroup,
    QuestionGroupType,
    QuestionOption,
    User,
)
from app.toeic.docx_parser import BLANK_RE, ExtractedImage, ParsedExam
from app.toeic.schemas import ExamUpdate, PassageUpdate, QuestionUpdate

# Accounts created by app/toeic/seed_demo_attempts.py (fake analytics data)
DEMO_EMAIL_PREFIX = "demo.student"


class EditError(ValueError):
    """Invalid edit; the route answers 422 with this message."""


def image_url(image_id: uuid.UUID | None) -> str | None:
    """Relative URL of an extracted image (clients prefix the API host)."""
    return f"{settings.API_V1_STR}/images/{image_id}" if image_id else None


def _store_images(
    session: Session, images: list[ExtractedImage]
) -> dict[str, uuid.UUID]:
    """Insert the images (one row per distinct content) and flush them, so the
    passages referencing them can be inserted in the same transaction."""
    ids: dict[str, uuid.UUID] = {}
    for image in images:
        digest = image.sha256
        if digest in ids:
            continue
        existing = session.exec(
            select(ExamImage).where(
                ExamImage.sha256 == digest, ExamImage.size_bytes == len(image.data)
            )
        ).first()
        if existing is not None:
            ids[digest] = existing.id
            continue
        row = ExamImage(
            sha256=digest,
            content_type=image.content_type,
            size_bytes=len(image.data),
            data=image.data,
        )
        session.add(row)
        ids[digest] = row.id
    session.flush()
    return ids


def save_parsed_exam(
    *,
    session: Session,
    parsed: ParsedExam,
    filename: str | None,
    data: bytes,
    user_id: uuid.UUID,
    commit: bool = True,
) -> tuple[Exam, ExamVersion]:
    """Insert the whole exam tree in ONE transaction (all or nothing).
    With commit=False the caller commits (or rolls back) the transaction."""
    image_ids = _store_images(
        session, [ps.image for ps in parsed.image_passages if ps.image]
    )
    exam = Exam(
        title=parsed.title or "",
        duration_minutes=parsed.duration_minutes or 75,
        shuffle_questions=parsed.shuffle_questions,
        created_by_id=user_id,
    )
    version = ExamVersion(
        exam_id=exam.id,
        version_no=1,
        source_filename=filename,
        source_checksum=hashlib.sha256(data).hexdigest(),
        total_questions=len(parsed.questions),
        created_by_id=user_id,
    )
    rows: list[object] = [exam, version]
    for p_index, p in enumerate(parsed.parts):
        part = ExamPart(
            exam_version_id=version.id,
            part_number=p.number,
            directions=p.directions,
            order_index=p_index,
        )
        rows.append(part)
        for g_index, g in enumerate(p.groups):
            numbers = [q.number for q in g.questions]
            group = QuestionGroup(
                exam_part_id=part.id,
                group_type=QuestionGroupType(g.group_type),
                instruction=g.instruction,
                question_from=min(numbers),
                question_to=max(numbers),
                order_index=g_index,
                allow_shuffle=g.allow_shuffle,
            )
            rows.append(group)
            for ps_index, ps in enumerate(g.passages):
                rows.append(
                    Passage(
                        question_group_id=group.id,
                        order_index=ps_index,
                        passage_type=PassageType.IMAGE
                        if ps.image and not ps.content
                        else PassageType.TEXT,
                        title=ps.title,
                        content=ps.content,
                        image_id=image_ids[ps.image.sha256] if ps.image else None,
                    )
                )
            for q_index, q in enumerate(g.questions):
                question = Question(
                    question_group_id=group.id,
                    exam_version_id=version.id,
                    question_number=q.number,
                    order_index=q_index,
                    stem=q.stem,
                    hint=q.hint,
                    allow_shuffle_options=q.shuffle_options,
                )
                rows.append(question)
                for o_index, label in enumerate("ABCD"):
                    rows.append(
                        QuestionOption(
                            question_id=question.id,
                            label=label,
                            content=q.options[label],
                            is_correct=label == q.answer,
                            order_index=o_index,
                        )
                    )
    try:
        session.add_all(rows)
        if not commit:
            session.flush()
            return exam, version
        session.commit()
    except Exception:
        session.rollback()
        raise
    session.refresh(exam)
    session.refresh(version)
    return exam, version


def current_version(session: Session, exam_id: uuid.UUID) -> ExamVersion | None:
    """The published version, otherwise the newest non-archived one."""
    versions = session.exec(
        select(ExamVersion)
        .where(ExamVersion.exam_id == exam_id)
        .order_by(col(ExamVersion.version_no).desc())
    ).all()
    for v in versions:
        if v.status == ExamVersionStatus.PUBLISHED:
            return v
    for v in versions:
        if v.status != ExamVersionStatus.ARCHIVED:
            return v
    return versions[0] if versions else None


def version_has_attempts(session: Session, version_id: uuid.UUID) -> bool:
    count = session.exec(
        select(func.count())
        .select_from(ExamAttempt)
        .where(ExamAttempt.exam_version_id == version_id)
    ).one()
    return count > 0


def _clone_version(session: Session, source: ExamVersion) -> ExamVersion:
    """Copy a locked version (whole tree) into a new editable version."""
    last_no = session.exec(
        select(func.max(ExamVersion.version_no)).where(
            ExamVersion.exam_id == source.exam_id
        )
    ).one()
    was_published = source.status == ExamVersionStatus.PUBLISHED
    if was_published:
        # free the "one published version per exam" slot first
        source.status = ExamVersionStatus.ARCHIVED
        session.add(source)
        session.flush()
    new = ExamVersion(
        exam_id=source.exam_id,
        version_no=(last_no or 0) + 1,
        status=ExamVersionStatus.PUBLISHED
        if was_published
        else ExamVersionStatus.DRAFT,
        based_on_version_id=source.id,
        source_filename=source.source_filename,
        source_checksum=source.source_checksum,
        total_questions=source.total_questions,
        change_note=f"Chỉnh sửa từ phiên bản {source.version_no}",
        published_at=datetime.now(UTC) if was_published else None,
    )
    session.add(new)
    for part in source.parts:
        new_part = ExamPart(
            exam_version_id=new.id,
            part_number=part.part_number,
            title=part.title,
            directions=part.directions,
            order_index=part.order_index,
        )
        session.add(new_part)
        for g in part.groups:
            new_group = QuestionGroup(
                exam_part_id=new_part.id,
                group_type=g.group_type,
                instruction=g.instruction,
                question_from=g.question_from,
                question_to=g.question_to,
                order_index=g.order_index,
                allow_shuffle=g.allow_shuffle,
            )
            session.add(new_group)
            for ps in g.passages:
                session.add(
                    Passage(
                        question_group_id=new_group.id,
                        order_index=ps.order_index,
                        passage_type=ps.passage_type,
                        title=ps.title,
                        content=ps.content,
                        image_path=ps.image_path,
                        image_id=ps.image_id,
                    )
                )
            for q in g.questions:
                new_q = Question(
                    question_group_id=new_group.id,
                    exam_version_id=new.id,
                    question_number=q.question_number,
                    order_index=q.order_index,
                    stem=q.stem,
                    hint=q.hint,
                    allow_shuffle_options=q.allow_shuffle_options,
                )
                session.add(new_q)
                for o in q.options:
                    session.add(
                        QuestionOption(
                            question_id=new_q.id,
                            label=o.label,
                            content=o.content,
                            is_correct=o.is_correct,
                            order_index=o.order_index,
                        )
                    )
    session.flush()
    return new


def _lock_exam(session: Session, exam_id: uuid.UUID) -> None:
    """Serialize edits of one exam (two lecturers saving at the same time)."""
    session.exec(
        update(Exam).where(col(Exam.id) == exam_id).values(updated_at=datetime.now(UTC))
    )


def _version_for_edit(
    session: Session, version: ExamVersion
) -> tuple[ExamVersion, bool]:
    """The version to write to, and whether it is a new copy.

    Edits in place only while nobody started this version: the UPDATE takes
    the row lock when locked_at is still NULL, and a student starting the
    exam (which sets locked_at) waits for this transaction. If locked_at is
    already set, or attempts exist, the content is copied to a new version.
    """
    _lock_exam(session, version.exam_id)
    result = session.exec(
        update(ExamVersion)
        .where(
            col(ExamVersion.id) == version.id,
            col(ExamVersion.locked_at).is_(None),
        )
        .values(locked_at=None)
    )
    if result.rowcount == 1 and not version_has_attempts(session, version.id):
        return version, False
    session.refresh(version)
    return _clone_version(session, version), True


def _part_of_group(session: Session, group: QuestionGroup) -> ExamPart:
    part = session.get(ExamPart, group.exam_part_id)
    assert part is not None
    return part


def update_question(
    *, session: Session, question: Question, data: QuestionUpdate
) -> tuple[Question, ExamVersion, bool]:
    """Edit a question (stem, options, correct answer, hint). Finished
    attempts keep their answers: see the versioning rule at the top."""
    group = session.get(QuestionGroup, question.question_group_id)
    assert group is not None
    part_number = _part_of_group(session, group).part_number
    if data.stem is not None and part_number != 6 and not data.stem.strip():
        raise EditError(f"Câu hỏi Part {part_number} phải có nội dung")
    labels = [o.label for o in data.options or []]
    if len(set(labels)) != len(labels):
        raise EditError("Mỗi đáp án A-D chỉ được gửi một lần")
    if any(not o.content.strip() for o in data.options or []):
        raise EditError("Nội dung đáp án không được để trống")

    version = session.get(ExamVersion, question.exam_version_id)
    assert version is not None
    try:
        version, created = _version_for_edit(session, version)
        if created:
            question = session.exec(
                select(Question).where(
                    Question.exam_version_id == version.id,
                    Question.question_number == question.question_number,
                )
            ).one()
        if data.stem is not None:
            question.stem = data.stem.strip() or None
        if data.hint is not None:
            question.hint = data.hint.strip() or None
        options = {o.label: o for o in question.options}
        for option_in in data.options or []:
            options[option_in.label].content = option_in.content.strip()
        if data.correct_label is not None:
            # clear first so the "one correct option" index is never violated
            for o in options.values():
                o.is_correct = False
                session.add(o)
            session.flush()
            options[data.correct_label].is_correct = True
        session.add_all([question, *options.values()])
        session.commit()
    except Exception:
        session.rollback()
        raise
    session.refresh(question)
    session.refresh(version)
    return question, version, created


def update_passage(
    *, session: Session, passage: Passage, data: PassageUpdate
) -> tuple[Passage, ExamVersion, bool]:
    """Edit a passage's title / text with the same versioning rule."""
    group = session.get(QuestionGroup, passage.question_group_id)
    assert group is not None
    part = _part_of_group(session, group)
    new_content = (
        (data.content.strip() or None) if data.content is not None else passage.content
    )
    if new_content is None and passage.image_id is None and not passage.image_path:
        raise EditError("Bài đọc phải có nội dung hoặc hình ảnh")
    if part.part_number == 6 and data.content is not None:
        numbers = sorted(q.question_number for q in group.questions)
        others = [ps.content or "" for ps in group.passages if ps.id != passage.id]
        blanks = sorted(
            int(b)
            for text in [new_content or "", *others]
            for b in BLANK_RE.findall(text)
        )
        if blanks != numbers:
            raise EditError(
                f"Chỗ trống trong bài đọc Part 6 {blanks} phải khớp với các câu {numbers}"
            )

    version = session.get(ExamVersion, part.exam_version_id)
    assert version is not None
    try:
        version, created = _version_for_edit(session, version)
        if created:
            # same position in the copied tree
            passage = session.exec(
                select(Passage)
                .join(
                    QuestionGroup,
                    col(QuestionGroup.id) == col(Passage.question_group_id),
                )
                .join(ExamPart, col(ExamPart.id) == col(QuestionGroup.exam_part_id))
                .where(
                    ExamPart.exam_version_id == version.id,
                    ExamPart.part_number == part.part_number,
                    QuestionGroup.order_index == group.order_index,
                    Passage.order_index == passage.order_index,
                )
            ).one()
        if data.title is not None:
            passage.title = data.title.strip() or None
        if data.content is not None:
            passage.content = new_content
        session.add(passage)
        session.commit()
    except Exception:
        session.rollback()
        raise
    session.refresh(passage)
    session.refresh(version)
    return passage, version, created


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value


def update_exam(*, session: Session, exam: Exam, data: ExamUpdate) -> Exam:
    """Exam settings. Duration applies to attempts started afterwards (a
    running attempt keeps its deadline); an earlier close time also ends
    running attempts (see student_service)."""
    changes = data.model_dump(exclude_unset=True)
    if "title" in changes:
        title = (changes["title"] or "").strip()
        if not title:
            raise EditError("Tên đề không được để trống")
        exam.title = title
    if "description" in changes:
        exam.description = (changes["description"] or "").strip() or None
    if changes.get("duration_minutes") is not None:
        exam.duration_minutes = changes["duration_minutes"]
    open_at = changes["open_at"] if "open_at" in changes else exam.open_at
    close_at = changes["close_at"] if "close_at" in changes else exam.close_at
    if open_at and close_at and _utc(close_at) <= _utc(open_at):
        raise EditError("Thời gian đóng phải sau thời gian mở")
    exam.open_at, exam.close_at = open_at, close_at
    exam.updated_at = datetime.now(UTC)
    session.add(exam)
    session.commit()
    session.refresh(exam)
    return exam


def delete_exam(*, session: Session, exam: Exam) -> None:
    """Delete an exam (the caller checked it has no attempts) and the
    images that no other passage uses any more."""
    image_ids = set(
        session.exec(
            select(Passage.image_id)
            .join(
                QuestionGroup, col(QuestionGroup.id) == col(Passage.question_group_id)
            )
            .join(ExamPart, col(ExamPart.id) == col(QuestionGroup.exam_part_id))
            .join(ExamVersion, col(ExamVersion.id) == col(ExamPart.exam_version_id))
            .where(ExamVersion.exam_id == exam.id, col(Passage.image_id).is_not(None))
        ).all()
    )
    # One DELETE (database cascade): row-by-row ORM deletes would trip over
    # exam_version.based_on_version_id between versions of the same exam.
    session.exec(delete(Exam).where(col(Exam.id) == exam.id))
    session.expunge(exam)
    for image_id in image_ids:
        if image_id is None:
            continue
        in_use = session.exec(
            select(func.count())
            .select_from(Passage)
            .where(Passage.image_id == image_id)
        ).one()
        if not in_use:
            image = session.get(ExamImage, image_id)
            if image is not None:
                session.delete(image)
    session.commit()


def publish_exam(
    *,
    session: Session,
    exam: Exam,
    open_at: datetime | None,
    close_at: datetime | None,
) -> Exam:
    version = current_version(session, exam.id)
    if version is None:
        raise ValueError("Đề chưa có nội dung")
    if open_at and close_at and close_at <= open_at:
        raise ValueError("Thời gian đóng phải sau thời gian mở")
    for other in session.exec(
        select(ExamVersion).where(
            ExamVersion.exam_id == exam.id,
            ExamVersion.status == ExamVersionStatus.PUBLISHED,
            ExamVersion.id != version.id,
        )
    ).all():
        other.status = ExamVersionStatus.ARCHIVED
        session.add(other)
    session.flush()
    version.status = ExamVersionStatus.PUBLISHED
    version.published_at = version.published_at or datetime.now(UTC)
    exam.status = ExamStatus.PUBLISHED
    exam.open_at, exam.close_at = open_at, close_at
    exam.updated_at = datetime.now(UTC)
    session.add_all([version, exam])
    session.commit()
    session.refresh(exam)
    return exam


def exam_analytics(session: Session, exam: Exam) -> dict[str, object]:
    attempts = session.exec(
        select(ExamAttempt).where(ExamAttempt.exam_id == exam.id)
    ).all()
    submitted = [a for a in attempts if a.status == AttemptStatus.SUBMITTED]
    graded = [a for a in submitted if a.correct_count is not None]
    avg_correct = (
        sum(a.correct_count or 0 for a in graded) / len(graded) if graded else None
    )
    avg_percent = (
        sum(
            (a.correct_count or 0) * 100 / a.total_questions
            for a in graded
            if a.total_questions
        )
        / len(graded)
        if graded
        else None
    )
    # Top 10 wrong questions, aggregated by question number across versions
    wrong = func.sum(func.iif(col(AttemptAnswer.is_correct) == False, 1, 0))  # noqa: E712
    answered = func.sum(
        func.iif(col(AttemptAnswer.selected_option_id).is_not(None), 1, 0)
    )
    rows = session.exec(
        select(Question.question_number, ExamPart.part_number, wrong, answered)
        .join(AttemptAnswer, col(AttemptAnswer.question_id) == col(Question.id))
        .join(ExamAttempt, col(ExamAttempt.id) == col(AttemptAnswer.attempt_id))
        .join(QuestionGroup, col(QuestionGroup.id) == col(Question.question_group_id))
        .join(ExamPart, col(ExamPart.id) == col(QuestionGroup.exam_part_id))
        .where(
            ExamAttempt.exam_id == exam.id,
            ExamAttempt.status == AttemptStatus.SUBMITTED,
        )
        .group_by(col(Question.question_number), col(ExamPart.part_number))
    ).all()
    version = current_version(session, exam.id)
    stems: dict[int, str | None] = {}
    if version:
        for q in session.exec(
            select(Question).where(Question.exam_version_id == version.id)
        ).all():
            stems[q.question_number] = q.stem
    top = sorted(
        (
            {
                "question_number": number,
                "part_number": part,
                "stem": stems.get(number),
                "wrong_count": int(w or 0),
                "answered_count": int(a or 0),
                "wrong_rate": round(int(w or 0) * 100 / int(a), 1) if a else 0.0,
            }
            for number, part, w, a in rows
            if (w or 0) > 0
        ),
        key=lambda r: (-r["wrong_count"], r["question_number"]),  # type: ignore[operator]
    )[:10]
    demo_attempts = session.exec(
        select(func.count())
        .select_from(ExamAttempt)
        .join(User, col(User.id) == col(ExamAttempt.user_id))
        .where(
            ExamAttempt.exam_id == exam.id,
            col(User.email).startswith(DEMO_EMAIL_PREFIX),
        )
    ).one()
    return {
        "exam_id": exam.id,
        "title": exam.title,
        "total_questions": version.total_questions if version else 0,
        "attempt_count": len(attempts),
        "demo_attempt_count": demo_attempts,
        "submitted_count": len(submitted),
        "average_correct": round(avg_correct, 2) if avg_correct is not None else None,
        "average_percent": round(avg_percent, 1) if avg_percent is not None else None,
        "top_wrong": top,
    }
