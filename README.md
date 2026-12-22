# Hệ thống thi TOEIC Reading

Hệ thống thi trắc nghiệm TOEIC Reading (Part 5, 6, 7) gồm 3 phần:

| Thành phần | Công nghệ | Người dùng |
|---|---|---|
| Backend API | FastAPI + SQLModel, Microsoft SQL Server 2022 | – |
| Website giảng viên | React + TypeScript (Vite, Tailwind, shadcn/ui) | Giảng viên |
| Ứng dụng sinh viên | Flutter (Android) | Sinh viên |

Dự án được phát triển từ [full-stack-fastapi-template 0.12.0](https://github.com/fastapi/full-stack-fastapi-template). PostgreSQL của template đã được thay bằng SQL Server.

## Chức năng chính

**Giảng viên (website):**
- Import đề thi từ file Word `.docx` có gắn thẻ (định dạng: [docs/docx-format/TAGS.md](docs/docx-format/TAGS.md)).
  - Hệ thống kiểm tra toàn bộ file và cho xem trước rồi mới tạo đề.
  - Nếu file có lỗi, hệ thống báo theo số đoạn và không tạo đề.
- Xem và sửa đề: thông tin đề, bài đọc, câu hỏi, đáp án đúng, giải thích. Đề đã có lượt thi thì khi sửa sẽ tạo **phiên bản mới**, kết quả cũ giữ nguyên.
- Xuất bản đề (giờ mở, giờ đóng), đóng đề, xoá đề chưa có lượt thi.
- Thống kê: số lượt thi, điểm trung bình, Top 10 câu sai nhiều nhất.

**Sinh viên (app Android):**
- Đăng nhập, xem danh sách đề, làm bài 100 câu với đồng hồ đếm ngược do máy chủ tính.
- Chọn, đổi, huỷ đáp án. Đáp án được lưu trên máy và đồng bộ lên máy chủ, nên mất mạng hoặc tắt app cũng không mất.
- Nộp bài, xem kết quả và giải thích, xem lịch sử thi.
- Bài hết giờ được tự nộp.

## Cấu trúc thư mục

```
backend/            FastAPI: API, model, migration (alembic), parser DOCX, seed dữ liệu DEMO, test (pytest)
  app/toeic/        nghiệp vụ TOEIC: docx_parser, chấm điểm, finalize_expired, seed_demo_*
frontend/           website giảng viên (React)
mobile/toeic_reading/  app sinh viên (Flutter)
docs/
  DEMO.md           hướng dẫn chi tiết: toàn bộ API, kịch bản demo, kiểm thử, Task Scheduler
  docx-format/      đặc tả thẻ của file đề .docx
  samples/          file đề .docx mẫu (DEMO, do nhóm tự soạn – không phải đề thật)
  database/         sơ đồ ERD
  testing/          kiểm thử trường hợp biên, kịch bản Playwright (Edge)
```

> Đề TOEIC thật dùng khi quay video demo **không** có trong repository vì lý do bản quyền. Repo chỉ có các đề DEMO do nhóm tự soạn.

## 1. Cài đặt trước

| Công cụ | Ghi chú |
|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | chạy SQL Server 2022 |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | quản lý Python cho backend; uv tự tải Python 3.14 |
| [Microsoft ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server) | backend kết nối SQL Server qua `pyodbc` |
| [Bun](https://bun.sh) | cài thư viện và build website |
| [Flutter SDK](https://docs.flutter.dev/get-started/install) (Dart ≥ 3.13) + Android Studio (Android Emulator) | chỉ cần nếu chạy app sinh viên |

Các lệnh dưới đây viết cho **PowerShell** trên Windows và chạy từ thư mục gốc của repository.

## 2. Cấu hình `.env`

```powershell
Copy-Item .env.example .env
```

Mở `.env` và thay **mọi** giá trị `changethis`:
- `SECRET_KEY`: một chuỗi ngẫu nhiên bất kỳ.
- `FIRST_SUPERUSER_PASSWORD`: mật khẩu tài khoản giảng viên `admin@example.com`.
- `MSSQL_SA_PASSWORD`: mật khẩu SQL Server, **tối thiểu 8 ký tự, có chữ hoa, chữ thường và chữ số**. Chỉ dùng chữ, số, `-` và `_` để không làm hỏng `DATABASE_URL`.

Không cần sửa gì thêm. SQL Server chạy ở cổng máy `14331`; DB dev là `toeic`, DB test là `toeic_test`.

## 3. Khởi động SQL Server

```powershell
docker compose up -d db
docker compose ps          # chờ cột STATUS báo "healthy" (khoảng 30 giây)
```

## 4. Build website giảng viên

Backend phục vụ luôn website đã build, nên **phải build website trước khi chạy backend**. Thiếu thư mục `backend/app/frontend` thì backend báo lỗi `Frontend directory ... does not exist`.

```powershell
bun install
cd frontend
bun run build              # ghi kết quả vào backend/app/frontend
cd ..
```

## 5. Khởi tạo database và chạy backend

```powershell
cd backend
$env:PYTHONUTF8 = "1"
uv sync
uv run python app/backend_pre_start.py      # chờ SQL Server sẵn sàng, tạo DB "toeic" nếu chưa có
uv run alembic upgrade head                 # tạo bảng
uv run python app/initial_data.py           # tạo tài khoản giảng viên FIRST_SUPERUSER
```

**Nạp dữ liệu DEMO** (nên làm để có sẵn đề và số liệu thống kê):

```powershell
$env:DEMO_TEACHER_PASSWORD = "<mật khẩu tự đặt cho gv.demo>"
$env:DEMO_STUDENT_PASSWORD = "<mật khẩu tự đặt cho sv.demo>"
uv run python -m app.toeic.seed_demo_exams seed --attempts 12
```

Lệnh này tạo:
- 5 đề `[DEMO] TOEIC Reading Practice Test 1–5`, mỗi đề 100 câu, 75 phút;
- 12 lượt thi mẫu cho mỗi đề, để trang Thống kê có số liệu;
- 2 tài khoản demo bên dưới.

Chạy lại nhiều lần không tạo trùng. Muốn xoá **chỉ** dữ liệu DEMO thì chạy `uv run python -m app.toeic.seed_demo_exams remove`.

**Chạy backend:**

```powershell
$env:FASTAPI_ENV = "development"
uv run python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

| Địa chỉ | Nội dung |
|---|---|
| http://localhost:8000 | Website giảng viên |
| http://localhost:8000/docs | Swagger, tài liệu API (nhóm `exams` và `student`) |

## 6. Tài khoản đăng nhập

| Tài khoản | Vai trò | Mật khẩu | Dùng ở |
|---|---|---|---|
| `admin@example.com` | Giảng viên (superuser) | `FIRST_SUPERUSER_PASSWORD` trong `.env` | Website |
| `gv.demo@example.com` | Giảng viên (superuser) | giá trị `DEMO_TEACHER_PASSWORD` | Website |
| `sv.demo@example.com` | Sinh viên | giá trị `DEMO_STUDENT_PASSWORD` | App Android |

Có thể tạo thêm tài khoản sinh viên bằng trang **Sign up** của website. Tài khoản giảng viên không đăng nhập được vào app sinh viên.

## 7. Thử nhanh trên website

1. Đăng nhập `admin@example.com` (hoặc `gv.demo`) → menu **Đề thi TOEIC**.
2. **Import đề** → chọn `docs/samples/TOEIC_Reading_DeMau_LOI_thieu-dap-an_sai-thu-tu.docx` → **Kiểm tra file**.
   - Kết quả mong đợi: hiện 3 lỗi, không tạo đề.
3. Chọn `docs/samples/TOEIC_Reading_DEMO_Practice_1.docx` → **Kiểm tra file**.
   - Xem trước 100 câu: Part 5 có 30 câu, Part 6 có 16 câu, Part 7 có 54 câu.
   - Bấm **Xác nhận tạo đề** để tạo đề Nháp.
4. **Xem & chỉnh sửa**: sửa câu hỏi hoặc đáp án → Lưu.
5. Quay lại danh sách đề → **Xuất bản** (chọn giờ mở, giờ đóng) → **Thống kê**.

Kịch bản demo đầy đủ: [docs/DEMO.md](docs/DEMO.md), mục 4.

## 8. Chạy app sinh viên (Android Emulator)

Backend phải đang chạy ở cổng 8000 (mục 5). Mở một Android Emulator trong Android Studio, rồi chạy:

```powershell
cd mobile/toeic_reading
flutter pub get
flutter devices                       # lấy id thiết bị, ví dụ emulator-5554
flutter run -d emulator-5554          # app gọi API tại http://10.0.2.2:8000 (= máy Windows)
```

Đăng nhập bằng `sv.demo@example.com`, chọn một đề `[DEMO]` đang mở và làm bài.

Với điện thoại thật cùng mạng Wi-Fi, chạy `flutter run --dart-define=API_BASE_URL=http://<IP-LAN-của-máy>:8000`. Bản debug cho phép HTTP; bản release cần HTTPS.

## 9. Kiểm thử

**Backend (pytest)** chạy trên DB riêng `toeic_test`, không đụng tới DB dev. Cần đã build website (mục 4).

```powershell
cd backend
$env:PYTHONUTF8 = "1"
bash scripts/test-mssql.sh        # dùng Git Bash; tự tạo DB test, chạy migration rồi chạy pytest
```

**App Flutter** (unit và widget test, không cần backend):

```powershell
cd mobile/toeic_reading
flutter analyze
flutter test
```

**Các kiểm thử khác** (hướng dẫn chi tiết trong [docs/DEMO.md](docs/DEMO.md) và [docs/testing/playwright-edge/README.md](docs/testing/playwright-edge/README.md)):
- Website bằng Playwright trên Microsoft Edge.
- Integration test của app trên emulator với backend thật.
- 12 trường hợp biên của API (đề chưa mở hoặc đã đóng, hết giờ, phân quyền, nộp nhiều lần…).

## 10. Tự nộp bài hết giờ (tuỳ chọn)

Lượt thi hết giờ được tự nộp ở request kế tiếp chạm tới nó. Để thống kê luôn đủ cả khi không ai mở lại, chạy lệnh sau định kỳ mỗi phút. Hướng dẫn cài bằng Windows Task Scheduler ở [docs/DEMO.md](docs/DEMO.md), mục 7.

```powershell
cd backend
uv run python -m app.toeic.finalize_expired
```

## Tài liệu thêm

| Tài liệu | Nội dung |
|---|---|
| [docs/DEMO.md](docs/DEMO.md) | toàn bộ API, kịch bản demo, kiểm thử, dữ liệu DEMO |
| [docs/docx-format/TAGS.md](docs/docx-format/TAGS.md) | cách soạn file đề `.docx` để import |
| [docs/database/erd.png](docs/database/erd.png) | sơ đồ cơ sở dữ liệu |
| [development.md](development.md), [deployment.md](deployment.md) | tài liệu gốc của template (tiếng Anh) |

## Xử lý sự cố

| Lỗi | Cách xử lý |
|---|---|
| `Frontend directory ... does not exist` | chưa build website, xem mục 4 |
| `Login timeout expired` hoặc không kết nối được DB | `docker compose ps` phải báo `healthy`; kiểm tra `MSSQL_SA_PASSWORD` đủ mạnh, xem mục 2 |
| `Can't open lib 'ODBC Driver 18 for SQL Server'` | chưa cài ODBC Driver 18, xem mục 1 |
| `UnicodeEncodeError` khi chạy lệnh Python | đặt `$env:PYTHONUTF8 = "1"` |
| App báo không kết nối được máy chủ | backend phải chạy với `--host 0.0.0.0 --port 8000`; trong emulator dùng `10.0.2.2`, không dùng `localhost` |
| Windows chặn file `.exe` trong `.venv` | luôn chạy qua `uv run python -m <tool>` như các lệnh ở trên |
