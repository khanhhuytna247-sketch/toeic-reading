"""Generate the midterm report skeleton. Usage: python make_report.py <docs_dir>"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

DOCS = Path(sys.argv[1])
doc = Document()
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(13)


def todo(text):
    r = doc.add_paragraph().add_run(f"[CẦN BỔ SUNG] {text}")
    r.italic = True
    r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)


t = doc.add_heading("BÁO CÁO GIỮA KỲ – ỨNG DỤNG THI TOEIC READING", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
for label in ("Họ và tên", "Mã sinh viên", "Lớp"):
    doc.add_paragraph(f"{label}: ..............................................")
doc.add_paragraph("Link GitHub: ..............................................")
doc.add_paragraph("Link video demo (Google Drive): ..............................................")

doc.add_heading("Công nghệ sử dụng", level=1)
for line in [
    "Backend + Website giảng viên: Full Stack FastAPI Template 0.12.0 (FastAPI, SQLModel, Alembic; React, Vite, TanStack, shadcn/ui).",
    "Cơ sở dữ liệu: Microsoft SQL Server (pyodbc + ODBC Driver 18), collation UTF-8 Latin1_General_100_CI_AS_SC_UTF8.",
    "Ứng dụng sinh viên: Flutter 3.47 + Riverpod, chạy trên máy ảo Android.",
    "Triển khai: Docker Compose (SQL Server 2022, backend).",
]:
    doc.add_paragraph(line, style="List Bullet")

sections = [
    ("1. Sơ đồ Database",
     "CSDL lưu đề thi theo cấu trúc phân cấp Exam → ExamVersion → ExamPart (5/6/7) → QuestionGroup → "
     "Passage / Question → QuestionOption. Part 5 là nhóm STANDALONE (1 câu, không bài đọc); Part 6 là "
     "TEXT_COMPLETION (chỗ trống {{131}} nằm trong bài đọc); Part 7 là SINGLE/DOUBLE/TRIPLE_PASSAGE (1–3 bài "
     "đọc, hỗ trợ hình ảnh). Bài làm lưu ở ExamAttempt và AttemptAnswer. Cơ chế ExamVersion: khi đề đã có "
     "lượt thi thì phiên bản bị khóa, chỉnh sửa tạo phiên bản mới; đáp án đúng và điểm được sao chép vào "
     "lượt thi lúc chấm nên kết quả cũ không bao giờ thay đổi. Ràng buộc: mỗi câu đúng 1 đáp án đúng, mỗi đề "
     "chỉ 1 phiên bản xuất bản, mỗi sinh viên chỉ 1 lượt đang làm; hạn nộp = MIN(giờ bắt đầu + 75 phút, giờ đóng đề).",
     DOCS / "database" / "erd.png"),
    ("2. Hình ảnh giao diện thiết kế trên Figma",
     "Hai bản thiết kế riêng: Website giảng viên và Mobile sinh viên.", None),
    ("3. Giao diện Giảng viên: Import đề thi",
     "Giảng viên tải lên file .docx có gắn Tags. Hệ thống kiểm tra toàn bộ (thiếu tag, thiếu đáp án, sai số thứ "
     "tự câu…); nếu có lỗi thì hủy toàn bộ, không lưu CSDL và hiển thị danh sách lỗi; chỉ lưu khi file hợp lệ.", None),
    ("4. Giao diện Giảng viên: Chỉnh sửa nội dung đề thi sau khi import",
     "Xem trước đề theo Part / nhóm / câu hỏi để rà soát chính tả; chỉnh sửa nội dung, đáp án, gợi ý; xuất bản "
     "đề và đặt thời gian mở/đóng.", None),
    ("5. Giao diện Giảng viên: Thống kê kết quả sau khi thi",
     "Số lượt làm bài của từng đề, điểm trung bình, Top 10 câu hỏi sinh viên làm sai nhiều nhất.", None),
    ("6. Giao diện Users: Chọn lựa đề thi",
     "Danh sách đề hiển thị tên đề, thời gian làm bài, số lượng câu hỏi và trạng thái mở/chưa mở.", None),
    ("7. Giao diện Users: Làm bài thi",
     "Đồng hồ đếm ngược 75 phút, cảnh báo khi còn 5 phút và 1 phút, tự động nộp và khóa bài khi hết giờ; hiển thị "
     "bài đọc Part 6/7; chọn / hủy chọn đáp án; bảng điều hướng câu hỏi; xác nhận nộp bài kèm số câu chưa làm.", None),
    ("8. Giao diện Users: Hiển thị kết quả bài thi",
     "Chấm điểm tự động: số câu đúng, sai, bỏ qua và tỉ lệ đúng; xem lại từng câu với đáp án đúng và gợi ý "
     "(gợi ý chỉ hiển thị sau khi nộp bài).", None),
]
for title, desc, image in sections:
    doc.add_heading(title, level=1)
    doc.add_paragraph(desc)
    if image and image.exists():
        doc.add_picture(str(image), width=Cm(12))
    else:
        todo("Chèn ảnh chụp màn hình.")

doc.add_heading("File Word đề thi TOEIC có Tags", level=1)
doc.add_paragraph(
    "Bộ thẻ có dạng [MSSV_TÊN_THẺ]; đặc tả đầy đủ ở docs/docx-format/TAGS.md. Thẻ đáp án đúng: "
    "[MSSV_ANSWER]; gợi ý: [MSSV_HINT]; hoán vị câu hỏi: [MSSV_SHUFFLE_Q]; hoán vị đáp án: [MSSV_SHUFFLE_A]. "
    "File mẫu: docs/samples/TOEIC_Reading_DeMau_Tags.docx (hợp lệ) và file lỗi cố ý để demo kiểm tra.")

doc.add_heading("Đánh giá", level=1)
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
table = doc.add_table(rows=1, cols=4)
table.style = "Table Grid"
for cell, text in zip(table.rows[0].cells, ("No", "Yêu cầu/Chức năng thực hiện", "Điểm", "Đã thực hiện (đánh dấu x)")):
    cell.text = text
    cell.paragraphs[0].runs[0].bold = True
for no, name, pts in rows:
    cells = table.add_row().cells
    cells[0].text, cells[1].text, cells[2].text, cells[3].text = no, name, pts, ""
todo("Sinh viên tự đánh dấu x theo kết quả thực tế đã demo được.")

doc.save(DOCS / "report" / "BaoCao_GiuaKy_TOEIC.docx")
print("ok")
