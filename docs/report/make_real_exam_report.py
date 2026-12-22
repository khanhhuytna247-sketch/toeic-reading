# ruff: noqa: T201 - prints the output path
"""Generate the report with the REAL exam (Reading v03) in the template layout.

Usage (from the repo root):
    uv run --project backend --with python-docx python docs/report/make_real_exam_report.py
Output: docs/deliverables/BaoCao_TOEIC_Reading_Real_Exam.docx (gitignored:
it shows the copyrighted test; screenshots in docs/screenshots/real_exam/)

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
    else ROOT / "docs" / "deliverables" / "BaoCao_TOEIC_Reading_Real_Exam.docx"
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


R = "real_exam/"

# ------------------------------------------------------------------ 3
item(3, "Giao diện Giảng viên: Import đề thi")
para(
    "Đề sử dụng: đề TOEIC Reading thật \"Test 3\" (file Reading v03, bản scan 29 trang, Part 5–7, "
    "100 câu). Đề được chuyển sang DOCX theo bộ thẻ TAGS.md: Part 5–6 chép thành văn bản, bài đọc "
    "Part 7 cắt nguyên ảnh từ bản scan (23 ảnh). Parser của hệ thống kiểm tra: 0 lỗi, 100 câu "
    "(30/16/54), câu 101–200 liên tục, mỗi câu đủ 4 lựa chọn và 1 đáp án. Đề gốc không có đáp án; "
    "đáp án do nhóm tự giải từng câu, có giải thích, chưa đối chiếu đáp án chính thức.",
    indent=0.6,
)
picture(R + "t03-import-selected.png", 15.5, "Hình 3a. Chọn file DOCX đề thật (5 MB, giới hạn 10 MB)")
picture(R + "t04-preview-summary.png", 15.5, "Hình 3b. Xem trước: 100 câu, 75 phút, 23 ảnh, Part 5: 30 – Part 6: 16 – Part 7: 54")
picture(R + "t06-preview-part6.png", 15.5, "Hình 3c. Xem trước Part 6: chỗ trống (131)–(134) trong bài đọc")
picture(R + "t07-preview-part7.png", 15.5, "Hình 3d. Xem trước Part 7: bài đọc dạng ảnh, đáp án đúng tô xanh, gợi ý")
picture(R + "t08-imported.png", 15.5, "Hình 3e. Xác nhận tạo đề: đề được lưu ở trạng thái Nháp")
describe(
    "tạo đề thi từ file Word có gắn Tags thay vì nhập tay.",
    "giảng viên.",
    "chọn file .docx, máy chủ kiểm tra toàn bộ thẻ, số câu, đáp án, ảnh; có lỗi thì hủy toàn bộ; hợp lệ "
    "thì xem trước theo từng Part rồi mới xác nhận tạo đề.",
    "đề thật được import qua website (Microsoft Edge), đủ 100 câu và 23 ảnh bài đọc.",
)

# ------------------------------------------------------------------ 4
item(4, "Giao diện Giảng viên: Chỉnh sửa nội dung đề thi sau khi import")
picture(R + "t09-edit-form.png", 15.5, "Hình 4a. Sửa thông tin đề: ghi chú trạng thái đáp án vào mô tả")
picture(R + "t10-exam-detail.png", 15.5, "Hình 4b. Chi tiết đề sau khi lưu: phiên bản, câu hỏi, đáp án đúng")
picture(R + "t11-publish-dialog.png", 15.5, "Hình 4c. Xuất bản đề (kích hoạt ca thi)")
describe(
    "sửa thông tin/nội dung sau khi import và kích hoạt ca thi.",
    "giảng viên.",
    "sửa tên, mô tả, thời gian, giờ mở/đóng, từng câu hỏi; xuất bản hoặc đóng đề; đề đã có lượt thi thì "
    "sửa sẽ tạo phiên bản mới.",
    "mô tả đề được cập nhật, đề chuyển sang trạng thái Đã xuất bản.",
)

# ------------------------------------------------------------------ 5
item(5, "Giao diện Giảng viên: Thống kê kết quả sau khi thi")
picture(R + "t12-published.png", 15.5, "Hình 5a. Danh sách đề: đề thật đã xuất bản (dữ liệu DEMO cũ đã được dọn)")
picture(R + "t13-statistics.png", 14, "Hình 5b. Thống kê đề thật: 1 lượt thi kiểm thử, 8/100 câu đúng")
describe(
    "đánh giá kết quả lớp học và độ khó từng câu.",
    "giảng viên.",
    "tổng lượt thi, số câu đúng trung bình, tỉ lệ đúng trung bình, Top 10 câu sai nhiều nhất.",
    "số liệu tính trực tiếp từ CSDL. Tại thời điểm chụp chỉ có 1 lượt thi KIỂM THỬ (tài khoản thử "
    "nghiệm), không có câu sai nên bảng Top 10 trống; đây không phải kết quả của sinh viên thật.",
)

# ------------------------------------------------------------------ 6
item(6, "Giao diện Users: Chọn lựa đề thi")
phones(
    [
        (R + "s01-login.png", "Hình 6a. Đăng nhập"),
        (R + "s02-exam-list.png", "Hình 6b. Danh sách đề"),
        (R + "s03-start-dialog.png", "Hình 6c. Xác nhận bắt đầu"),
    ]
)
describe(
    "sinh viên chọn đề đang mở để làm bài.",
    "sinh viên (ảnh chụp bằng tài khoản thử nghiệm).",
    "đăng nhập; xem tên đề, số câu, thời gian, giờ mở/đóng, trạng thái; bắt đầu, tiếp tục hoặc thi lại.",
    "đề thật vừa xuất bản xuất hiện trong danh sách và bắt đầu được.",
)

# ------------------------------------------------------------------ 7
item(7, "Giao diện Users: Làm bài thi")
phones(
    [
        (R + "s04-part5-q101.png", "Hình 7a. Part 5 – chọn đáp án"),
        (R + "s05-part5-q103-selected.png", "Hình 7b. Câu 103 đã chọn (3/100)"),
        (R + "s06-part5-q103-cancelled.png", "Hình 7c. Chạm lại để hủy (2/100)"),
        (R + "s07-part6-q131.png", "Hình 7d. Part 6 – chỗ trống"),
        (R + "s08-part7-q147-image.png", "Hình 7e. Part 7 – bài đọc ảnh"),
        (R + "s10-part7-q176-double.png", "Hình 7f. Part 7 – hai bài đọc"),
        (R + "s11-navigator.png", "Hình 7g. Danh sách câu hỏi"),
        (R + "s12-submit-warning.png", "Hình 7h. Cảnh báo câu chưa trả lời"),
    ]
)
describe(
    "làm bài thi TOEIC Reading 100 câu trên điện thoại.",
    "sinh viên.",
    "đồng hồ đếm ngược, chọn/đổi/hủy đáp án (lưu trên máy rồi đồng bộ lên máy chủ), chuyển câu, danh "
    "sách câu, nộp bài có cảnh báo câu chưa làm; máy chủ tự nộp khi hết giờ hoặc đề đóng.",
    "chạy thật trên Android Emulator với API thật và đề thật (kiểm thử tích hợp đạt).",
)

# ------------------------------------------------------------------ 8
item(8, "Giao diện Users: Hiển thị kết quả bài thi")
phones(
    [
        (R + "s13-result.png", "Hình 8a. Kết quả"),
        (R + "s14-explanation.png", "Hình 8b. Đáp án & giải thích"),
        (R + "s15-history.png", "Hình 8c. Lịch sử thi"),
    ]
)
describe(
    "sinh viên biết kết quả và học từ câu sai.",
    "sinh viên.",
    "số câu đúng/sai/bỏ qua, tỉ lệ chính xác, đáp án đúng và giải thích từng câu, lịch sử các lượt thi.",
    "lượt thi kiểm thử trả lời 8 câu, đúng 8/100 (92 câu bỏ qua); kết quả do máy chủ chấm.",
)
para(
    "Video demo (thao tác thật, 4 phút 35 giây): docs/deliverables/TOEIC_Reading_Real_Exam_Demo.mp4. "
    "Link Google Drive: chưa có.",
    italic=True,
    size=11,
    indent=0.6,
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

# keep the evaluation table on one page
for row in table.rows:
    for c in row.cells:
        for cp in c.paragraphs:
            cp.paragraph_format.keep_with_next = True

end = para(align=WD_ALIGN_PARAGRAPH.CENTER)
end.paragraph_format.space_before = Pt(6)
end.add_run("■  The end")

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
