from datetime import UTC, datetime, timedelta

from app.models import Exam, ExamAttempt, ExamStatus, SubmitReason
from app.toeic.student_service import effective_end


def test_deadline_capped_by_close_at_reports_exam_closed() -> None:
    """An attempt started near close time gets deadline == close_at: the reason
    is the exam closing, not time up (found by the CP4 finalize_expired check)."""
    start = datetime(2026, 1, 1, 8, 0, tzinfo=UTC)
    close = start + timedelta(minutes=10)
    exam = Exam.model_construct(status=ExamStatus.PUBLISHED, close_at=close)
    attempt = ExamAttempt.model_construct(started_at=start, deadline_at=close)
    assert effective_end(attempt, exam, start) == (close, SubmitReason.EXAM_CLOSED)


def test_deadline_before_close_at_reports_time_up() -> None:
    start = datetime(2026, 1, 1, 8, 0, tzinfo=UTC)
    deadline = start + timedelta(minutes=10)
    exam = Exam.model_construct(
        status=ExamStatus.PUBLISHED, close_at=deadline + timedelta(minutes=1)
    )
    attempt = ExamAttempt.model_construct(started_at=start, deadline_at=deadline)
    assert effective_end(attempt, exam, start) == (deadline, SubmitReason.TIME_UP)
