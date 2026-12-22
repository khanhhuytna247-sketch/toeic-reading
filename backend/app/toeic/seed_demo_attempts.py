"""DEMO DATA ONLY: simulate submitted attempts so the analytics page has numbers.

Creates demo students (demo.student<N>@example.com) and random graded attempts
on the current version of an exam, without going through the student API.
Never run it on real data; remove them with --remove.

Usage (from backend/):
    uv run python -m app.toeic.seed_demo_attempts <exam_id> [count]
    uv run python -m app.toeic.seed_demo_attempts --remove
"""

import logging
import random
import secrets
import sys
import uuid
from datetime import UTC, datetime, timedelta

from sqlmodel import Session, col, delete, func, select

from app import crud
from app.core.db import engine
from app.models import (
    AttemptAnswer,
    AttemptStatus,
    ExamAttempt,
    Question,
    SubmitReason,
    User,
    UserCreate,
)
from app.toeic.service import DEMO_EMAIL_PREFIX, current_version

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DEMO_DOMAIN = "@example.com"
DEMO_PREFIX = DEMO_EMAIL_PREFIX


def demo_user(session: Session, n: int) -> User:
    email = f"{DEMO_PREFIX}{n}{DEMO_DOMAIN}"
    user = crud.get_user_by_email(session=session, email=email)
    if user:
        return user
    return crud.create_user(
        session=session,
        user_create=UserCreate(
            email=email,
            password=secrets.token_urlsafe(16),
            full_name=f"Sinh viên DEMO {n}",
        ),
    )


def seed(exam_id: uuid.UUID, count: int) -> None:
    with Session(engine) as session:
        version = current_version(session, exam_id)
        if version is None:
            raise SystemExit("Exam not found")
        questions = session.exec(
            select(Question).where(Question.exam_version_id == version.id)
        ).all()
        # Some questions are "harder" so the top-10 list is meaningful
        difficulty = {q.id: random.uniform(0.35, 0.9) for q in questions}
        for n in range(1, count + 1):
            user = demo_user(session, n)
            last = session.exec(
                select(func.max(ExamAttempt.attempt_no)).where(
                    ExamAttempt.user_id == user.id, ExamAttempt.exam_id == exam_id
                )
            ).one()
            started = datetime.now(UTC) - timedelta(minutes=random.randint(80, 600))
            attempt = ExamAttempt(
                exam_id=exam_id,
                exam_version_id=version.id,
                user_id=user.id,
                attempt_no=(last or 0) + 1,
                status=AttemptStatus.SUBMITTED,
                submit_reason=SubmitReason.USER,
                started_at=started,
                deadline_at=started + timedelta(minutes=75),
                submitted_at=started + timedelta(minutes=random.randint(20, 74)),
                total_questions=len(questions),
            )
            correct = wrong = skipped = 0
            answers = []
            for q in questions:
                right = next(o for o in q.options if o.is_correct)
                roll = random.random()
                if roll < 0.08:
                    selected, ok = None, None
                    skipped += 1
                elif roll < 0.08 + difficulty[q.id]:
                    selected, ok = right, True
                    correct += 1
                else:
                    selected = random.choice([o for o in q.options if not o.is_correct])
                    ok = False
                    wrong += 1
                answers.append(
                    AttemptAnswer(
                        attempt_id=attempt.id,
                        question_id=q.id,
                        selected_option_id=selected.id if selected else None,
                        correct_option_id=right.id,
                        is_correct=ok,
                        answered_at=attempt.submitted_at if selected else None,
                    )
                )
            attempt.correct_count, attempt.wrong_count = correct, wrong
            attempt.skipped_count = skipped
            session.add(attempt)
            session.add_all(answers)
        version.locked_at = version.locked_at or datetime.now(UTC)
        session.add(version)
        session.commit()
        logger.info(
            f"DEMO: created {count} submitted attempts on version {version.version_no}"
        )


def remove() -> None:
    with Session(engine) as session:
        users = session.exec(
            select(User).where(col(User.email).startswith(DEMO_PREFIX))
        ).all()
        for user in users:
            session.exec(delete(ExamAttempt).where(col(ExamAttempt.user_id) == user.id))
            session.delete(user)
        session.commit()
        logger.info(f"DEMO: removed {len(users)} demo students and their attempts")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--remove":
        remove()
    elif len(sys.argv) >= 2:
        seed(uuid.UUID(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 12)
    else:
        raise SystemExit(__doc__)
