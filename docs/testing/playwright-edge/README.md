# Kiểm thử giao diện website bằng Playwright + Microsoft Edge

Dùng Edge có sẵn trên Windows (`channel: "msedge"`), không tải Chrome/Chromium.
Thư mục này độc lập với `frontend/` (không sửa `node_modules` hay lockfile của frontend).

```bash
# 1 lần: cài runner vào một thư mục tạm, KHÔNG tải trình duyệt
mkdir pw && cd pw && npm init -y
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm i -D @playwright/test@1.62.1
cp -r <repo>/docs/testing/playwright-edge/* .

# website :5174, backend :8000, đã seed dữ liệu DEMO (docs/DEMO.md mục 6)
TEACHER_PW='<DEMO_TEACHER_PASSWORD>' node node_modules/@playwright/test/cli.js test
HEADED=1 ...   # mở cửa sổ Edge để quan sát
```

`teacher.spec.ts` chạy luồng giảng viên: đăng nhập → danh sách 5 đề DEMO → DOCX lỗi bị từ chối →
upload `docs/samples/TOEIC_Reading_DEMO_Practice_2.docx` → preview 100 câu (30/16/54) → xác nhận →
sửa mô tả → xuất bản → thống kê. Screenshot ghi vào `docs/screenshots/web/`.
Mỗi lần chạy tạo thêm 1 đề `[DEMO] … (import DOCX)`; xóa được bằng nút xóa (đề chưa có lượt thi).
