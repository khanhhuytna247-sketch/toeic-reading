"""DEMO DATA ONLY: create / remove the 5 DEMO TOEIC Reading practice tests.

Every DEMO exam is built as a tagged DOCX (app/toeic/demo) and goes through
the real parser and the normal save + publish code. It is recognisable by
its title "[DEMO] ..." and by exam_version.source_filename
"demo-seed/<key>.docx" (no extra column needed).

Usage (from backend/, DEV or TEST database only):

    uv run python -m app.toeic.seed_demo_exams seed [--attempts N]
    uv run python -m app.toeic.seed_demo_exams remove [--force]
    uv run python -m app.toeic.seed_demo_exams reset [--force] [--attempts N]
    uv run python -m app.toeic.seed_demo_exams docx <folder> [--prefix MSSV]

seed   : creates the demo accounts (if missing) and every DEMO exam that does
         not exist yet (run it again: nothing is duplicated, nothing is
         overwritten), then publishes them (open now, no close time).
         --attempts N also simulates N submitted attempts per new exam for
         the analytics page (demo.student<N>@example.com accounts).
remove : deletes the DEMO exams with their attempts. Refused if a non-DEMO
         account has an attempt on them, unless --force.
docx   : writes the DOCX files (e.g. to import one through the website).

Demo accounts (development only): gv.demo@example.com (lecturer, superuser)
and sv.demo@example.com (student). Their passwords come from the environment
variables DEMO_TEACHER_PASSWORD / DEMO_STUDENT_PASSWORD; when unset, a random
password is generated and printed once. No password is stored in the code.
"""

import argparse
import logging
import os
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlmodel import Session, col, delete, select

from app import crud
from app.core.db import engine
from app.models import (
    Exam,
    ExamAttempt,
    ExamImportPreview,
    ExamVersion,
    User,
    UserCreate,
)
from app.toeic import seed_demo_attempts, service
from app.toeic.demo import all_exams
from app.toeic.demo.docx_builder import build_docx
from app.toeic.demo.model import DEMO_DESCRIPTION, DEMO_TITLE_PREFIX, DemoExam
from app.toeic.docx_parser import parse_docx

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

SEED_SOURCE_PREFIX = "demo-seed/"
# the sample DOCX written by `docx` (imported through the website)
SAMPLE_FILE_PREFIX = "TOEIC_Reading_DEMO_"
TEACHER_EMAIL = "gv.demo@example.com"
STUDENT_EMAIL = "sv.demo@example.com"


def seed_source(exam: DemoExam) -> str:
    return f"{SEED_SOURCE_PREFIX}{exam.key}.docx"


def sample_filename(exam: DemoExam) -> str:
    return f"{SAMPLE_FILE_PREFIX}{exam.key.replace('-', '_').title()}.docx"


def demo_exam_ids(session: Session) -> list[uuid.UUID]:
    """Exams created by this script, or imported from its sample DOCX."""
    rows = session.exec(
        select(ExamVersion.exam_id, ExamVersion.source_filename, Exam.title)
        .join(Exam, col(Exam.id) == col(ExamVersion.exam_id))
        .where(
            col(ExamVersion.source_filename).startswith(SEED_SOURCE_PREFIX)
            | col(ExamVersion.source_filename).startswith(SAMPLE_FILE_PREFIX)
        )
    ).all()
    return sorted(
        {
            exam_id
            for exam_id, source, title in rows
            if (source or "").startswith(SEED_SOURCE_PREFIX)
            or title.startswith(DEMO_TITLE_PREFIX)
        }
    )


def ensure_account(session: Session, email: str, *, superuser: bool, env: str) -> User:
    user = crud.get_user_by_email(session=session, email=email)
    if user:
        return user
    password = os.environ.get(env)
    generated = not password
    password = password or secrets.token_urlsafe(12)
    user = crud.create_user(
        session=session,
        user_create=UserCreate(
            email=email,
            password=password,
            full_name="Giảng viên DEMO" if superuser else "Sinh viên DEMO",
            is_superuser=superuser,
        ),
    )
    if generated:
        logger.info(f"DEMO account {email} created, password (shown once): {password}")
    else:
        logger.info(f"DEMO account {email} created (password from {env})")
    return user


def _existing(session: Session, exam: DemoExam) -> uuid.UUID | None:
    return session.exec(
        select(ExamVersion.exam_id).where(
            ExamVersion.source_filename == seed_source(exam)
        )
    ).first()


def create_exam(session: Session, exam: DemoExam, owner: User) -> Exam:
    data = build_docx(exam)
    result = parse_docx(data)
    if not result.ok:
        problems = "; ".join(f"line {e.line}: {e.message}" for e in result.errors)
        raise SystemExit(f"DEMO exam {exam.key} is invalid: {problems}")
    saved, _ = service.save_parsed_exam(
        session=session,
        parsed=result.exam,
        filename=seed_source(exam),
        data=data,
        user_id=owner.id,
    )
    saved.description = DEMO_DESCRIPTION
    session.add(saved)
    session.commit()
    return service.publish_exam(
        session=session,
        exam=saved,
        open_at=datetime.now(UTC) - timedelta(minutes=1),
        close_at=None,
    )


def seed(attempts: int = 0) -> None:
    with Session(engine) as session:
        teacher = ensure_account(
            session, TEACHER_EMAIL, superuser=True, env="DEMO_TEACHER_PASSWORD"
        )
        ensure_account(
            session, STUDENT_EMAIL, superuser=False, env="DEMO_STUDENT_PASSWORD"
        )
        for exam in all_exams():
            existing = _existing(session, exam)
            if existing is not None:
                logger.info(f"{exam.title}: already exists ({existing}), skipped")
                continue
            created = create_exam(session, exam, teacher)
            logger.info(f"{exam.title}: created and published ({created.id})")
            if attempts:
                seed_demo_attempts.seed(created.id, attempts)


def remove(force: bool = False) -> None:
    with Session(engine) as session:
        exam_ids = demo_exam_ids(session)
        if not exam_ids:
            logger.info("No DEMO exam to remove")
            return
        others = session.exec(
            select(User.email)
            .join(ExamAttempt, col(ExamAttempt.user_id) == col(User.id))
            .where(
                col(ExamAttempt.exam_id).in_(exam_ids),
                ~col(User.email).startswith(seed_demo_attempts.DEMO_PREFIX),
                col(User.email) != STUDENT_EMAIL,
            )
            .distinct()
        ).all()
        if others and not force:
            raise SystemExit(
                "Refused: non-DEMO accounts have attempts on DEMO exams "
                f"({', '.join(others)}). Use --force to delete them anyway."
            )
        for exam_id in exam_ids:
            session.exec(delete(ExamAttempt).where(col(ExamAttempt.exam_id) == exam_id))
            session.exec(
                delete(ExamImportPreview).where(
                    col(ExamImportPreview.exam_id) == exam_id
                )
            )
            session.commit()
            exam = session.get(Exam, exam_id)
            if exam is not None:
                logger.info(f"Removing {exam.title} ({exam_id})")
                service.delete_exam(session=session, exam=exam)


def write_docx(folder: Path, prefix: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for exam in all_exams():
        path = folder / sample_filename(exam)
        path.write_bytes(
            build_docx(exam, prefix=prefix, title=f"{exam.title} (import DOCX)")
        )
        logger.info(f"Wrote {path}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="DEMO DATA ONLY: create / remove the DEMO practice tests."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_seed = sub.add_parser("seed")
    p_seed.add_argument("--attempts", type=int, default=0)
    p_remove = sub.add_parser("remove")
    p_remove.add_argument("--force", action="store_true")
    p_reset = sub.add_parser("reset")
    p_reset.add_argument("--force", action="store_true")
    p_reset.add_argument("--attempts", type=int, default=0)
    p_docx = sub.add_parser("docx")
    p_docx.add_argument("folder", type=Path)
    p_docx.add_argument("--prefix", default="MSSV")
    args = parser.parse_args(argv)

    if args.command == "seed":
        seed(args.attempts)
    elif args.command == "remove":
        remove(args.force)
    elif args.command == "reset":
        remove(args.force)
        seed(args.attempts)
    else:
        write_docx(args.folder, args.prefix)


if __name__ == "__main__":
    main()
