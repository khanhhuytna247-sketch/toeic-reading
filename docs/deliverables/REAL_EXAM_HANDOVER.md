# Bàn giao – Dọn DEMO và demo bằng đề TOEIC thật (22/12/2026)

Trạng thái dùng trong tài liệu: **PASS** · **PARTIAL** · **FAIL** · **NOT TESTED**

Chỉ thay đổi dữ liệu, tài liệu và kịch bản kiểm thử. Không thay đổi mã nguồn backend, website hay app.

## 1. Dữ liệu DEMO đã dọn – PASS

Chi tiết: [DEMO_CLEANUP_BEFORE.md](DEMO_CLEANUP_BEFORE.md), [DEMO_CLEANUP_AFTER.md](DEMO_CLEANUP_AFTER.md).

- **Phạm vi:** chỉ DB dev `toeic`. Trước khi xoá đã sao lưu `toeic_before_demo_cleanup_20261222.bak` (trong container DB) và chạy `RESTORE VERIFYONLY` đạt.
- **Lệnh:** dùng các lệnh có sẵn `seed_demo_exams remove` (không `--force`) và `seed_demo_attempts --remove`.
- **Đã xoá:**
  - 8 đề `[DEMO]`, gồm đề quay video ngày 22/12;
  - 63 lượt thi DEMO và 6 300 câu trả lời của chúng;
  - 12 tài khoản `demo.student*`.
- **Giữ lại, chờ bạn quyết định:**
  - 2 đề "TOEIC Reading – Đề mẫu số 1": không có nhãn DEMO, nên không chắc là DEMO;
  - các tài khoản `admin`, `h***`, `gv.demo`, `sv.demo`.
- **Không đụng tới:** `toeic_it_test` (55 đề `[DEMO]` của các lần kiểm thử) và `toeic_test`.

## 2. File đề thật đã sử dụng – PASS

| | |
|---|---|
| File bạn chỉ định | `docs/deliverables/Reading v03.docx`: bản chuyển PDF→Word bị vỡ chữ, nhiều phần là ảnh, không dùng làm nguồn chính |
| Nguồn dùng để chép | `C:\Users\asus\Downloads\Reading v03.pdf`. File DOCX trong Downloads trùng SHA-256 với file trong dự án, nên PDF này là bản gốc của nó. Đây là bản scan 29 trang (máy TOSHIBA e-STUDIO), tiêu đề "기출 TEST 03", trang 80–107 của sách. Bản sao: `docs/real_exam/source_Reading_v03.pdf` |
| Xác nhận nội dung | Là đề TOEIC Reading đầy đủ: Part 5 (101–130), Part 6 (131–146, 4 bài), Part 7 (147–200: 10 bài đơn, 2 bài đôi, 3 bài ba). Không phải tài liệu yêu cầu dự án. |
| Đáp án | **Đề gốc không có đáp án.** |

## 3. Validation DOCX – PASS (riêng đáp án: PARTIAL)

Chi tiết: `docs/real_exam/VALIDATION.md` (thư mục local, không commit).

- **File đã tạo:** `docs/real_exam/TOEIC_Reading_v03_tagged.docx`, 4,93 MB.
- **Cách tạo:**
  - Part 5–6 chép thành văn bản, giữ nguyên thứ tự câu và thứ tự A–D;
  - mỗi bài đọc Part 7 là ảnh cắt nguyên từ bản scan (23 ảnh, ảnh xám, lớn nhất 318 KB);
  - đặt `SHUFFLE_Q`/`SHUFFLE_A` = NO để số câu và chữ cái lựa chọn khớp đề in.
- **Kết quả kiểm tra bằng chính parser của backend (`parse_docx`):**
  - 0 lỗi, 0 cảnh báo;
  - 100 câu, đánh số 101–200 liên tục;
  - mỗi câu đủ 4 lựa chọn và đúng 1 đáp án;
  - mỗi chỗ trống `{{n}}` ở Part 6 đều có câu hỏi tương ứng.
- **Đối chiếu bản chép với lớp chữ OCR của PDF:** mọi từ trong 518 đoạn (câu hỏi, lựa chọn, bài đọc) đều có trong OCR. Chỉ một chỗ bị báo khác ("18S"); đã xem ảnh scan và xác nhận bản chép đúng, khác biệt do OCR.
- **Đáp án – PARTIAL:**
  - 100 đáp án do Claude giải từng câu;
  - lời giải kèm căn cứ trích từ đề được đưa vào `[MSSV_HINT]` với ghi chú "chưa đối chiếu đáp án chính thức";
  - **CHƯA XÁC MINH** với đáp án ETS. Cần đối chiếu trước khi dùng điểm chính thức.

## 4. Kết quả import – PASS

- **Cách import:** qua website bằng Microsoft Edge (Playwright), tài khoản giảng viên `admin@example.com` (FIRST_SUPERUSER). Lý do: mật khẩu `gv.demo` không còn được lưu, và tôi không tự đặt lại mật khẩu đó.
- **Kết quả trong CSDL:** đề "TOEIC Reading – Test 3 (Reading v03)", trạng thái PUBLISHED, 100 câu, 27 bài đọc, 23 ảnh, 75 phút.
- **Chỉnh sửa có căn cứ:** thêm vào mô tả ghi chú về trạng thái đáp án và phạm vi sử dụng.
- **Hai lần chạy đầu bị hỏng** vì selector trong kịch bản sai, không phải lỗi hệ thống. Đề Nháp tạo ra ở hai lần đó (chưa có lượt thi) đã bị xoá qua API. Lần chạy thứ 3 đạt và là bản dùng trong video.

## 5. Kiểm tra Teacher Website – PASS (1 lỗi hiển thị nhỏ)

`real-exam.spec.ts`: hai test "import, edit, publish" và "statistics" đều đạt trên Edge. Ảnh chụp t01–t13 nằm trong `docs/screenshots/real_exam/`.

Ở viewport 1280 px, cột thao tác của bảng đề bị cắt và phải cuộn ngang trong bảng. Đây là lỗi hiển thị có từ lần đổi giao diện trước, chức năng không bị ảnh hưởng, và chưa sửa.

## 6. Kiểm tra Flutter – PASS

- **Test:** `integration_test/real_exam_video_test.dart` chạy trên Android Emulator với API dev và đề thật: "All tests passed".
- **Luồng đã chạy qua:**
  - đăng nhập, danh sách đề, bắt đầu thi;
  - Part 5: chọn, đổi rồi hủy đáp án (3/100 → 2/100);
  - Part 6: chỗ trống trong bài đọc;
  - Part 7: bài đọc dạng ảnh và nhóm hai bài đọc;
  - danh sách câu, nộp bài có cảnh báo 92 câu chưa làm;
  - kết quả 8/100, giải thích, lịch sử thi.
- **Lượt thi KIỂM THỬ:** tài khoản `sv.kiemthu4@example.com` (đăng ký qua API, mật khẩu ngẫu nhiên không lưu trong repo). Đây không phải kết quả của sinh viên thật.
- **Ba lần chạy hỏng trước đó:**
  - nguyên nhân: emulator bị ANR khi vừa khởi động lạnh; kịch bản kéo màn hình trúng vùng ảnh nên trang không cuộn;
  - đã sửa trong kịch bản, không sửa app;
  - 3 tài khoản `sv.kiemthu`, `sv.kiemthu2`, `sv.kiemthu3` cùng các lượt thi dở đã bị xoá, để tác vụ finalize không tự nộp chúng và làm nhiễu thống kê.
- **Ảnh chụp s01–s15:** trích từ đoạn ghi màn hình thật.

## 7–8. Video mới và SHA-256 – PASS (chưa có âm thanh)

- **File:** `docs/deliverables/TOEIC_Reading_Real_Exam_Demo.mp4`, 4:35, 1280x800, H.264, 8,3 MB.
- **SHA-256:** `2b34ad0ff56bebddfe9782ecec63c7fa752cb44730b10a6ba8952d2f9ae3dd78`
- **Đã kiểm tra:** giải mã toàn bộ file không lỗi và đã xem khung hình của từng đoạn. Chỉ các thẻ tiêu đề là ảnh tĩnh; mọi thao tác là bản ghi thật.
- **Âm thanh:** không có (không bắt buộc).
- **Video DEMO cũ:** vẫn giữ nguyên, nhưng không còn dùng để bàn giao. Xem [VIDEO_LINK.txt](VIDEO_LINK.txt).

## 9. Word report mới – PASS

`docs/deliverables/BaoCao_TOEIC_Reading_Real_Exam.docx`, sinh bằng `docs/report/make_real_exam_report.py`.

- Theo đúng cấu trúc mẫu: phần đầu, 8 mục, bảng "Đánh giá", "The end".
- 30 ảnh nhúng trực tiếp, 0 ảnh liên kết ngoài. Đã mở lại bằng python-docx và xuất PDF bằng Word: 16 trang.
- Họ tên, MSSV, Lớp để trống.
- Mục 2 (Figma) vẫn dùng ảnh thiết kế. Các mục 3–8 dùng ảnh giao diện thật của đề thật.
- Mặc định file không được commit vì chứa nội dung đề.

## 10. Google Drive – NOT TESTED (chưa upload, chưa có link)

Chưa upload vì hai lý do:
- connector phải gửi nội dung file trực tiếp trong lời gọi, không chứa được file nhị phân 8 MB;
- chưa có xác nhận được phép chia sẻ nội dung đề.

Cách upload thủ công có trong [VIDEO_LINK.txt](VIDEO_LINK.txt). Không có link nào được bịa ra.

## 11. Bảo mật / GitHub

- **Thêm vào `.gitignore`:**
  - `/docs/real_exam/` (PDF gốc, DOCX đề thật, dữ liệu đáp án, script chuyển đổi);
  - `/docs/deliverables/Reading v03.docx`;
  - `/docs/deliverables/*Real_Exam*` (video và báo cáo đề thật);
  - `/docs/screenshots/real_exam/`.
- **Quét các file sẽ commit:** không có mật khẩu, SECRET_KEY, mật khẩu SA, token Figma hay JWT. `.env` và log đều bị ignore.
- **Git:** không rewrite lịch sử, không force push, không public repository. Repo không có remote nên không push được. Tài liệu và kịch bản kiểm thử được commit local trên `main` (không gồm đề thật, video, báo cáo đề thật).
- **Chạy lại trước khi commit:** `real-exam.spec.ts` › "statistics" đạt trên Edge (chỉ đọc). Test "import, edit, publish" không chạy lại vì sẽ tạo thêm một bản đề thật trùng tên. `real_exam_video_test.dart` đạt với tài khoản kiểm thử tạm `sv.kiemthu5`, sau đó đã xoá tài khoản này cùng lượt thi của nó để thống kê giữ nguyên.

## Nội dung chưa kiểm chứng

1. 100 đáp án chưa được đối chiếu với đáp án ETS chính thức.
2. Quyền sử dụng và chia sẻ đề thật ngoài môi trường nội bộ.
3. Upload Google Drive.
4. Các bộ test Playwright có sẵn của template (`frontend/tests`) không được chạy lại; mã nguồn không đổi.
5. 2 đề "Đề mẫu số 1" và DB `toeic_it_test` chưa được dọn, chờ bạn quyết định.
