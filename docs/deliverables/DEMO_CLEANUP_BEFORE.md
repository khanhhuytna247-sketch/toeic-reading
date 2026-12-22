# Kiểm kê dữ liệu DEMO – TRƯỚC khi dọn (22/12/2026)

Chỉ đọc, chưa xoá gì. SQL Server trong container `toeic_reading-db-1` (cổng 14331).
Môi trường trình diễn = DB dev **`toeic`** (backend cổng 8000, web cổng 5174, app Flutter).

## Trạng thái hệ thống lúc kiểm kê

| Thành phần | Trạng thái |
|---|---|
| Git | nhánh `main`, commit cuối `87290ad`, chỉ có file chưa theo dõi là `docs/deliverables/Reading v03.docx` |
| Backend dev :8000 (`toeic`) | 200 (health-check OK) |
| Backend test :8001 (`toeic_it_test`) | 200 |
| Web giảng viên :5174 (`toeic-web-phase4`) | 200 (cổng 5173 là dự án khác `MSSV_GiuaKy`) |
| Android Emulator | chưa chạy (adb không có thiết bị) – sẽ khởi động khi kiểm tra app |
| Task Scheduler "TOEIC finalize expired" | Ready, chạy mỗi phút, Last Result 0 |
| DB `toeic_test` | chỉ dùng cho pytest, không kiểm kê/không đụng tới |

## DB dev `toeic` – 10 đề, 64 lượt thi, 16 tài khoản

| # | Nhóm | Đề | Trạng thái | Lượt thi | Nguồn (exam_version.source_filename) |
|---|---|---|---|---|---|
| 1 | A – DEMO có từ trước (seed) | [DEMO] TOEIC Reading Practice Test 1 | PUBLISHED | 12 (demo.student1–12) | demo-seed/practice-1.docx |
| 2 | A | [DEMO] TOEIC Reading Practice Test 2 | PUBLISHED | 12 | demo-seed/practice-2.docx |
| 3 | A | [DEMO] TOEIC Reading Practice Test 3 | PUBLISHED | 12 | demo-seed/practice-3.docx |
| 4 | A | [DEMO] TOEIC Reading Practice Test 4 | PUBLISHED | 12 | demo-seed/practice-4.docx |
| 5 | A | [DEMO] TOEIC Reading Practice Test 5 | PUBLISHED | 12 | demo-seed/practice-5.docx |
| 6 | A – DEMO import qua web (CP3) | [DEMO] TOEIC Reading Practice Test 1 (import DOCX) | DRAFT | 0 | TOEIC_Reading_DEMO_Practice_1.docx |
| 7 | A | [DEMO] TOEIC Reading Practice Test 2 (import DOCX) | PUBLISHED | 0 | TOEIC_Reading_DEMO_Practice_2.docx |
| 8 | B – đề tạo khi quay video 22/12 | [DEMO] Đề minh họa – video demo | PUBLISHED | 3 (C: sv.demo) | TOEIC_Reading_DEMO_Practice_3.docx |
| 9 | KHÔNG phải DEMO (không có nhãn) | TOEIC Reading – Đề mẫu số 1 | PUBLISHED | 1 (tài khoản h***@example.com) | ok.docx |
| 10 | KHÔNG phải DEMO (không có nhãn) | TOEIC Reading – Đề mẫu số 1 | DRAFT | 0 | DeMau_CoAnh.docx |

- **C.** 3 lượt thi của `sv.demo@example.com` đều nằm trên đề video (#8).
- **E. Tài khoản:**
  - `demo.student1` … `demo.student12@example.com`: 12 tài khoản sinh viên giả lập, mỗi tài khoản 5 lượt thi, chỉ trên các đề #1–#5. Tổng 60 lượt; đây là nguồn số liệu thống kê DEMO.
  - `gv.demo@example.com`: giảng viên DEMO, sở hữu đề #1–#8.
  - `sv.demo@example.com`: sinh viên DEMO, 3 lượt thi trên đề #8.
  - `admin@example.com`: FIRST_SUPERUSER, sở hữu #9–#10.
  - `h***@example.com`: tài khoản không thuộc nhóm DEMO, 1 lượt thi trên #9.

### Không chắc là DEMO → KHÔNG xoá, báo lại
- Đề #9 và #10 "TOEIC Reading – Đề mẫu số 1" không có nhãn `[DEMO]` và được tạo bởi `admin`. Hai đề này không phải đề thật, nhưng cũng không được đánh dấu là DEMO.
- Lượt thi của `h***@example.com` trên đề #9.

Theo yêu cầu "nếu không chắc chắn, dừng và báo cáo", các mục trên được giữ nguyên để bạn quyết định.

## DB test `toeic_it_test` (nhóm D) – 55 đề, 38 lượt thi, 10 tài khoản

Đây là DB kiểm thử của backend :8001, không phải môi trường trình diễn.

| Nhóm đề | Số đề | Lượt thi |
|---|---|---|
| [DEMO] TOEIC Reading Practice Test 1–5 (seed) | 5 | 0 |
| [DEMO] Edge case – … (API/E2E, 3 lần chạy) | 30 | 26 |
| [DEMO] App edge A/B/C – … (Flutter, 4 lần chạy) | 12 | 4 |
| [DEMO] CP4 finalize – … (kiểm thử finalize_expired) | 8 | 8 |

Tài khoản: `gv.demo`, `sv.demo` (30 lượt), 2 `fin.teacher.*`, 2 `fin.student.*`, 3 `edge.student.*`, 1 `sv.ui.*` (đều `@example.com`).

## Kế hoạch dọn (chỉ DB dev `toeic`)

1. Sao lưu toàn bộ DB `toeic` (`BACKUP DATABASE … COPY_ONLY`) trước khi xoá, để có phương án rollback.
2. Chạy `python -m app.toeic.seed_demo_exams remove` (không dùng `--force`).
   - Phạm vi: các đề có nguồn `demo-seed/…`, hoặc có nguồn `TOEIC_Reading_DEMO_*` và tên bắt đầu bằng `[DEMO]`. Tức đúng 8 đề #1–#8.
   - Xoá kèm 63 lượt thi, các câu trả lời của chúng và các bản xem trước import của 8 đề đó.
   - Lệnh tự từ chối nếu có tài khoản không phải DEMO đã thi các đề này (kiểm kê cho thấy không có).
3. Chạy `python -m app.toeic.seed_demo_attempts --remove`: xoá 12 tài khoản `demo.student*`. Lúc này các tài khoản đó không còn lượt thi nào.
4. Giữ lại:
   - `gv.demo` và `sv.demo`: tài khoản thử nghiệm dùng để import đề thật và làm lượt thi kiểm thử trong video.
   - `admin`, `h***` và đề #9, #10.
5. Không đụng tới `toeic_it_test` và `toeic_test`. Không đụng mã nguồn seed, các file DOCX mẫu, ảnh mẫu và test fixtures.
