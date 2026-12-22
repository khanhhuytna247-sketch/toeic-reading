import uuid
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from sqlmodel import col, func, select

from app.api.deps import CurrentUser, SessionDep, get_current_active_superuser
from app.models import (
    Exam,
    ExamAttempt,
    ExamPart,
    ExamStatus,
    ExamVersion,
    Message,
    Passage,
    Question,
    QuestionGroup,
)
from app.toeic import import_service, service, student_service
from app.toeic.import_service import ImportFlowError
from app.toeic.schemas import (
    ExamAnalytics,
    ExamDetail,
    ExamImportResult,
    ExamPublish,
    ExamsPublic,
    ExamSummaryPublic,
    ExamUpdate,
    ImportConfirm,
    ImportIssuePublic,
    ImportPreview,
    PartAdmin,
    PassageUpdate,
    PassageUpdateResult,
    QuestionUpdate,
    QuestionUpdateResult,
)

# Lecturer (superuser) endpoints
router = APIRouter(
    prefix="/exams",
    tags=["exams"],
    dependencies=[Depends(get_current_active_superuser)],
)

MAX_DOCX_BYTES = 10 * 1024 * 1024


def _get_exam(session: SessionDep, exam_id: uuid.UUID) -> Exam:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    return exam


def _require_current(session: SessionDep, version: ExamVersion) -> None:
    """Edits apply to the current version only: an id from an older version
    (a page opened before someone else's edit) must not fork the history."""
    current = service.current_version(session, version.exam_id)
    if current is None or current.id != version.id:
        raise HTTPException(
            status_code=409,
            detail="Nội dung này thuộc phiên bản cũ của đề. Hãy tải lại trang rồi sửa lại.",
        )


def _flow_error(e: ImportFlowError) -> HTTPException:
    return HTTPException(status_code=e.status_code, detail=e.message)


@router.post(
    "/import/preview",
    response_model=ImportPreview,
    responses={
        413: {"description": "File larger than 10 MB"},
        422: {"description": "Invalid DOCX: {message, errors, warnings}"},
    },
)
async def preview_import(
    session: SessionDep,
    current_user: CurrentUser,
    file: Annotated[UploadFile, File(description="Tagged TOEIC Reading .docx")],
) -> Any:
    """
    Step 1: validate a tagged DOCX and return what would be imported.
    No exam data is written. If the file is invalid every error is returned
    (422) and nothing is stored; if it is valid the file is kept 30 minutes
    for step 2, identified by preview_id + checksum.
    """
    filename = file.filename or "exam.docx"
    if not filename.lower().endswith(".docx"):
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Chỉ chấp nhận file .docx",
                "errors": [],
                "warnings": [],
            },
        )
    data = await file.read(MAX_DOCX_BYTES + 1)
    if len(data) > MAX_DOCX_BYTES:
        raise HTTPException(status_code=413, detail="File quá lớn (tối đa 10 MB)")
    preview, result = import_service.create_preview(
        session=session, user_id=current_user.id, filename=filename, data=data
    )
    if preview is None:
        raise HTTPException(
            status_code=422,
            detail={
                "message": f"File không hợp lệ: {len(result.errors)} lỗi. Không có dữ liệu nào được lưu.",
                "errors": [
                    ImportIssuePublic(**e.__dict__).model_dump() for e in result.errors
                ],
                "warnings": [
                    ImportIssuePublic(**w.__dict__).model_dump()
                    for w in result.warnings
                ],
            },
        )
    return import_service.build_preview(preview, result)


@router.get(
    "/import/previews/{preview_id}/images/{index}",
    response_class=Response,
    responses={200: {"content": {"image/*": {}}}},
)
def read_preview_image(
    session: SessionDep, current_user: CurrentUser, preview_id: uuid.UUID, index: int
) -> Response:
    """
    Picture number `index` (document order) of a preview not yet confirmed.
    """
    try:
        image = import_service.preview_image(
            session=session,
            preview_id=preview_id,
            index=index,
            user_id=current_user.id,
        )
    except ImportFlowError as e:
        raise _flow_error(e)
    return Response(
        content=image.data,
        media_type=image.content_type,
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post(
    "/import/confirm",
    response_model=ExamImportResult,
    status_code=status.HTTP_201_CREATED,
    responses={
        200: {
            "model": ExamImportResult,
            "description": "Already confirmed: the exam created the first time",
        },
        404: {"description": "Unknown preview"},
        409: {"description": "Checksum mismatch"},
        410: {"description": "Preview expired"},
    },
)
def confirm_import(
    session: SessionDep,
    current_user: CurrentUser,
    body: ImportConfirm,
    response: Response,
) -> Any:
    """
    Step 2: create the exam (status DRAFT, version 1) from the previewed file.
    The stored file is validated again; nothing sent by the browser except
    the preview id and checksum is used. Confirming again returns the same
    exam (200, already_imported) and never creates a duplicate.
    """
    try:
        confirmed = import_service.confirm_preview(
            session=session,
            preview_id=body.preview_id,
            checksum=body.checksum,
            user_id=current_user.id,
        )
    except ImportFlowError as e:
        raise _flow_error(e)
    if confirmed.already_imported:
        response.status_code = status.HTTP_200_OK
    exam, version = confirmed.exam, confirmed.version
    return ExamImportResult(
        exam_id=exam.id,
        version_id=version.id,
        title=exam.title,
        total_questions=version.total_questions,
        parts=sorted(p.part_number for p in version.parts),
        warnings=[
            ImportIssuePublic(**w.__dict__)
            for w in (confirmed.result.warnings if confirmed.result else [])
        ],
        already_imported=confirmed.already_imported,
    )


@router.get("/", response_model=ExamsPublic)
def read_exams(session: SessionDep, skip: int = 0, limit: int = 100) -> Any:
    """
    List exams (newest first).
    """
    count = session.exec(select(func.count()).select_from(Exam)).one()
    exams = session.exec(
        select(Exam).order_by(col(Exam.created_at).desc()).offset(skip).limit(limit)
    ).all()
    data = []
    for exam in exams:
        version = service.current_version(session, exam.id)
        version_count = session.exec(
            select(func.count())
            .select_from(ExamVersion)
            .where(ExamVersion.exam_id == exam.id)
        ).one()
        attempt_count = session.exec(
            select(func.count())
            .select_from(ExamAttempt)
            .where(ExamAttempt.exam_id == exam.id)
        ).one()
        data.append(
            ExamSummaryPublic(
                id=exam.id,
                title=exam.title,
                status=exam.status,
                duration_minutes=exam.duration_minutes,
                total_questions=version.total_questions if version else 0,
                version_no=version.version_no if version else None,
                version_count=version_count,
                attempt_count=attempt_count,
                open_at=exam.open_at,
                close_at=exam.close_at,
                created_at=exam.created_at,
            )
        )
    return ExamsPublic(data=data, count=count)


@router.get("/{exam_id}", response_model=ExamDetail)
def read_exam(session: SessionDep, exam_id: uuid.UUID) -> Any:
    """
    Full content of the current version (with correct answers and hints) for preview / editing.
    """
    exam = _get_exam(session, exam_id)
    version = service.current_version(session, exam.id)
    if version is None:
        raise HTTPException(status_code=404, detail="Exam has no content")
    version_count = session.exec(
        select(func.count())
        .select_from(ExamVersion)
        .where(ExamVersion.exam_id == exam.id)
    ).one()
    parts = sorted(version.parts, key=lambda p: p.order_index)
    return ExamDetail(
        id=exam.id,
        title=exam.title,
        description=exam.description,
        status=exam.status,
        duration_minutes=exam.duration_minutes,
        open_at=exam.open_at,
        close_at=exam.close_at,
        version_id=version.id,
        version_no=version.version_no,
        version_status=version.status,
        # started by a student: the next content edit creates a new version
        version_locked=version.locked_at is not None
        or service.version_has_attempts(session, version.id),
        version_count=version_count,
        source_filename=version.source_filename,
        total_questions=version.total_questions,
        parts=[
            PartAdmin.model_validate(
                {
                    "id": p.id,
                    "part_number": p.part_number,
                    "directions": p.directions,
                    "groups": [
                        {
                            "id": g.id,
                            "group_type": g.group_type,
                            "instruction": g.instruction,
                            "allow_shuffle": g.allow_shuffle,
                            "passages": [
                                {
                                    "id": ps.id,
                                    "title": ps.title,
                                    "passage_type": ps.passage_type,
                                    "content": ps.content,
                                    "image_path": ps.image_path,
                                    "image_url": service.image_url(ps.image_id),
                                }
                                for ps in sorted(
                                    g.passages, key=lambda x: x.order_index
                                )
                            ],
                            "questions": [
                                {
                                    "id": q.id,
                                    "question_number": q.question_number,
                                    "stem": q.stem,
                                    "hint": q.hint,
                                    "allow_shuffle_options": q.allow_shuffle_options,
                                    "options": sorted(q.options, key=lambda o: o.label),
                                }
                                for q in sorted(
                                    g.questions, key=lambda x: x.order_index
                                )
                            ],
                        }
                        for g in sorted(p.groups, key=lambda x: x.order_index)
                    ],
                }
            )
            for p in parts
        ],
    )


@router.put("/{exam_id}/questions/{question_id}", response_model=QuestionUpdateResult)
def update_question(
    session: SessionDep,
    exam_id: uuid.UUID,
    question_id: uuid.UUID,
    question_in: QuestionUpdate,
) -> Any:
    """
    Edit a question (content, options, correct answer, hint). If students
    already took this version, a new version is created and old results stay unchanged.
    """
    exam = _get_exam(session, exam_id)
    question = session.get(Question, question_id)
    version = session.get(ExamVersion, question.exam_version_id) if question else None
    if not question or not version or version.exam_id != exam.id:
        raise HTTPException(status_code=404, detail="Question not found")
    _require_current(session, version)
    try:
        question, version, created = service.update_question(
            session=session, question=question, data=question_in
        )
    except service.EditError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return QuestionUpdateResult(
        question_id=question.id,
        version_id=version.id,
        version_no=version.version_no,
        new_version_created=created,
        message=(
            f"Đã tạo phiên bản {version.version_no}; kết quả các lượt thi cũ được giữ nguyên"
            if created
            else "Đã cập nhật câu hỏi"
        ),
    )


@router.put("/{exam_id}/passages/{passage_id}", response_model=PassageUpdateResult)
def update_passage(
    session: SessionDep,
    exam_id: uuid.UUID,
    passage_id: uuid.UUID,
    passage_in: PassageUpdate,
) -> Any:
    """
    Edit a passage (title, text). Same rule as questions: a version students
    already started is copied to a new version, old results stay unchanged.
    """
    exam = _get_exam(session, exam_id)
    version_id = session.exec(
        select(ExamPart.exam_version_id)
        .join(QuestionGroup, col(QuestionGroup.exam_part_id) == col(ExamPart.id))
        .join(Passage, col(Passage.question_group_id) == col(QuestionGroup.id))
        .where(Passage.id == passage_id)
    ).first()
    version = session.get(ExamVersion, version_id) if version_id else None
    passage = session.get(Passage, passage_id)
    if not passage or not version or version.exam_id != exam.id:
        raise HTTPException(status_code=404, detail="Passage not found")
    _require_current(session, version)
    try:
        passage, version, created = service.update_passage(
            session=session, passage=passage, data=passage_in
        )
    except service.EditError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return PassageUpdateResult(
        passage_id=passage.id,
        version_id=version.id,
        version_no=version.version_no,
        new_version_created=created,
        message=(
            f"Đã tạo phiên bản {version.version_no}; kết quả các lượt thi cũ được giữ nguyên"
            if created
            else "Đã cập nhật bài đọc"
        ),
    )


@router.patch("/{exam_id}", response_model=ExamSummaryPublic)
def update_exam(session: SessionDep, exam_id: uuid.UUID, exam_in: ExamUpdate) -> Any:
    """
    Edit exam settings: title, description, duration, open / close time
    (null clears a time). Not versioned: attempts keep their snapshot and
    deadline; a running attempt is ended if the new close time has passed.
    """
    exam = _get_exam(session, exam_id)
    try:
        exam = service.update_exam(session=session, exam=exam, data=exam_in)
    except service.EditError as e:
        raise HTTPException(status_code=422, detail=str(e))
    student_service.finalize_expired(session, exam_id=exam.id)
    session.refresh(exam)
    return read_exams_item(session, exam)


@router.post("/{exam_id}/publish", response_model=ExamSummaryPublic)
def publish_exam(session: SessionDep, exam_id: uuid.UUID, body: ExamPublish) -> Any:
    """
    Publish (activate) the exam with an optional open / close window.
    """
    exam = _get_exam(session, exam_id)
    try:
        exam = service.publish_exam(
            session=session, exam=exam, open_at=body.open_at, close_at=body.close_at
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return read_exams_item(session, exam)


@router.post("/{exam_id}/close", response_model=ExamSummaryPublic)
def close_exam(session: SessionDep, exam_id: uuid.UUID) -> Any:
    """
    Close the exam: students can no longer start it, and attempts in progress
    are submitted automatically (reason EXAM_CLOSED, at the closing time).
    """
    exam = _get_exam(session, exam_id)
    now = datetime.now(UTC)
    # Record when it closed, so running attempts end at that moment
    # (not possible before open_at: nobody can be taking it then)
    opened = exam.open_at is None or student_service.as_utc(exam.open_at) < now
    if opened and (
        exam.close_at is None or student_service.as_utc(exam.close_at) > now
    ):
        exam.close_at = now
    exam.status = ExamStatus.CLOSED
    exam.updated_at = now
    session.add(exam)
    session.commit()
    student_service.finalize_expired(session, exam_id=exam.id)
    session.refresh(exam)
    return read_exams_item(session, exam)


@router.delete("/{exam_id}")
def delete_exam(session: SessionDep, exam_id: uuid.UUID) -> Message:
    """
    Delete an exam that nobody has taken yet.
    """
    exam = _get_exam(session, exam_id)
    attempts = session.exec(
        select(func.count())
        .select_from(ExamAttempt)
        .where(ExamAttempt.exam_id == exam.id)
    ).one()
    if attempts:
        raise HTTPException(
            status_code=409, detail="Đề đã có lượt thi, không thể xóa (hãy đóng đề)"
        )
    service.delete_exam(session=session, exam=exam)
    return Message(message="Exam deleted successfully")


@router.get("/{exam_id}/analytics", response_model=ExamAnalytics)
def read_exam_analytics(session: SessionDep, exam_id: uuid.UUID) -> Any:
    """
    Attempts, average score and the 10 most frequently wrong questions.
    """
    exam = _get_exam(session, exam_id)
    # Expired attempts count as submitted even if the student never came back
    student_service.finalize_expired(session, exam_id=exam.id)
    return service.exam_analytics(session, exam)


def read_exams_item(session: SessionDep, exam: Exam) -> ExamSummaryPublic:
    version = service.current_version(session, exam.id)
    return ExamSummaryPublic(
        id=exam.id,
        title=exam.title,
        status=exam.status,
        duration_minutes=exam.duration_minutes,
        total_questions=version.total_questions if version else 0,
        version_no=version.version_no if version else None,
        version_count=session.exec(
            select(func.count())
            .select_from(ExamVersion)
            .where(ExamVersion.exam_id == exam.id)
        ).one(),
        attempt_count=session.exec(
            select(func.count())
            .select_from(ExamAttempt)
            .where(ExamAttempt.exam_id == exam.id)
        ).one(),
        open_at=exam.open_at,
        close_at=exam.close_at,
        created_at=exam.created_at,
    )
