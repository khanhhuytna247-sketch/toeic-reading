# TOEIC Reading – Bàn giao cuối (2026-12-21)

Trạng thái chi tiết từng mục: [FINAL_STATUS.txt](FINAL_STATUS.txt).

## 1. Tổng quan
Hệ thống thi TOEIC Reading (Part 5/6/7, câu 101–200):
- **Giảng viên (website React)**: import đề từ DOCX có Tags (kiểm tra toàn bộ, preview rồi mới lưu),
  chỉnh sửa có quản lý phiên bản, xuất bản / đóng đề, thống kê lượt thi và Top 10 câu sai.
- **Sinh viên (app Flutter)**: danh sách đề, làm bài có countdown, lưu đáp án lên server (giữ khi mất
  mạng), khôi phục lượt thi, nộp bài, kết quả (số câu đúng/sai/bỏ qua, tỷ lệ đúng), xem lại, lịch sử.
- **Tự nộp**: server chấm khi hết giờ hoặc đề đóng – ngay khi có request, khi GV đóng đề, và bằng
  `finalize_expired` chạy mỗi phút (Task Scheduler).

## 2. Kiến trúc & công nghệ
FastAPI + SQLModel + Alembic (backend, `backend/`) · SQL Server 2022 trong Docker (cổng 14331) ·
React + Vite + TanStack + shadcn/ui (`frontend/`) · Flutter + Riverpod (`mobile/toeic_reading/`).
Database: dev `toeic`, pytest `toeic_test`, kiểm thử API/E2E `toeic_it_test` (backend cổng 8001).

## 3. CP4 – finalize_expired (PASS)
Lệnh (backend trên `toeic_it_test`, cổng 8001):
```bash
cd backend
FIN_API=http://127.0.0.1:8001 FIN_DB=toeic_it_test uv run python ../docs/testing/finalize_expired_check.py
```
Script tự tạo đề `[DEMO] CP4 finalize – …`, 1 GV và 1 SV tạm (mật khẩu ngẫu nhiên, không in ra),
không sửa deadline của dữ liệu nào; gọi `python -m app.toeic.finalize_expired` như Task Scheduler.
Kết quả 9/9 ([log](../testing/finalize_expired_check.log)):

| Trường hợp | Kết quả |
|---|---|
| Chạy khi chưa hết giờ | 0 attempt được finalize, exit 0 |
| GV đóng đề sớm | tự nộp ngay, reason `EXAM_CLOSED` |
| Sau deadline, chưa chạy script | vẫn `IN_PROGRESS` (không ai gọi API) |
| Lần 1 | `Finalized 2`: attempt 1 phút → `TIME_UP` (5 đúng/5 sai/90 bỏ qua); đề đóng theo lịch → `EXAM_CLOSED` |
| Lần 1 – attempt còn 120 phút | không bị đụng tới |
| Lần 1 – attempt GV đã đóng | không chấm lại, `finalized_at` giữ nguyên |
| Lần 2 | `Finalized 0`, mọi cột kết quả & `finalized_at` không đổi, exit 0 |
| Kết quả + lịch sử SV | GET result 200, lịch sử chứa attempt |

**Lỗi tìm thấy & đã sửa**: attempt bắt đầu gần giờ đóng đề có `deadline_at = close_at`; so sánh `<`
khiến lý do ghi `TIME_UP` thay vì `EXAM_CLOSED` (thời điểm chấm vẫn đúng). Sửa `<=` trong
`effective_end` (`backend/app/toeic/student_service.py`) + test hồi quy `backend/tests/core/test_effective_end.py`.
Log của script nay có timestamp.

**Task Scheduler**: task `TOEIC finalize expired`, mỗi 1 phút, chạy `backend\scripts\finalize-expired.cmd`
trên DB dev `toeic`; quyền người dùng (RunLevel Limited), `MultipleInstances=IgnoreNew` (không chạy chồng);
LastTaskResult = 0; log `backend/finalize-expired.log` (đã gitignore). Chạy song song an toàn nhờ khóa dòng
(`_lock_in_progress`). Chưa kiểm chứng: task khi người dùng đã đăng xuất (LogonType Interactive).

## 4. CP5 – Figma (PARTIAL)
- Đã export 10 ảnh (Screens, Components, Foundations của 2 file) → `docs/screenshots/figma/`.
- **Chưa chỉnh được nội dung**: Figma MCP báo hết hạn mức gói Starter. Cần sửa tay trong Figma:
  bỏ điểm 425/495, 356/495 → số câu đúng + tỷ lệ; câu 101–200; tiếng Việt; nhãn `[DEMO]`.
- Tính năng trong Figma **chưa triển khai / ngoài phạm vi**: Student – Flag, tab Part 5/6/7, thống kê
  theo Part, lọc Wrong/Skipped, Home/Results/Profile; Teacher – Download template, biểu đồ phân bố
  điểm, trang Students.

## 5. CP6 – kiểm thử tích hợp
| Hạng mục | Kết quả |
|---|---|
| Backend pytest (`scripts/test-mssql.sh`, DB `toeic_test`) | 133 passed |
| ruff check, mypy | sạch |
| Alembic dev DB | current = head `a27ffc96e000`, `alembic check`: không có thay đổi |
| Flutter analyze / test | không lỗi; 68 passed, 2 skipped |
| React `tsc -p tsconfig.build.json && vite build` | đạt (container `toeic-web-phase4`, mã nguồn giống repo) |
| HTTP health 8000 / 8001 / 5173 | 200 |
| Teacher E2E, Flutter E2E | NOT TESTED lại lần này – dựa trên CP2 (Playwright + Edge) và CP3 (emulator) |

## 6. Screenshot (`docs/screenshots/`)
`database/` ERD · `figma/` 10 ảnh · `teacher/` import, preview, sửa, xuất bản, thống kê ·
`student/` danh sách, làm bài, nộp, kết quả, xem lại, lịch sử · `mobile/` 12 ảnh luồng + 7 ảnh `edge-*`
CP3 (giữ nguyên) · `web/` ảnh gốc Playwright.

## 7. Báo cáo Word
`docs/deliverables/BaoCao_TOEIC_Reading.docx` – sinh bằng `docs/report/make_final_report.py`;
8 nhóm minh chứng, 18 ảnh nhúng, bảng đánh giá 8 tiêu chí. Không tìm thấy file mẫu
`BaoCao-HovaTen-Masinhvien.docx`; dùng cấu trúc của `docs/report/BaoCao_GiuaKy_TOEIC.docx`.
Họ tên / MSSV / Lớp / Giảng viên để trống cho sinh viên tự điền.

## 8. Video & Google Drive
Video: [TOEIC_Reading_Demo.mp4](TOEIC_Reading_Demo.mp4) (3:47, quay 22/12/2026, thao tác thật trên Edge + máy ảo Android). Link Google Drive: **chưa có** (upload qua connector thất bại) – hướng dẫn tải thủ công ở [VIDEO_LINK.txt](VIDEO_LINK.txt).

## 9. Dữ liệu DEMO (đã kiểm kê, không xóa)
| DB | Đề | Đề `[DEMO]` | Lượt thi | Lượt thi trên đề không DEMO | Tài khoản ngoài `@example.com` |
|---|---|---|---|---|---|
| `toeic` (dev) | 9 | 7 | 61 | 1 | 0 |
| `toeic_it_test` | 55 | 55 | 38 | 0 | 0 |

Không xóa vì dữ liệu DEMO cần cho buổi demo. Khi cần dọn: `uv run python -m app.toeic.seed_demo_exams remove`
(từ chối nếu dính dữ liệu không DEMO). `toeic_it_test` chứa tài khoản tạm `fin.*@example.com`,
`edge.*@example.com` của kiểm thử.

## 10. Git
- Commit: xem `git log -1` (thông điệp `finalize: complete TOEIC Reading delivery`).
- **Không có remote** → chưa push. `.env` bị ignore; lịch sử chỉ chứa `.env` mẫu của template
  (giá trị `changethis`), không có secret thật.

## 11. Chạy hệ thống
Xem `docs/DEMO.md` (Docker SQL Server, backend, website, Flutter, seed DEMO, Task Scheduler mục 7).

## 12. Việc còn lại (thủ công)
1. Sửa nội dung 2 file Figma (mục 4) rồi export lại ảnh.
2. Tải `TOEIC_Reading_Demo.mp4` lên Google Drive, chia sẻ "Bất kỳ ai có đường liên kết – Người xem", dán link vào `VIDEO_LINK.txt` và báo cáo Word.
3. Điền Họ tên / MSSV / Lớp / Giảng viên trong báo cáo Word.
4. Tạo repo GitHub (private), `git remote add origin <url>` rồi `git push -u origin main`.
