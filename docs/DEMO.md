# Hướng dẫn chạy và demo (MVP giữa kỳ)

## 1. Database (Microsoft SQL Server 2022 – Docker)

Tất cả lệnh chạy từ thư mục gốc của dự án (template). Tạo `.env` từ `.env.example`
và thay mọi giá trị `changethis` (không commit `.env`).

```bash
docker compose up -d db      # project "toeic_reading", volume toeic_reading_app-db-data, cổng máy 14331
```

Khởi tạo DB dev `toeic` (tạo DB nếu chưa có, chạy migration, tạo tài khoản giảng viên `FIRST_SUPERUSER`):

```bash
cd backend
uv sync
PYTHONUTF8=1 uv run python app/backend_pre_start.py
PYTHONUTF8=1 uv run alembic upgrade head
PYTHONUTF8=1 uv run python app/initial_data.py
```

Có thể dùng SQL Server Express trên máy thay cho Docker bằng cách sửa `DATABASE_URL`:
`mssql+pyodbc://@localhost\SQLEXPRESS/${MSSQL_DB}?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=yes&TrustServerCertificate=yes`

## 2. Backend API

```bash
cd backend
FASTAPI_ENV=development PYTHONUTF8=1 uv run python -m uvicorn app.main:app --port 8000
```

Swagger: http://localhost:8000/docs (nhóm **exams**). Đăng nhập bằng `FIRST_SUPERUSER` / `FIRST_SUPERUSER_PASSWORD` trong `.env`.

| API (giảng viên – superuser) | Chức năng |
|---|---|
| `POST /api/v1/exams/import/preview` | Bước 1: upload .docx, kiểm tra toàn bộ → 200 bản xem trước (`preview_id`, `checksum`, toàn bộ câu hỏi, ảnh) hoặc 422 + danh sách lỗi theo số đoạn. Không tạo đề |
| `GET /api/v1/exams/import/previews/{pid}/images/{n}` | Ảnh thứ n của bản xem trước |
| `POST /api/v1/exams/import/confirm` | Bước 2: `{preview_id, checksum}` → kiểm tra lại file đã lưu, tạo đề Nháp (201); xác nhận lại → 200 cùng đề (`already_imported`), không tạo trùng; 409 checksum sai, 410 hết hạn (30 phút) |
| `PATCH /api/v1/exams/{id}` | Sửa tên, mô tả, thời gian làm bài, giờ mở/đóng |
| `PUT /api/v1/exams/{id}/passages/{pid}` | Sửa tiêu đề / nội dung bài đọc (tạo phiên bản mới nếu đã có sinh viên làm) |
| `DELETE /api/v1/exams/{id}` | Xóa đề chưa có lượt thi (kèm ảnh không còn dùng) |
| `GET /api/v1/images/{id}` | Ảnh bài đọc (`image_url`); sinh viên chỉ xem được ảnh của đề mình đã bắt đầu làm |
| `GET /api/v1/exams/` | Danh sách đề |
| `GET /api/v1/exams/{id}` | Nội dung đề (phiên bản hiện tại) để xem trước / sửa |
| `PUT /api/v1/exams/{id}/questions/{qid}` | Sửa nội dung, đáp án, đáp án đúng, gợi ý (tạo phiên bản mới nếu đã có lượt thi) |
| `POST /api/v1/exams/{id}/publish` | Xuất bản / kích hoạt đề (giờ mở, giờ đóng) |
| `POST /api/v1/exams/{id}/close` | Đóng đề |
| `GET /api/v1/exams/{id}/analytics` | Tổng lượt thi, điểm trung bình, Top 10 câu sai nhiều nhất |

### API sinh viên (tài khoản thường, không phải superuser)

| API | Chức năng |
|---|---|
| `GET /api/v1/student/exams` | Đề đang mở / sắp mở (+ đề đã đóng mà sinh viên đã thi), trạng thái lượt thi của chính sinh viên, `server_time` |
| `POST /api/v1/student/exams/{id}/attempts` | Bắt đầu thi → đề **không có đáp án** + deadline do server tính |
| `GET /api/v1/student/attempts[?exam_id=]` | Lịch sử lượt thi của chính sinh viên |
| `GET /api/v1/student/attempts/{aid}` | Lấy lại đề + đáp án đã lưu (tiếp tục làm sau khi thoát app) |
| `PUT /api/v1/student/attempts/{aid}/answers` | Chọn / đổi / hủy (`option_id: null`) đáp án; gửi lại an toàn (`client_seq`) |
| `POST /api/v1/student/attempts/{aid}/submit` | Nộp bài, server chấm; gọi lại nhiều lần vẫn trả đúng kết quả đã chốt |
| `GET /api/v1/student/attempts/{aid}/result` | Kết quả: đúng / sai / bỏ qua, đáp án đúng, giải thích (chỉ sau khi nộp) |

Lỗi nghiệp vụ trả `detail = {"code", "message", ...}` (ví dụ `EXAM_NOT_OPEN`, `EXAM_CLOSED`,
`ATTEMPT_IN_PROGRESS`, `ATTEMPT_EXPIRED`, `ATTEMPT_SUBMITTED`, `INVALID_OPTION`). Lượt thi của người khác → 404.

**Thời gian** (server là nguồn duy nhất): `deadline = MIN(bắt đầu + thời lượng đề, giờ đóng đề)`.
Lượt thi quá hạn được tự nộp ở request kế tiếp chạm vào nó (sinh viên, danh sách đề, thống kê / đóng đề
của giảng viên). Để tự nộp cả khi không có request nào, lên lịch chạy mỗi phút:

```bash
cd backend && uv run python -m app.toeic.finalize_expired
```

`submitted_at` = thời điểm bài thi kết thúc hợp lệ (giờ nộp, hoặc deadline / giờ đóng đề);
`finalized_at` = thời điểm backend thực sự chấm. Đáp án không thể lưu sau deadline nên kết quả như nhau.

## 3. Website giảng viên (React)

```bash
bun install                           # tại thư mục gốc (template dùng bun); hoặc: npm install --workspace frontend
cd frontend
npm run dev                           # http://localhost:5173 (VITE_API_URL=http://localhost:8000)
```

Hoặc build để FastAPI phục vụ luôn tại http://localhost:8000: `bun run build` (hoặc `npm run build`) trong `frontend`.

Trang: **Đề thi TOEIC** (`/exams`), **Import đề** (`/exams/import`), **Xem/Sửa** (`/exams/{id}`), **Thống kê** (`/exams/{id}/analytics`).

## 4. Kịch bản demo Import DOCX

1. Đăng nhập website bằng tài khoản giảng viên → menu **Import đề**.
2. Chọn `docs/samples/TOEIC_Reading_DeMau_LOI_thieu-dap-an_sai-thu-tu.docx` → **Kiểm tra file**
   → hiển thị 3 lỗi (câu 103 thiếu đáp án đúng, số thứ tự 147→150 không liên tục, khoảng câu sai);
   danh sách đề **không** thay đổi.
3. Chọn `docs/samples/TOEIC_Reading_DeMau_Tags.docx` → **Kiểm tra file** → xem trước 10 câu Part 5/6/7
   (đáp án đúng tô xanh, ảnh nếu có); lúc này **chưa** có đề nào được tạo → **Xác nhận tạo đề** → hộp thoại xác nhận → đề Nháp.
4. **Xem & chỉnh sửa**: sửa thông tin đề (tên, thời gian, giờ mở/đóng), bài đọc, câu hỏi, đáp án đúng, gợi ý → Lưu.
5. **Danh sách đề** → **Xuất bản** → chọn giờ mở / giờ đóng → xác nhận. **Đóng đề** / **Xóa** đều có hộp thoại xác nhận.
6. (Dữ liệu DEMO cho thống kê) `uv run python -m app.toeic.seed_demo_attempts <exam_id> 12`
   → **Thống kê**: tổng lượt thi, điểm trung bình, Top 10 câu sai. Xóa dữ liệu demo: `--remove`.
7. Sửa lại đáp án đúng của một câu → hệ thống báo tạo **phiên bản 2**; các lượt thi cũ giữ nguyên kết quả.

## 5. Ứng dụng sinh viên (Flutter)

Ứng dụng gọi **API thật** của backend (không còn dữ liệu mock). Đăng nhập bằng tài khoản
**sinh viên** (tài khoản thường, tạo bằng trang Sign up của website hoặc `POST /api/v1/users/signup`);
tài khoản giảng viên (superuser) bị từ chối.

```bash
# backend phải đang chạy ở cổng 8000 của máy Windows (mục 2)
cd mobile/toeic_reading
flutter run -d emulator-5554                       # mặc định http://10.0.2.2:8000
flutter run --dart-define=API_BASE_URL=http://<IP-LAN-của-máy>:8000   # điện thoại thật
```

- Trong Android Emulator, `10.0.2.2` là máy Windows (không phải `localhost`). Điện thoại thật
  dùng IP LAN của máy và backend phải nghe trên `0.0.0.0`.
- HTTP thường (không TLS) chỉ được cho phép ở bản **debug**
  (`android/app/src/debug/AndroidManifest.xml`); bản release cần HTTPS.
- Token lưu bằng `flutter_secure_storage` (Android Keystore); đáp án chưa đồng bộ cũng lưu ở đó,
  nên tắt app / mất mạng không mất đáp án. Thời gian còn lại luôn lấy từ máy chủ.

Kiểm thử:

```bash
cd mobile/toeic_reading
flutter analyze
flutter test                      # unit + widget test (HTTP giả lập bằng phản hồi thật đã ghi lại)
flutter build apk --debug
```

Integration test với **backend thật** – luôn chạy backend trên DB test, không dùng DB dev:

```bash
# 1. backend trên toeic_test, cổng 8001 (DATABASE_URL trỏ tới toeic_test)
# 2. tạo 1 đề đang mở + 1 tài khoản sinh viên trên toeic_test, ghi ra file JSON
#    {"exam_ids": [...], "users": [{"email": ..., "password": ...}]} (không commit file này)
TOEIC_IT_BASE_URL=http://127.0.0.1:8001 TOEIC_IT_CONFIG=<file.json> flutter test test/real_backend_test.dart
# trên Android Emulator, qua giao diện thật:
flutter test integration_test/app_flow_test.dart -d emulator-5554 \
  --dart-define=API_BASE_URL=http://10.0.2.2:8001 \
  --dart-define=IT_EMAIL=<email> --dart-define=IT_PASSWORD=<mật khẩu>
```

Không có cấu hình thì `real_backend_test.dart` tự bỏ qua. Xóa đề và tài khoản test sau khi chạy.

Luồng sinh viên trên **đề DEMO 100 câu** (DB test có seed đề DEMO – mục 6), kèm chụp màn hình
thật vào `docs/screenshots/mobile/`:

```bash
flutter drive --driver=test_driver/integration_test.dart \
  --target=integration_test/demo_exam_flow_test.dart -d emulator-5554 \
  --dart-define=API_BASE_URL=http://10.0.2.2:8001 \
  --dart-define=IT_EMAIL=sv.demo@example.com --dart-define=IT_PASSWORD=<DEMO_STUDENT_PASSWORD>
```

Kiểm tra: đăng nhập sai/đúng; đề DEMO 1 có 100 câu, 75 phút; Part 5 chọn → đổi → bỏ chọn → chọn
lại (đồng bộ máy chủ); bảng câu hỏi; Part 6 hiển thị chỗ trống `(131) ______`; Part 7 có hình;
rời bài (hộp thoại xác nhận) → banner "Bài đang làm dở"; mở lại app → tiếp tục đúng lượt thi,
còn đủ 3 đáp án; nộp bài (97/100 câu chưa trả lời) → kết quả → xem lại có giải thích → lịch sử → đăng xuất.

### Trường hợp biên (luôn chạy trên DB test riêng, ví dụ `toeic_it_test`, KHÔNG dùng chung với pytest)

1. **API thật** – 12 tình huống (đề chưa mở / đã đóng / đóng giữa giờ / hết giờ, hạn nộp theo giờ đóng,
   token sai, phân quyền GV–SV, lượt thi của người khác, mở lại khi đang làm dở, nộp nhiều lần,
   thứ tự lưu & `client_seq`, sửa đề khi đã có lượt thi):
   ```bash
   cd backend
   EDGE_API=http://127.0.0.1:8001 EDGE_TEACHER_EMAIL=gv.demo@example.com EDGE_TEACHER_PASSWORD=<...> \
   EDGE_STUDENT_EMAIL=sv.demo@example.com EDGE_STUDENT_PASSWORD=<...> \
   uv run python ../docs/testing/edge_cases_api.py
   ```
2. **App trên emulator** – `integration_test/edge_cases_test.dart`: giảng viên đóng đề khi SV đang làm
   (app tự phát hiện nhờ kiểm tra định kỳ 30 giây), mất mạng thật khi làm bài và khi nộp bài, hết giờ.
   Cần 3 đề đang mở tên `[DEMO] App edge A – đóng giữa giờ`, `[DEMO] App edge B – mất mạng`,
   `[DEMO] App edge C – hết giờ` (thời lượng 1 phút), và một tiến trình trên máy host bật/tắt
   chế độ máy bay khi test ghi log `EDGE_NET:off` / `EDGE_NET:on`:
   ```bash
   adb logcat -c; adb logcat -s flutter:I | while read -r l; do case "$l" in
     *EDGE_NET:off*) adb shell cmd connectivity airplane-mode enable;;
     *EDGE_NET:on*)  adb shell cmd connectivity airplane-mode disable;; esac; done &
   flutter drive --driver=test_driver/integration_test.dart \
     --target=integration_test/edge_cases_test.dart -d emulator-5554 \
     --dart-define=API_BASE_URL=http://10.0.2.2:8001 \
     --dart-define=IT_EMAIL=sv.demo@example.com --dart-define=IT_PASSWORD=<...> \
     --dart-define=IT_TEACHER_EMAIL=gv.demo@example.com --dart-define=IT_TEACHER_PASSWORD=<...> \
     --dart-define=EDGE_CLOSE_ID=<id đề A>
   adb shell cmd connectivity airplane-mode disable   # chắc chắn bật lại mạng
   ```

## 6. Dữ liệu DEMO (5 đề luyện tập 100 câu)

> **CẢNH BÁO – CHỈ DÙNG TRONG MÔI TRƯỜNG PHÁT TRIỂN.** Các đề `[DEMO] …` là đề luyện tập
> **do nhóm tự soạn**, KHÔNG phải đề thi TOEIC thật. Tài khoản demo dưới đây chỉ để chạy demo
> trên máy cá nhân; không tạo chúng trên server thật, không dùng lại mật khẩu này ở nơi khác.

Mỗi đề: 100 câu, 75 phút. Part 5 có 30 câu; Part 6 có 16 câu (4 đoạn × 4 câu); Part 7 có 54 câu
(10 bài đọc đơn, 2 bài đọc đôi, 3 bài đọc ba, mỗi đề có 1 hình). Mỗi câu có 4 đáp án và giải thích.
Nội dung nằm trong `backend/app/toeic/demo/`; đề đi qua đúng parser DOCX của hệ thống trước khi lưu.

Dữ liệu DEMO nhận biết được nhờ: tiêu đề bắt đầu bằng `[DEMO]`; mô tả ghi rõ "DỮ LIỆU DEMO";
`source_filename` là `demo-seed/…` (seed) hoặc `TOEIC_Reading_DEMO_…` (import file mẫu).

```bash
cd backend
# mật khẩu demo lấy từ biến môi trường; nếu bỏ trống, script sinh mật khẩu ngẫu nhiên và in ra 1 lần
export DEMO_TEACHER_PASSWORD='DemoGV@2026'   # chỉ dùng cho demo trên máy dev
export DEMO_STUDENT_PASSWORD='DemoSV@2026'   # chỉ dùng cho demo trên máy dev
PYTHONUTF8=1 uv run python -m app.toeic.seed_demo_exams seed --attempts 12  # tạo 5 đề + 12 lượt thi mẫu/đề
PYTHONUTF8=1 uv run python -m app.toeic.seed_demo_exams remove   # xóa CHỈ dữ liệu DEMO
PYTHONUTF8=1 uv run python -m app.toeic.seed_demo_exams reset    # xóa rồi tạo lại
PYTHONUTF8=1 uv run python -m app.toeic.seed_demo_exams docx ../docs/samples  # ghi 5 file DOCX mẫu
```

| Tài khoản demo | Vai trò | Mật khẩu (dev) |
|---|---|---|
| `gv.demo@example.com` | Giảng viên (superuser) | giá trị `DEMO_TEACHER_PASSWORD` |
| `sv.demo@example.com` | Sinh viên | giá trị `DEMO_STUDENT_PASSWORD` |

- `seed` chạy lại nhiều lần không tạo trùng: đề đã có thì bỏ qua, không ghi đè.
- `remove` **từ chối** xóa nếu có tài khoản thật (không phải tài khoản demo) đã làm đề DEMO;
  muốn xóa cả lượt thi đó phải thêm `--force`. Đề và tài khoản không phải DEMO không bao giờ bị đụng tới.
- File mẫu `docs/samples/TOEIC_Reading_DEMO_Practice_1.docx` … `_5.docx` (prefix tag `MSSV`) dùng cho
  kịch bản Import DOCX ở mục 4: preview có 100 câu, 1 hình, 0 lỗi.
- Hình trong đề sinh bởi `backend/scripts/make_demo_images.py`
  (`uv run --with pillow python scripts/make_demo_images.py`, Pillow không phải dependency của backend).

## 7. Tự nộp bài hết giờ (Windows Task Scheduler)

Lượt thi hết giờ mà app không nộp (mất mạng, tắt máy) sẽ được nộp khi sinh viên/giảng viên mở lại;
để thống kê luôn đầy đủ, chạy `finalize_expired` mỗi phút:

1. Mở **Task Scheduler** → *Create Task…*; tab *General*: tên `TOEIC finalize expired`,
   chọn *Run whether user is logged on or not*.
2. Tab *Triggers* → *New…*: *Daily*, bắt đầu từ bây giờ; *Repeat task every* **1 minute**,
   *for a duration of* **Indefinitely**.
3. Tab *Actions* → *New…*: *Start a program* =
   `D:\HUTECH\full-stack-fastapi\full-stack-fastapi-template-0.12.0\backend\scripts\finalize-expired.cmd`.
4. Tab *Settings*: *If the task is already running* → *Do not start a new instance*.
5. Kiểm tra: chạy tay `scripts\finalize-expired.cmd`, xem `backend\finalize-expired.log`
   (`Finalized N expired attempt(s)`).

Tương đương bằng lệnh (PowerShell, quyền người dùng hiện tại):
`schtasks /Create /TN "TOEIC finalize expired" /SC MINUTE /MO 1 /TR "D:\HUTECH\full-stack-fastapi\full-stack-fastapi-template-0.12.0\backend\scripts\finalize-expired.cmd"`

## Ghi chú

- Test backend chạy trên **DB riêng `toeic_test`** (biến `MSSQL_TEST_DB`), không bao giờ trên DB dev:
  `cd backend && PYTHONUTF8=1 bash scripts/test-mssql.sh`
  (script tự tạo DB test, chạy migration rồi chạy pytest). `conftest.py` từ chối chạy nếu tên DB
  không kết thúc bằng `_test`, vì fixture của template xóa toàn bộ user khi kết thúc.
- Trên máy có Windows Application Control chặn file `.exe` trong `.venv`, dùng `uv run python -m <tool>`
  (pytest, coverage, mypy, ruff, uvicorn).
