"""Structure of a DEMO practice test (built into a tagged DOCX, see TAGS.md)."""

from dataclasses import dataclass

DEMO_TITLE_PREFIX = "[DEMO]"
DEMO_DESCRIPTION = (
    "DỮ LIỆU DEMO – đề luyện tập nguyên bản do nhóm tự soạn, KHÔNG phải đề thi "
    "TOEIC thật. Chỉ dùng để demo và kiểm thử hệ thống."
)


@dataclass(frozen=True)
class Q:
    """One question. Part 6 questions have an empty stem."""

    stem: str
    options: tuple[str, str, str, str]
    answer: str  # "A".."D"
    hint: str  # explanation shown after submission


@dataclass(frozen=True)
class Passage:
    title: str
    # paragraphs separated by "\n"; Part 6 blanks are {{1}}..{{4}} (numbered
    # inside the group, turned into the real question numbers when built)
    text: str = ""
    image: str | None = None  # file in app/toeic/demo/images (image only)


@dataclass(frozen=True)
class Group:
    kind: str  # TEXT_COMPLETION, SINGLE_PASSAGE, DOUBLE_PASSAGE, TRIPLE_PASSAGE
    refers_to: str  # "e-mail" -> "Questions 147-148 refer to the following e-mail."
    passages: tuple[Passage, ...]
    questions: tuple[Q, ...]


@dataclass(frozen=True)
class DemoExam:
    key: str  # stable id of the demo exam (seed idempotence)
    title: str
    part5: tuple[Q, ...]
    part6: tuple[Group, ...]
    part7: tuple[Group, ...]
    duration_minutes: int = 75


def q(stem: str, a: str, b: str, c: str, d: str, answer: str, hint: str) -> Q:
    return Q(stem, (a, b, c, d), answer, hint)


def blank(a: str, b: str, c: str, d: str, answer: str, hint: str) -> Q:
    """Part 6 question (the blank is in the passage)."""
    return Q("", (a, b, c, d), answer, hint)
