# Dọn dữ liệu DEMO – SAU khi dọn (22/12/2026)

- **Database bị tác động:** chỉ DB dev `toeic` (SQL Server `toeic_reading-db-1`, cổng 14331). Trước khi xoá đã kiểm tra lại: tên DB lấy từ `DATABASE_URL` là `toeic`.
- **Không tác động:** `toeic_it_test`, `toeic_test`. Mã nguồn seed, các file DOCX mẫu, ảnh mẫu, test fixtures và tài liệu đều giữ nguyên.
- **Sao lưu trước khi xoá** (để rollback):
  - File `/var/opt/mssql/backup/toeic_before_demo_cleanup_20261222.bak`, nằm trong container DB, không nằm trong repo.
  - `BACKUP DATABASE … WITH COPY_ONLY, CHECKSUM`, kích thước 13,7 MB, kết thúc 13:30 UTC.
  - `RESTORE VERIFYONLY` đạt.
  - Cách khôi phục: dừng backend :8000, rồi chạy `RESTORE DATABASE [toeic] FROM DISK = N'/var/opt/mssql/backup/toeic_before_demo_cleanup_20261222.bak' WITH REPLACE`.

## Lệnh đã chạy (từ `backend/`)

```
uv run python -m app.toeic.seed_demo_exams remove        # không dùng --force
uv run python -m app.toeic.seed_demo_attempts --remove
```

Lệnh `remove` xoá đúng 8 đề `[DEMO]` đã liệt kê trong DEMO_CLEANUP_BEFORE.md. Lệnh không từ chối vì không có tài khoản ngoài nhóm DEMO nào đã thi các đề này.

## Số lượng bản ghi

| Bảng | Trước | Sau | Đã xoá |
|---|---|---|---|
| exam | 10 | 2 | 8 (5 seed, 2 import DOCX CP3, 1 đề video 22/12) |
| exam_version | 10 | 2 | 8 |
| exam_part | 30 | 6 | 24 |
| question_group | 404 | 12 | 392 |
| passage | 220 | 4 | 216 |
| question | 820 | 20 | 800 |
| question_option | 3 280 | 80 | 3 200 |
| exam_image | 7 | 2 | 5 |
| exam_attempt | 64 | 1 | 63 (60 lượt giả lập của demo.student1–12 và 3 lượt của sv.demo trên đề video) |
| attempt_answer | 6 310 | 10 | 6 300 |
| exam_import_preview | 6 | 3 | 3 |
| user | 16 | 4 | 12 (`demo.student1` … `demo.student12@example.com`) |

## Còn lại trong `toeic`

| Loại | Còn lại | Lý do giữ |
|---|---|---|
| Đề | 2 đề "TOEIC Reading – Đề mẫu số 1" (1 PUBLISHED, 1 DRAFT) do `admin` tạo | Không có nhãn `[DEMO]`, không chắc là DEMO. Giữ lại và chờ bạn quyết định. |
| Lượt thi | 1 lượt thi của `h***@example.com` trên đề mẫu | Thuộc tài khoản không phải DEMO |
| Tài khoản | `admin@example.com` | FIRST_SUPERUSER |
| Tài khoản | `h***@example.com` | Không phải DEMO |
| Tài khoản | `gv.demo@example.com`, `sv.demo@example.com` | Tài khoản thử nghiệm, giữ để import đề thật và làm lượt thi kiểm thử khi quay video. Hiện không sở hữu đề nào và không còn lượt thi nào. |

Thống kê không còn số liệu từ lượt thi DEMO: các lượt thi giả lập đã bị xoá cùng với đề và tài khoản của chúng.

Nếu cần dọn tiếp, có hai việc chờ bạn xác nhận:
- xoá 2 đề "Đề mẫu số 1";
- dọn DB test `toeic_it_test` (55 đề `[DEMO]` của các lần kiểm thử).
