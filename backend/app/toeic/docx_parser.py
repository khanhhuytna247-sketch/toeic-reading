"""Read a tagged TOEIC Reading DOCX (format: docs/docx-format/TAGS.md).

parse_docx() never touches the database: it returns the parsed exam together
with every error and warning found, so the caller can refuse the whole file.

The document body is read in order (paragraphs and tables). Pictures embedded
in a paragraph are attached by position only:
- inside [.._PASSAGE] ... [.._PASSAGE_END]: the picture of that passage;
- right after [.._IMAGE] (same paragraph or the following empty paragraphs,
  before the next tag): a picture passage of the current group.
A picture anywhere else is an error rather than a guess, so it can never be
attached to the wrong part / group / passage.
"""

import hashlib
import re
from dataclasses import dataclass, field
from io import BytesIO
from typing import Any

from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

TAG_RE = re.compile(r"^\[(?P<prefix>[^\]\s_]+)_(?P<name>[A-Z_]+)\]\s*(?P<value>.*)$")
QUESTION_RE = re.compile(r"^(?P<number>\d+)\s*\.?\s*(?P<stem>.*)$")
RANGE_RE = re.compile(r"Questions?\s+(\d+)\s*[-–]\s*(\d+)", re.IGNORECASE)
BLANK_RE = re.compile(r"\{\{(\d+)\}\}")

KNOWN_TAGS = {
    "EXAM_START", "EXAM_END", "TITLE", "DURATION", "PART", "PART_END",
    "DIRECTIONS", "GROUP_START", "GROUP_END", "INSTRUCTION", "PASSAGE",
    "PASSAGE_END", "IMAGE", "Q", "A", "B", "C", "D", "ANSWER", "HINT",
    "SHUFFLE_Q", "SHUFFLE_A",
}  # fmt: skip
GROUP_TYPES = {
    5: {"STANDALONE": (0, 0)},
    6: {"TEXT_COMPLETION": (1, 1)},
    7: {"SINGLE_PASSAGE": (1, 1), "DOUBLE_PASSAGE": (2, 2), "TRIPLE_PASSAGE": (3, 3)},
}  # allowed group types per part with (min, max) number of passages

MAX_IMAGE_BYTES = 5 * 1024 * 1024
IMAGE_SIGNATURES = (
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"GIF87a", "image/gif"),
    (b"GIF89a", "image/gif"),
)


def sniff_image_type(data: bytes) -> str | None:
    """Content type from the file signature (never from the file name)."""
    for signature, content_type in IMAGE_SIGNATURES:
        if data.startswith(signature):
            return content_type
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


@dataclass
class ExtractedImage:
    data: bytes
    content_type: str

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


@dataclass
class RawImage:
    """A picture found in a paragraph; data is None for a linked picture."""

    data: bytes | None


@dataclass
class DocItem:
    """One element of the document body, in order."""

    text: str = ""
    images: list[RawImage] = field(default_factory=list)
    is_table: bool = False


@dataclass
class ImportIssue:
    line: int | None
    message: str
    question: int | None = None


@dataclass
class ParsedPassage:
    title: str
    lines: list[str] = field(default_factory=list)
    image: ExtractedImage | None = None
    # line of an [.._IMAGE] tag that still waits for its picture
    image_tag_line: int | None = None

    @property
    def content(self) -> str | None:
        text = "\n".join(self.lines).strip()
        return text or None


@dataclass
class ParsedQuestion:
    number: int
    stem: str | None
    line: int
    options: dict[str, str] = field(default_factory=dict)
    answer: str | None = None
    hint: str | None = None
    shuffle_options: bool = True


@dataclass
class ParsedGroup:
    group_type: str
    line: int
    instruction: str | None = None
    allow_shuffle: bool = True
    passages: list[ParsedPassage] = field(default_factory=list)
    questions: list[ParsedQuestion] = field(default_factory=list)


@dataclass
class ParsedPart:
    number: int
    line: int
    directions: str | None = None
    groups: list[ParsedGroup] = field(default_factory=list)


@dataclass
class ParsedExam:
    title: str | None = None
    duration_minutes: int | None = None
    shuffle_questions: bool = True
    tag_prefix: str | None = None
    parts: list[ParsedPart] = field(default_factory=list)

    @property
    def questions(self) -> list[ParsedQuestion]:
        return [q for p in self.parts for g in p.groups for q in g.questions]

    @property
    def image_passages(self) -> list[ParsedPassage]:
        """Passages with a picture, in document order (stable for one file)."""
        return [
            ps
            for p in self.parts
            for g in p.groups
            for ps in g.passages
            if ps.image is not None
        ]


@dataclass
class ParseResult:
    exam: ParsedExam
    errors: list[ImportIssue]
    warnings: list[ImportIssue]

    @property
    def ok(self) -> bool:
        return not self.errors


def _yes_no(value: str) -> bool | None:
    v = value.strip().upper()
    return (
        True
        if v in {"YES", "Y", "TRUE", "1"}
        else False
        if v in {"NO", "N", "FALSE", "0"}
        else None
    )


def parse_docx(data: bytes) -> ParseResult:
    try:
        document = Document(BytesIO(data))
    except Exception:
        exam = ParsedExam()
        return ParseResult(exam, [ImportIssue(None, "File không phải DOCX hợp lệ")], [])
    items: list[DocItem] = []
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            items.append(
                DocItem(
                    text=Paragraph(child, document).text,
                    images=_paragraph_images(child, document.part),
                )
            )
        elif child.tag == qn("w:tbl"):
            items.append(DocItem(is_table=True))
    return parse_items(items)


def _paragraph_images(element: Any, part: Any) -> list[RawImage]:
    """Pictures of one paragraph, in order (DrawingML and legacy VML)."""
    images: list[RawImage] = []
    blips = element.findall(".//" + qn("a:blip"))
    vml = element.findall(".//{urn:schemas-microsoft-com:vml}imagedata")
    for node, attribute in [(b, qn("r:embed")) for b in blips] + [
        (v, qn("r:id")) for v in vml
    ]:
        rel_id = node.get(attribute)
        related = part.related_parts.get(rel_id) if rel_id else None
        images.append(RawImage(data=getattr(related, "blob", None)))
    return images


def parse_paragraphs(paragraphs: list[str]) -> ParseResult:
    """Text-only entry point (paragraph texts, no pictures)."""
    return parse_items([DocItem(text=t) for t in paragraphs])


def parse_items(items: list[DocItem]) -> ParseResult:  # noqa: C901
    exam = ParsedExam()
    errors: list[ImportIssue] = []
    warnings: list[ImportIssue] = []
    seen_start = seen_end = False
    part: ParsedPart | None = None
    group: ParsedGroup | None = None
    passage: ParsedPassage | None = None
    question: ParsedQuestion | None = None
    # passage created by [.._IMAGE] outside a PASSAGE, waiting for its picture
    pending_image: ParsedPassage | None = None

    def err(line: int | None, msg: str, q: ParsedQuestion | None = None) -> None:
        errors.append(ImportIssue(line, msg, q.number if q else None))

    def missing_picture(target: ParsedPassage) -> None:
        err(
            target.image_tag_line,
            "Thẻ IMAGE không có ảnh đi kèm: chèn ảnh (Insert > Pictures) ngay sau thẻ, "
            "không dùng đường dẫn tới file trên máy",
        )

    def attach_images(raw_images: list[RawImage], line: int) -> None:
        if not raw_images or not seen_start or seen_end:
            return  # pictures outside the exam (e.g. a logo) are ignored
        for raw in raw_images:
            target = pending_image or passage
            if target is None:
                err(
                    line,
                    "Ảnh nằm ngoài PASSAGE và không đi sau thẻ IMAGE: "
                    "không xác định được ảnh thuộc bài đọc nào",
                )
                continue
            if target.image is not None:
                err(
                    line,
                    f"Bài đọc “{target.title}” đã có ảnh; mỗi bài đọc chỉ chứa 1 ảnh "
                    "(tách thành nhiều PASSAGE / IMAGE)",
                )
                continue
            if raw.data is None:
                err(
                    line, "Ảnh liên kết tới file bên ngoài: hãy nhúng ảnh vào file Word"
                )
                continue
            content_type = sniff_image_type(raw.data)
            if content_type is None:
                err(line, "Định dạng ảnh không hỗ trợ (chỉ PNG, JPEG, GIF, WEBP)")
                continue
            if len(raw.data) > MAX_IMAGE_BYTES:
                err(
                    line,
                    f"Ảnh quá lớn ({len(raw.data) // 1024} KB, tối đa {MAX_IMAGE_BYTES // 1024 // 1024} MB)",
                )
                continue
            target.image = ExtractedImage(data=raw.data, content_type=content_type)

    line_no = 0
    for item in items:
        if item.is_table:
            if seen_start and not seen_end:
                err(
                    line_no or None,
                    f"Bảng (table) sau đoạn {line_no} chưa được hỗ trợ: "
                    "chuyển nội dung bảng thành văn bản hoặc ảnh",
                )
            continue
        line_no += 1
        # finally: pictures of this paragraph are attached after its tag is
        # handled, also when the branch below ends with `continue`
        try:
            text = item.text.strip()
            if not text:
                continue
            m = TAG_RE.match(text)
            if not m:
                if passage is not None:
                    passage.lines.append(text)
                elif seen_start and not seen_end:
                    err(line_no, f"Nội dung không có thẻ: “{text[:60]}”")
                continue

            prefix, name, value = m["prefix"], m["name"], m["value"].strip()
            if exam.tag_prefix is None:
                exam.tag_prefix = prefix
            elif prefix != exam.tag_prefix:
                err(
                    line_no,
                    f"Mã sinh viên trong thẻ [{prefix}_{name}] khác với [{exam.tag_prefix}_...]",
                )
            if name not in KNOWN_TAGS:
                err(line_no, f"Thẻ không hợp lệ: [{prefix}_{name}]")
                continue
            if name == "EXAM_START":
                if seen_start:
                    err(line_no, "EXAM_START xuất hiện nhiều lần")
                seen_start = True
                continue
            if not seen_start:
                err(line_no, f"Thẻ [{prefix}_{name}] nằm trước EXAM_START")
                continue
            if seen_end:
                err(line_no, f"Thẻ [{prefix}_{name}] nằm sau EXAM_END")
                continue
            if passage is not None and name not in {"PASSAGE_END", "IMAGE"}:
                err(
                    line_no,
                    f"Bài đọc “{passage.title}” chưa được đóng bằng PASSAGE_END",
                )
                passage = None
            if pending_image is not None:
                # the picture of an [.._IMAGE] tag must come before the next tag
                if pending_image.image is None:
                    missing_picture(pending_image)
                pending_image = None

            if name == "TITLE":
                exam.title = value or None
            elif name == "DURATION":
                if value.isdigit() and int(value) > 0:
                    exam.duration_minutes = int(value)
                else:
                    err(line_no, f"DURATION phải là số phút > 0, nhận được “{value}”")
            elif name == "SHUFFLE_Q":
                flag = _yes_no(value)
                if flag is None:
                    err(line_no, "SHUFFLE_Q chỉ nhận YES hoặc NO")
                elif group is not None:
                    group.allow_shuffle = flag
                else:
                    exam.shuffle_questions = flag
            elif name == "PART":
                if part is not None:
                    err(line_no, f"Part {part.number} chưa được đóng bằng PART_END")
                if value not in {"5", "6", "7"}:
                    err(line_no, f"Part chỉ được là 5, 6 hoặc 7, nhận được “{value}”")
                    part = None
                    continue
                number = int(value)
                if any(p.number >= number for p in exam.parts):
                    err(line_no, f"Part {number} bị trùng hoặc sai thứ tự")
                part = ParsedPart(number=number, line=line_no)
                exam.parts.append(part)
            elif name == "DIRECTIONS":
                if part is None:
                    err(line_no, "DIRECTIONS phải nằm trong một Part")
                else:
                    part.directions = value or None
            elif name == "PART_END":
                if part is None:
                    err(line_no, "PART_END không có PART tương ứng")
                if group is not None:
                    err(line_no, "Nhóm câu hỏi chưa được đóng bằng GROUP_END")
                    group = None
                part = question = None
            elif name == "GROUP_START":
                if part is None:
                    err(line_no, "GROUP_START phải nằm trong một Part")
                    continue
                if group is not None:
                    err(line_no, "Nhóm trước chưa được đóng bằng GROUP_END")
                allowed = GROUP_TYPES[part.number]
                if value not in allowed:
                    err(
                        line_no,
                        f"Part {part.number} chỉ cho phép nhóm {', '.join(allowed)}; nhận được “{value}”",
                    )
                group = ParsedGroup(group_type=value, line=line_no)
                part.groups.append(group)
                question = None
            elif name == "GROUP_END":
                if group is None:
                    err(line_no, "GROUP_END không có GROUP_START tương ứng")
                group = question = None
            elif name == "INSTRUCTION":
                if group is None:
                    err(line_no, "INSTRUCTION phải nằm trong một nhóm câu hỏi")
                else:
                    group.instruction = value or None
            elif name == "PASSAGE":
                if group is None:
                    err(line_no, "PASSAGE phải nằm trong một nhóm câu hỏi")
                    continue
                passage = ParsedPassage(title=value or "Passage")
                group.passages.append(passage)
            elif name == "IMAGE":
                if group is None:
                    err(line_no, "IMAGE phải nằm trong một nhóm câu hỏi")
                elif passage is not None:
                    # picture of the open passage, anywhere before PASSAGE_END
                    passage.image_tag_line = line_no
                else:
                    pending_image = ParsedPassage(
                        title=value or "Image", image_tag_line=line_no
                    )
                    group.passages.append(pending_image)
            elif name == "PASSAGE_END":
                if passage is None:
                    err(line_no, "PASSAGE_END không có PASSAGE tương ứng")
                elif passage.image_tag_line is not None and passage.image is None:
                    missing_picture(passage)
                passage = None
            elif name == "Q":
                if group is None:
                    err(line_no, "Câu hỏi phải nằm trong một nhóm (GROUP_START)")
                    continue
                qm = QUESTION_RE.match(value)
                if not qm:
                    err(
                        line_no,
                        f"Câu hỏi phải bắt đầu bằng số thứ tự, nhận được “{value[:40]}”",
                    )
                    question = None
                    continue
                question = ParsedQuestion(
                    number=int(qm["number"]),
                    stem=qm["stem"].strip() or None,
                    line=line_no,
                )
                group.questions.append(question)
            elif name in {"A", "B", "C", "D", "ANSWER", "HINT", "SHUFFLE_A"}:
                if question is None:
                    err(line_no, f"Thẻ {name} phải nằm sau một câu hỏi [..._Q]")
                    continue
                if name in {"A", "B", "C", "D"}:
                    if name in question.options:
                        err(line_no, f"Đáp án {name} bị lặp", question)
                    if not value:
                        err(line_no, f"Đáp án {name} để trống", question)
                    question.options[name] = value
                elif name == "ANSWER":
                    if question.answer is not None:
                        err(line_no, "Câu hỏi có nhiều hơn một ANSWER", question)
                    question.answer = value.upper() or None
                elif name == "HINT":
                    question.hint = value or None
                else:
                    flag = _yes_no(value)
                    if flag is None:
                        err(line_no, "SHUFFLE_A chỉ nhận YES hoặc NO", question)
                    else:
                        question.shuffle_options = flag
            elif name == "EXAM_END":
                if part is not None:
                    err(line_no, f"Part {part.number} chưa được đóng bằng PART_END")
                seen_end = True
        finally:
            attach_images(item.images, line_no)

    if pending_image is not None and pending_image.image is None:
        missing_picture(pending_image)

    # ---- whole-file checks -------------------------------------------------
    if not seen_start:
        err(None, "Thiếu thẻ EXAM_START")
    if not seen_end:
        err(None, "Thiếu thẻ EXAM_END")
    if seen_start and not exam.title:
        err(None, "Thiếu thẻ TITLE (tên đề)")
    if seen_start and exam.duration_minutes is None:
        err(None, "Thiếu thẻ DURATION (thời gian làm bài)")
    if seen_start and not exam.parts:
        err(None, "Đề không có Part nào")

    previous: int | None = None
    for p in exam.parts:
        if not p.groups:
            err(p.line, f"Part {p.number} không có câu hỏi")
        part_numbers: list[int] = []
        for g in p.groups:
            limits = GROUP_TYPES[p.number].get(g.group_type)
            if limits and not limits[0] <= len(g.passages) <= limits[1]:
                lo, hi = limits
                need = str(lo) if lo == hi else f"{lo}-{hi}"
                err(
                    g.line,
                    f"Nhóm {g.group_type} (Part {p.number}) cần {need} bài đọc, đang có {len(g.passages)}",
                )
            if not g.questions:
                err(g.line, "Nhóm câu hỏi không có câu hỏi nào")
                continue
            if g.group_type == "STANDALONE" and len(g.questions) != 1:
                err(g.line, "Mỗi nhóm STANDALONE (Part 5) chỉ chứa 1 câu hỏi")
            for q in g.questions:
                missing = [label for label in "ABCD" if label not in q.options]
                if missing:
                    err(q.line, f"Câu {q.number} thiếu đáp án {', '.join(missing)}", q)
                if q.answer is None:
                    err(q.line, f"Câu {q.number} thiếu đáp án đúng (ANSWER)", q)
                elif q.answer not in "ABCD" or len(q.answer) != 1:
                    err(
                        q.line,
                        f"Câu {q.number}: ANSWER phải là A, B, C hoặc D (nhận “{q.answer}”)",
                        q,
                    )
                if p.number != 6 and not q.stem:
                    err(
                        q.line,
                        f"Câu {q.number} (Part {p.number}) thiếu nội dung câu hỏi",
                        q,
                    )
                if not q.hint:
                    warnings.append(
                        ImportIssue(
                            q.line, f"Câu {q.number} chưa có gợi ý (HINT)", q.number
                        )
                    )
                if previous is not None and q.number <= previous:
                    err(
                        q.line,
                        f"Số thứ tự câu {q.number} bị trùng hoặc nhỏ hơn câu trước ({previous})",
                        q,
                    )
                elif part_numbers and q.number != part_numbers[-1] + 1:
                    err(
                        q.line,
                        f"Số thứ tự không liên tục: sau câu {part_numbers[-1]} là câu {q.number}",
                        q,
                    )
                previous = q.number
                part_numbers.append(q.number)
            numbers = [q.number for q in g.questions]
            if g.instruction and (rm := RANGE_RE.search(g.instruction)):
                lo, hi = int(rm[1]), int(rm[2])
                if (lo, hi) != (min(numbers), max(numbers)):
                    err(
                        g.line,
                        f"INSTRUCTION ghi câu {lo}-{hi} nhưng nhóm chứa câu {min(numbers)}-{max(numbers)}",
                    )
            if p.number == 6:
                blanks = sorted(
                    int(b)
                    for ps in g.passages
                    for b in BLANK_RE.findall(ps.content or "")
                )
                if blanks != sorted(numbers):
                    err(
                        g.line,
                        f"Chỗ trống trong bài đọc Part 6 {blanks} không khớp với câu hỏi {numbers}",
                    )
            elif p.number == 7 and not g.instruction:
                warnings.append(ImportIssue(g.line, "Nhóm Part 7 chưa có INSTRUCTION"))
    return ParseResult(exam=exam, errors=errors, warnings=warnings)
