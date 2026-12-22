"""Two-step DOCX import: preview (validate only) then confirm (create).

Preview stores nothing but the uploaded file in exam_import_preview, so no
exam, version, question or image row exists before the lecturer confirms.
Confirm never uses data sent back by the browser: it re-reads the stored
bytes, checks them against their SHA-256 (and the checksum the client saw),
parses them again and creates the exam in one transaction. The preview row is
locked during confirm and remembers the created exam, so confirming twice
(double click, retry after a timeout, two tabs) returns the same exam.
"""

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, update
from sqlmodel import Session, col

from app.core.config import settings
from app.models import Exam, ExamImportPreview, ExamVersion
from app.toeic import service
from app.toeic.docx_parser import ExtractedImage, ParseResult, parse_docx
from app.toeic.schemas import (
    ImportIssuePublic,
    ImportPreview,
    PreviewGroup,
    PreviewOption,
    PreviewPart,
    PreviewPassage,
    PreviewQuestion,
)

PREVIEW_TTL = timedelta(minutes=30)
# Rows are kept a little after expiry so a late confirm gets "expired" (410)
# rather than "not found"; then they are purged on the next preview.
PREVIEW_RETENTION = timedelta(days=1)


class ImportFlowError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass
class ConfirmResult:
    exam: Exam
    version: ExamVersion
    already_imported: bool
    result: ParseResult | None


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value


def preview_image_url(preview_id: uuid.UUID, index: int) -> str:
    return f"{settings.API_V1_STR}/exams/import/previews/{preview_id}/images/{index}"


def create_preview(
    *, session: Session, user_id: uuid.UUID, filename: str, data: bytes
) -> tuple[ExamImportPreview | None, ParseResult]:
    """Parse the file. Invalid → nothing is stored (caller answers 422).
    Valid → only the file is stored, for the confirmation step."""
    result = parse_docx(data)
    if not result.ok:
        return None, result
    now = datetime.now(UTC)
    session.exec(
        delete(ExamImportPreview).where(
            col(ExamImportPreview.expires_at) < now - PREVIEW_RETENTION
        )
    )
    preview = ExamImportPreview(
        created_by_id=user_id,
        filename=filename[:255],
        sha256=hashlib.sha256(data).hexdigest(),
        data=data,
        created_at=now,
        expires_at=now + PREVIEW_TTL,
    )
    session.add(preview)
    session.commit()
    session.refresh(preview)
    return preview, result


def build_preview(preview: ExamImportPreview, result: ParseResult) -> ImportPreview:
    exam = result.exam
    image_index = {id(ps): i for i, ps in enumerate(exam.image_passages)}
    parts = []
    for p in exam.parts:
        groups = []
        for g in p.groups:
            numbers = [q.number for q in g.questions]
            groups.append(
                PreviewGroup(
                    group_type=g.group_type,
                    instruction=g.instruction,
                    allow_shuffle=g.allow_shuffle,
                    question_from=min(numbers) if numbers else None,
                    question_to=max(numbers) if numbers else None,
                    passages=[
                        PreviewPassage(
                            title=ps.title or None,
                            content=ps.content,
                            image_url=preview_image_url(preview.id, image_index[id(ps)])
                            if ps.image
                            else None,
                        )
                        for ps in g.passages
                    ],
                    questions=[
                        PreviewQuestion(
                            question_number=q.number,
                            stem=q.stem,
                            options=[
                                PreviewOption(label=label, content=text)
                                for label, text in sorted(q.options.items())
                            ],
                            answer=q.answer,
                            hint=q.hint,
                            shuffle_options=q.shuffle_options,
                        )
                        for q in g.questions
                    ],
                )
            )
        parts.append(
            PreviewPart(
                part_number=p.number,
                directions=p.directions,
                question_count=sum(len(g.questions) for g in p.groups),
                groups=groups,
            )
        )
    return ImportPreview(
        preview_id=preview.id,
        checksum=preview.sha256,
        filename=preview.filename,
        size_bytes=len(preview.data),
        expires_at=preview.expires_at,
        title=exam.title or "",
        duration_minutes=exam.duration_minutes or 75,
        shuffle_questions=exam.shuffle_questions,
        total_questions=len(exam.questions),
        image_count=len(exam.image_passages),
        parts=parts,
        warnings=[ImportIssuePublic(**w.__dict__) for w in result.warnings],
    )


def _owned_preview(
    session: Session, preview_id: uuid.UUID, user_id: uuid.UUID
) -> ExamImportPreview:
    preview = session.get(ExamImportPreview, preview_id, populate_existing=True)
    # another lecturer's preview is reported as missing (no id probing)
    if preview is None or preview.created_by_id != user_id:
        raise ImportFlowError(404, "Không tìm thấy bản xem trước")
    return preview


def preview_image(
    *, session: Session, preview_id: uuid.UUID, index: int, user_id: uuid.UUID
) -> ExtractedImage:
    preview = _owned_preview(session, preview_id, user_id)
    if preview.confirmed_at is not None or _utc(preview.expires_at) < datetime.now(UTC):
        raise ImportFlowError(404, "Bản xem trước không còn hiệu lực")
    images = parse_docx(preview.data).exam.image_passages
    if not 0 <= index < len(images) or images[index].image is None:
        raise ImportFlowError(404, "Không tìm thấy hình ảnh")
    image = images[index].image
    assert image is not None
    return image


def confirm_preview(
    *,
    session: Session,
    preview_id: uuid.UUID,
    checksum: str,
    user_id: uuid.UUID,
) -> ConfirmResult:
    try:
        # Row lock on the preview: a concurrent confirm waits here, then sees
        # exam_id and returns the same exam.
        locked = session.exec(
            update(ExamImportPreview)
            .where(
                col(ExamImportPreview.id) == preview_id,
                col(ExamImportPreview.created_by_id) == user_id,
            )
            .values(confirmed_at=ExamImportPreview.confirmed_at)
        )
        if locked.rowcount != 1:
            raise ImportFlowError(404, "Không tìm thấy bản xem trước")
        preview = _owned_preview(session, preview_id, user_id)
        if preview.sha256 != checksum:
            raise ImportFlowError(
                409,
                "Mã kiểm tra không khớp với file đã xem trước. Hãy tải file lên lại.",
            )
        if preview.exam_id is not None:
            exam = session.get(Exam, preview.exam_id)
            version = service.current_version(session, preview.exam_id)
            if exam is not None and version is not None:
                session.commit()
                return ConfirmResult(exam, version, True, None)
        if preview.confirmed_at is not None:
            raise ImportFlowError(
                409, "Bản xem trước này đã được xác nhận (đề tạo ra đã bị xóa)."
            )
        if _utc(preview.expires_at) < datetime.now(UTC):
            raise ImportFlowError(
                410, "Bản xem trước đã hết hạn. Hãy tải file lên lại để kiểm tra."
            )
        if hashlib.sha256(preview.data).hexdigest() != preview.sha256:
            raise ImportFlowError(409, "Dữ liệu file đã lưu bị thay đổi. Hãy tải lại.")
        result = parse_docx(preview.data)
        if not result.ok:
            raise ImportFlowError(
                422, "File không còn hợp lệ khi kiểm tra lại. Hãy tải file lên lại."
            )
        exam, version = service.save_parsed_exam(
            session=session,
            parsed=result.exam,
            filename=preview.filename,
            data=preview.data,
            user_id=user_id,
            commit=False,
        )
        preview.exam_id = exam.id
        preview.confirmed_at = datetime.now(UTC)
        # the exam now holds the content; keep only the checksum
        preview.data = b""
        session.add(preview)
        session.commit()
    except Exception:
        session.rollback()
        raise
    session.refresh(exam)
    session.refresh(version)
    return ConfirmResult(exam, version, False, result)
