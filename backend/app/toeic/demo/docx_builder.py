"""Build a tagged DOCX (docs/docx-format/TAGS.md) from a DEMO exam.

The seed script imports exactly this file through the real parser, so the
seeded exams and the sample DOCX for the website follow the same path.
"""

import io
import random
import re
from pathlib import Path

from docx import Document
from docx.document import Document as DocumentType
from docx.shared import Inches, Pt, RGBColor

from app.toeic.demo.model import DemoExam, Group, Passage, Q

IMAGES = Path(__file__).parent / "images"

PART_DIRECTIONS = {
    5: "Read each sentence. A word or phrase is missing in each one. Choose the "
    "best answer (A), (B), (C) or (D) to complete the sentence.",
    6: "Read the texts below. A word, phrase or sentence is missing in parts of "
    "each text. Choose the best answer (A), (B), (C) or (D) for each blank.",
    7: "Read the texts below, such as e-mails, notices, articles and forms. Each "
    "text or set of texts is followed by several questions. Choose the best "
    "answer (A), (B), (C) or (D) for each question.",
}

POSITIONS = ("[1]", "[2]", "[3]", "[4]")
_LOCAL_BLANK = re.compile(r"\{\{([1-9])\}\}")


def arrange(item: Q, seed: str) -> tuple[tuple[str, ...], str]:
    """Options with the correct one moved to a deterministic pseudo-random
    letter, so the answer key is spread over A-D (the content was written
    with the answer mostly first). Position questions keep their order."""
    if item.options == POSITIONS:
        return item.options, item.answer
    index = "ABCD".index(item.answer)
    correct = item.options[index]
    others = [o for i, o in enumerate(item.options) if i != index]
    target = random.Random(seed).randrange(4)
    options = (*others[:target], correct, *others[target:])
    return options, "ABCD"[target]


class _Writer:
    def __init__(self, prefix: str, key: str) -> None:
        self.doc: DocumentType = Document()
        self.prefix = prefix
        self.key = key
        style = self.doc.styles["Normal"]
        style.font.name = "Calibri"
        style.font.size = Pt(11)

    def tag(self, name: str, value: str = "") -> None:
        para = self.doc.add_paragraph()
        run = para.add_run(f"[{self.prefix}_{name}]")
        run.bold = True
        run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        if value:
            para.add_run(f" {value}")

    def text(self, value: str) -> None:
        self.doc.add_paragraph(value)

    def question(self, number: int, item: Q) -> None:
        options, answer = arrange(item, f"{self.key}-{number}")
        self.tag("Q", f"{number}. {item.stem}" if item.stem else f"{number}.")
        for label, option in zip("ABCD", options, strict=True):
            self.tag(label, option)
        self.tag("ANSWER", answer)
        self.tag("HINT", item.hint)
        if item.options == POSITIONS:
            # "[1]".."[4]" must stay in order
            self.tag("SHUFFLE_A", "NO")

    def passage(self, passage: Passage, first_number: int) -> None:
        if passage.image:
            self.tag("IMAGE", passage.title)
            self.doc.add_paragraph().add_run().add_picture(
                str(IMAGES / passage.image), width=Inches(6)
            )
            return
        self.tag("PASSAGE", passage.title)
        body = _LOCAL_BLANK.sub(
            lambda m: f"{{{{{first_number + int(m[1]) - 1}}}}}", passage.text
        )
        for line in body.split("\n"):
            self.text(line)
        self.tag("PASSAGE_END")

    def group(self, group: Group, first: int) -> int:
        last = first + len(group.questions) - 1
        self.tag("GROUP_START", group.kind)
        self.tag(
            "INSTRUCTION",
            f"Questions {first}-{last} refer to the following {group.refers_to}.",
        )
        for passage in group.passages:
            self.passage(passage, first)
        for offset, item in enumerate(group.questions):
            self.question(first + offset, item)
        self.tag("GROUP_END")
        return last + 1


def build_docx(exam: DemoExam, prefix: str = "MSSV", title: str | None = None) -> bytes:
    """Tagged DOCX of the exam: Part 5 = 101-130, Part 6 = 131-146,
    Part 7 = 147-200 (numbers follow the order of the content)."""
    w = _Writer(prefix, exam.key)
    w.tag("EXAM_START")
    w.tag("TITLE", title or exam.title)
    w.tag("DURATION", str(exam.duration_minutes))
    number = 101

    w.tag("PART", "5")
    w.tag("DIRECTIONS", PART_DIRECTIONS[5])
    for item in exam.part5:  # one STANDALONE group per question
        w.tag("GROUP_START", "STANDALONE")
        w.question(number, item)
        w.tag("GROUP_END")
        number += 1
    w.tag("PART_END")

    for part_number, groups in ((6, exam.part6), (7, exam.part7)):
        w.tag("PART", str(part_number))
        w.tag("DIRECTIONS", PART_DIRECTIONS[part_number])
        for group in groups:
            number = w.group(group, number)
        w.tag("PART_END")

    w.tag("EXAM_END")
    out = io.BytesIO()
    w.doc.save(out)
    return out.getvalue()
