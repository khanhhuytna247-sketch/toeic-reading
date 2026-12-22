# ruff: noqa: T201 - prints the output path
"""Generate the final report in the layout of the instructor's template.

Usage (from the repo root):
    uv run --project backend --with python-docx python docs/report/make_final_report.py
Output: docs/deliverables/BaoCao_TOEIC_Reading.docx

Template layout: Họ và tên / Mã sinh viên / Lớp, the red instruction line,
items 1-8 (screenshots + short description under each), "Đánh giá:" and the
8-criteria table, "The end". Name / student id / class are left for the
student to fill in.
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
import sys  # noqa: E402

OUT = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else ROOT / "docs" / "deliverables" / "BaoCao_TOEIC_Reading.docx"
)
FONT = "Times New Roman"

doc = Document()
for s in doc.sections:
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin = Cm(2.5), Cm(2)
    s.top_margin = s.bottom_margin = Cm(2)
normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(13)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.paragraph_format.space_after = Pt(4)
TEXT_WIDTH = 16.5  # cm


def para(text: str = "", *, bold=False, underline=False, color=None, size=None,
         align=None, indent=None, italic=False):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if indent is not None:
        p.paragraph_format.left_indent = Cm(indent)
    if text:
        r = p.add_run(text)
        r.bold, r.underline, r.italic = bold, underline, italic
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        if size:
            r.font.size = Pt(size)
    return p


def caption(text: str) -> None:
    para(text, italic=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER)


def picture(rel: str, width_cm: float, text: str) -> None:
    path = SHOTS / rel
    assert path.exists(), path
    doc.add_picture(str(path), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(text)


def no_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "nil")
        borders.append(e)
    tbl_pr.append(borders)


def phones(items: list[tuple[str, str]], width_cm: float = 4.9) -> None:
    """Phone screenshots side by side, 3 per row, in a borderless table."""
    for i in range(0, len(items), 3):
        row = items[i : i + 3]
        t = doc.add_table(rows=2, cols=len(row))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        no_borders(t)
        for j, (rel, text) in enumerate(row):
            p = t.cell(0, j).paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(SHOTS / rel), width=Cm(width_cm))
            c = t.cell(1, j).paragraphs[0]
            c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = c.add_run(text)
            r.italic = True
            r.font.size = Pt(10)
        para()


def describe(purpose: str, user: str, function: str, result: str) -> None:
    for label, text in (
        ("Mục đích", purpose),
        ("Người sử dụng", user),
        ("Chức năng", function),
        ("Kết quả", result),
    ):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Cm(1.6)
        p.add_run(f"{label}: ").bold = True
        p.add_run(text)


def item(n: int, title: str) -> None:
    p = para(f"{n}.  {title}", bold=True, indent=0.6)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.keep_with_next = True


# ------------------------------------------------------------------ header
for label in ("Họ và tên:", "Mã sinh viên:", "Lớp:"):
    para(label, bold=True, underline=True)
para(
    "Yêu cầu sinh viên chụp hình theo yêu cầu và mô tả ngắn gọn từng chức năng theo yêu cầu:",
    color="FF0000",
    underline=True,
)

# ------------------------------------------------------------------ 1
item(1, "Sơ đồ database")
para(
    "Cơ sở dữ liệu Microsoft SQL Server lưu đề thi theo cấu trúc phân cấp Exam → ExamVersion → "
    "ExamPart (Part 5/6/7) → QuestionGroup → Passage / Question → QuestionOption; bài làm lưu ở "
    "ExamAttempt và AttemptAnswer. Đề đã có lượt thi thì phiên bản bị khóa, chỉnh sửa tạo phiên bản "
    "mới nên kết quả cũ không thay đổi.",
    indent=0.6,
)
picture("database/erd.png", 8.2, "Hình 1. Sơ đồ quan hệ thực thể (ERD)")
describe(
    "thiết kế dữ liệu cho đề thi 100 câu (101–200), phiên bản đề và bài làm.",
    "nhóm phát triển, giảng viên chấm.",
    "khóa chính/khóa ngoại, ràng buộc mỗi câu có đúng 1 đáp án đúng, mỗi sinh viên chỉ 1 lượt đang làm.",
    "migration Alembic khớp mô hình (alembic check không phát hiện thay đổi).",
)

# ------------------------------------------------------------------ 2
item(2, "Hình ảnh giao diện thiết kế trên Figma / Google Stitch")
para(
    "Hai file Figma: TOEIC Teacher Dashboard (website giảng viên) và TOEIC Student Mobile (ứng dụng "
    "sinh viên), mỗi file có trang Screens, Components và Foundations (màu, kiểu chữ). Giao diện sản "
    "phẩm đã được làm lại theo các token của Foundations: navy #0B1F4B, xanh #2563EB, nền #F5F7FB, "
    "font Inter.",
    indent=0.6,
)
picture("figma/teacher-01-import-exam.png", 15.5, "Hình 2a. Figma – Teacher / Import Exam")
picture("figma/teacher-03-analytics.png", 13, "Hình 2b. Figma – Teacher / Analytics")
phones(
    [
        ("figma/student-01-exam-list.png", "Hình 2c. Exam List"),
        ("figma/student-02-exam-screen.png", "Hình 2d. Exam Screen"),
        ("figma/student-03-exam-result.png", "Hình 2e. Exam Result"),
    ],
    width_cm=4.3,
)
describe(
    "thống nhất bố cục, màu sắc và thành phần giao diện trước khi lập trình.",
    "nhóm phát triển, giảng viên.",
    "màn hình Import, Edit, Analytics (giảng viên) và Exam List, Exam Screen, Exam Result (sinh viên).",
    "sản phẩm dùng cùng màu, font, thẻ, nút, nhãn trạng thái với Figma. Một số thành phần minh họa "
    "trong Figma chưa có trong sản phẩm (đánh dấu câu, tab Part, điểm quy đổi /495, biểu đồ phân bố "
    "điểm, trang Students); sản phẩm hiển thị số câu đúng và tỷ lệ chính xác.",
)

# ------------------------------------------------------------------ 3
item(3, "Giao diện Giảng viên: Import đề thi")
picture("teacher/03-import-invalid.png", 15.5, "Hình 3a. File không hợp lệ bị từ chối, không lưu CSDL")
picture("teacher/04-import-preview.png", 15.5, "Hình 3b. Xem trước đề DEMO 100 câu (Part 5: 30, Part 6: 16, Part 7: 54)")
describe(
    "tạo đề thi từ file Word có gắn Tags thay vì nhập tay.",
    "giảng viên.",
    "chọn file .docx, kiểm tra toàn bộ thẻ và đáp án; có lỗi thì hủy toàn bộ và hiển thị lỗi; hợp lệ "
    "thì xem trước theo Part rồi mới xác nhận tạo đề.",
    "file lỗi không tạo dữ liệu; file hợp lệ hiển thị đủ 100 câu, thời gian 75 phút, 1 ảnh Part 7.",
)

# ------------------------------------------------------------------ 4
item(4, "Giao diện Giảng viên: Chỉnh sửa nội dung đề thi sau khi import")
picture("teacher/05-edit-exam.png", 15.5, "Hình 4a. Chi tiết đề, phiên bản, đáp án đúng tô xanh")
picture("teacher/06-edit-form.png", 15.5, "Hình 4b. Sửa thông tin đề: tên, mô tả, thời gian, giờ mở/đóng")
describe(
    "sửa lỗi nội dung, đáp án, thời gian sau khi import và kích hoạt ca thi.",
    "giảng viên.",
    "sửa thông tin đề, sửa từng câu hỏi; đề đã có lượt thi thì tạo phiên bản mới.",
    "bài làm và kết quả cũ được giữ nguyên khi đề được chỉnh sửa.",
)

# ------------------------------------------------------------------ 5
item(5, "Giao diện Giảng viên: Thống kê kết quả sau khi thi")
picture("teacher/07-analytics.png", 14, "Hình 5. Thống kê đề DEMO: lượt thi, số câu đúng TB, tỉ lệ đúng, Top 10 câu sai")
describe(
    "đánh giá kết quả lớp học và độ khó từng câu.",
    "giảng viên.",
    "tổng lượt thi, số câu đúng trung bình, tỉ lệ đúng trung bình, Top 10 câu sai nhiều nhất kèm Part "
    "và tỉ lệ sai.",
    "số liệu tính trực tiếp từ các lượt thi đã nộp; dữ liệu giả lập được gắn nhãn DEMO.",
)

# ------------------------------------------------------------------ 6
item(6, "Giao diện Users: Chọn lựa đề thi")
phones(
    [
        ("student/01-login-error.png", "Hình 6a. Đăng nhập (sai mật khẩu)"),
        ("student/02-exam-list.png", "Hình 6b. Danh sách đề"),
        ("student/08-list-in-progress.png", "Hình 6c. Bài đang làm dở"),
    ]
)
describe(
    "sinh viên chọn đề đang mở để làm bài.",
    "sinh viên.",
    "đăng nhập; xem tên đề, số câu, thời gian, giờ mở/đóng, trạng thái; bắt đầu, tiếp tục hoặc thi lại.",
    "chỉ đề đã xuất bản và còn mở mới bắt đầu được; bài dở được khôi phục.",
)

# ------------------------------------------------------------------ 7
item(7, "Giao diện Users: Làm bài thi")
phones(
    [
        ("student/03-part5.png", "Hình 7a. Part 5"),
        ("student/05-part6.png", "Hình 7b. Part 6 (chỗ trống)"),
        ("student/06-part7-image.png", "Hình 7c. Part 7 có hình"),
        ("student/04-navigator.png", "Hình 7d. Danh sách câu"),
        ("student/09-submit-confirm.png", "Hình 7e. Xác nhận nộp bài"),
    ]
)
describe(
    "làm bài thi TOEIC Reading 100 câu trên điện thoại.",
    "sinh viên.",
    "đồng hồ đếm ngược, cảnh báo 5 phút và 1 phút, chọn/đổi/hủy đáp án (lưu lên máy chủ, giữ khi mất "
    "mạng), chuyển câu, nộp bài; máy chủ tự nộp khi hết giờ hoặc đề đóng.",
    "chạy thật trên máy ảo Android với API thật (kiểm thử tích hợp đạt).",
)

# ------------------------------------------------------------------ 8
item(8, "Giao diện Users: Hiển thị kết quả bài thi")
phones(
    [
        ("student/10-result.png", "Hình 8a. Kết quả"),
        ("student/11-review.png", "Hình 8b. Xem lại & giải thích"),
        ("student/12-history.png", "Hình 8c. Lịch sử thi"),
    ]
)
describe(
    "sinh viên biết kết quả và học từ câu sai.",
    "sinh viên.",
    "số câu đúng/sai/bỏ qua, tỉ lệ chính xác, đáp án đúng và giải thích từng câu, lịch sử các lượt thi.",
    "kết quả do máy chủ chấm, không thay đổi sau khi nộp.",
)

# ------------------------------------------------------------------ evaluation
p = para("Đánh giá:", bold=True, underline=True)
p.paragraph_format.space_before = Pt(12)
p.paragraph_format.keep_with_next = True
rows = [
    ("1.", "File WORD TOEIC", "1"),
    ("2.", "Phân tích và thiết kế Cơ sở dữ liệu phù hợp với ứng dụng", "1"),
    ("3.", "Chức năng Upload file, tạo đề thi từ file word, kích hoạt ca thi", "1.5"),
    ("4.", "Chức năng cập nhật, chỉnh sửa nội dung đề thi", "0.5"),
    ("5.", "Chức năng hiển thị danh sách đề thi để users chọn, thống kê kết quả sau khi thi", "1"),
    ("6.", "Chức năng thi + Link thiết kế giao diện", "3"),
    ("7.", "Chức năng hiển thị kết quả thi", "1"),
    ("8.", "Giao diện đẹp, thân thiện người sử dụng", "1"),
]
widths = (Cm(1.3), Cm(10.7), Cm(1.6), Cm(2.9))
table = doc.add_table(rows=1, cols=4)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def fill_cell(cell, text, width, *, bold=False, center=False):
    cell.width = width
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = bold


for cell, text, w in zip(
    table.rows[0].cells,
    ("No", "Yêu cầu/Chức năng thực hiện", "Điểm", "Đã thực hiện (đánh dấu x)"),
    widths,
    strict=True,
):
    fill_cell(cell, text, w, bold=True, center=True)
    shade(cell, "BDD7EE")
for no, name, pts in rows:
    cells = table.add_row().cells
    fill_cell(cells[0], no, widths[0], bold=True)
    fill_cell(cells[1], name, widths[1])
    fill_cell(cells[2], pts, widths[2], center=True)
    fill_cell(cells[3], "x", widths[3], center=True)

end = para(align=WD_ALIGN_PARAGRAPH.CENTER)
end.paragraph_format.space_before = Pt(6)
end.add_run("■  The end")

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
