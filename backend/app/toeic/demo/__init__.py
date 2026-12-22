"""DEMO DATA ONLY: original TOEIC Reading practice tests for demos and tests.

The content was written for this project (not copied from real TOEIC tests).
Every exam built from it is titled "[DEMO] ..." and its version has
source_filename "demo-seed/<key>.docx", so it can never be mistaken for, or
mixed up with, a lecturer's real exam. See app/toeic/seed_demo_exams.py.
"""

from app.toeic.demo.model import DemoExam


def all_exams() -> list[DemoExam]:
    from app.toeic.demo import exam_1, exam_2, exam_3, exam_4, exam_5

    return [m.EXAM for m in (exam_1, exam_2, exam_3, exam_4, exam_5)]
