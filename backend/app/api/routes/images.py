import uuid

from fastapi import APIRouter, HTTPException, Response
from sqlmodel import col, select

from app.api.deps import CurrentUser, SessionDep
from app.models import ExamAttempt, ExamImage, ExamPart, Passage, QuestionGroup

router = APIRouter(prefix="/images", tags=["images"])


@router.get(
    "/{image_id}",
    response_class=Response,
    responses={200: {"content": {"image/*": {}}}},
)
def read_image(
    session: SessionDep, current_user: CurrentUser, image_id: uuid.UUID
) -> Response:
    """
    A picture extracted from an exam DOCX (the image_url of a passage).
    Lecturers can read any; a student only one used by an exam version they
    have started, so pictures of unpublished exams stay private.
    """
    if not current_user.is_superuser:
        allowed = session.exec(
            select(Passage.id)
            .join(
                QuestionGroup, col(QuestionGroup.id) == col(Passage.question_group_id)
            )
            .join(ExamPart, col(ExamPart.id) == col(QuestionGroup.exam_part_id))
            .join(
                ExamAttempt,
                col(ExamAttempt.exam_version_id) == col(ExamPart.exam_version_id),
            )
            .where(
                Passage.image_id == image_id,
                ExamAttempt.user_id == current_user.id,
            )
        ).first()
        if allowed is None:
            raise HTTPException(status_code=404, detail="Image not found")
    image = session.get(ExamImage, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")
    return Response(
        content=image.data,
        media_type=image.content_type,
        headers={
            "Cache-Control": "private, max-age=3600",
            "X-Content-Type-Options": "nosniff",
            "Content-Disposition": "inline",
        },
    )
