"""Helpers for exam tests: two-step import, DOCX files with pictures, cleanup."""

import io
import struct
import uuid
import zlib
from pathlib import Path
from typing import Any

import docx
from fastapi.testclient import TestClient
from sqlmodel import Session, col, delete, select

from app.core.config import settings
from app.models import Exam, ExamAttempt, ExamImportPreview
from app.toeic import service

SAMPLES = Path(__file__).resolve().parents[3] / "docs" / "samples"
VALID = SAMPLES / "TOEIC_Reading_DeMau_Tags.docx"
BROKEN = SAMPLES / "TOEIC_Reading_DeMau_LOI_thieu-dap-an_sai-thu-tu.docx"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
EXAMS = f"{settings.API_V1_STR}/exams"

# Paragraph indexes in VALID (see the sample file)
P6_PASSAGE_LINE = 60  # text line inside the Part 6 "Advertisement" passage
P7_PASSAGE_LINE = 106  # text line inside the Part 7 "E-mail" passage
Q101_LINE = 9  # [MSSV_Q] 101. (not in a passage)


def make_png(rgb: tuple[int, int, int], size: int = 4) -> bytes:
    """A valid size x size PNG of one colour (different colours = different bytes)."""

    def chunk(kind: bytes, body: bytes) -> bytes:
        return (
            struct.pack(">I", len(body))
            + kind
            + body
            + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
        )

    row = b"\x00" + bytes(rgb) * size
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(row * size))
        + chunk(b"IEND", b"")
    )


def docx_with_pictures(pictures: dict[int, bytes], source: Path = VALID) -> bytes:
    """Copy of `source` with a picture appended to the given paragraphs."""
    document = docx.Document(str(source))
    for index, data in pictures.items():
        document.paragraphs[index].add_run().add_picture(io.BytesIO(data))
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


def upload(
    client: TestClient,
    headers: dict[str, str],
    content: bytes | Path = VALID,
    filename: str | None = None,
) -> Any:
    if isinstance(content, Path):
        filename = filename or content.name
        content = content.read_bytes()
    return client.post(
        f"{EXAMS}/import/preview",
        headers=headers,
        files={"file": (filename or "exam.docx", content, DOCX_MIME)},
    )


def confirm(
    client: TestClient, headers: dict[str, str], preview: dict[str, Any]
) -> Any:
    return client.post(
        f"{EXAMS}/import/confirm",
        headers=headers,
        json={"preview_id": preview["preview_id"], "checksum": preview["checksum"]},
    )


def import_exam(
    client: TestClient,
    headers: dict[str, str],
    content: bytes | Path = VALID,
) -> dict[str, Any]:
    """Preview + confirm; returns the confirm body (exam_id, version_id, ...)."""
    r = upload(client, headers, content)
    assert r.status_code == 200, r.text
    r = confirm(client, headers, r.json())
    assert r.status_code == 201, r.text
    return r.json()  # type: ignore[no-any-return]


def delete_exams(db: Session, exam_ids: list[uuid.UUID]) -> None:
    """Remove test exams with their attempts, previews and orphan images."""
    db.rollback()
    for exam_id in exam_ids:
        db.exec(delete(ExamAttempt).where(col(ExamAttempt.exam_id) == exam_id))
        db.exec(
            delete(ExamImportPreview).where(col(ExamImportPreview.exam_id) == exam_id)
        )
        db.commit()
        exam = db.get(Exam, exam_id)
        if exam is not None:
            service.delete_exam(session=db, exam=exam)
    db.commit()


def delete_previews(db: Session, preview_ids: list[str]) -> None:
    db.rollback()
    ids = [uuid.UUID(p) for p in preview_ids]
    if ids:
        db.exec(delete(ExamImportPreview).where(col(ExamImportPreview.id).in_(ids)))
        db.commit()


def preview_ids(db: Session) -> set[uuid.UUID]:
    db.expire_all()
    return set(db.exec(select(ExamImportPreview.id)).all())
