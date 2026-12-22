# Đặc tả bộ thẻ (Tags) cho file Word đề thi TOEIC Reading

Mỗi thẻ bắt đầu bằng **mã sinh viên**: `[MSSV_TEN_THE]` (thay `MSSV` bằng mã sinh viên thật,
ví dụ `[2386400700_Q]`). Mỗi thẻ nằm ở đầu một đoạn (paragraph); giá trị viết ngay sau thẻ.

| Thẻ | Ý nghĩa | Yêu cầu (a–e của đề) |
|---|---|---|
| `[MSSV_EXAM_START]` / `[MSSV_EXAM_END]` | Bắt đầu / kết thúc đề | a |
| `[MSSV_TITLE] <tên đề>` | Tên đề thi | a |
| `[MSSV_DURATION] 75` | Thời gian làm bài (phút) | a |
| `[MSSV_PART] 5\|6\|7` … `[MSSV_PART_END]` | Bắt đầu / kết thúc một Part | a |
| `[MSSV_DIRECTIONS] <text>` | Hướng dẫn của Part | a |
| `[MSSV_GROUP_START] <loại>` … `[MSSV_GROUP_END]` | Nhóm câu hỏi: `STANDALONE` (Part 5), `TEXT_COMPLETION` (Part 6), `SINGLE_PASSAGE` / `DOUBLE_PASSAGE` / `TRIPLE_PASSAGE` (Part 7) | a |
| `[MSSV_INSTRUCTION] <text>` | Ví dụ "Questions 131-134 refer to the following advertisement." | a |
| `[MSSV_PASSAGE] <tiêu đề>` … `[MSSV_PASSAGE_END]` | Bài đọc (các đoạn văn nằm giữa 2 thẻ). Part 6: chỗ trống ghi `{{131}}` | a |
| `[MSSV_IMAGE] <tiêu đề>` | Bài đọc dạng hình ảnh (Part 7): **chèn ảnh vào file Word** (Insert > Pictures) ngay sau thẻ — xem mục *Hình ảnh* | a |
| `[MSSV_Q] <số>. <nội dung>` | Câu hỏi (Part 6 chỉ ghi số thứ tự) | a |
| `[MSSV_A]` `[MSSV_B]` `[MSSV_C]` `[MSSV_D]` | 4 đáp án | a |
| `[MSSV_ANSWER] A\|B\|C\|D` | **Đáp án đúng** | b |
| `[MSSV_HINT] <text>` | **Gợi ý trả lời** (chỉ hiển thị sau khi nộp bài) | c |
| `[MSSV_SHUFFLE_Q] YES\|NO` | **Cho phép hoán vị câu hỏi** (đặt ở đầu đề hoặc trong nhóm) | d |
| `[MSSV_SHUFFLE_A] YES\|NO` | **Cho phép hoán vị đáp án** của câu hỏi | e |

## Quy tắc kiểm tra khi import (sai → hủy toàn bộ, không lưu CSDL)

1. Có đủ `EXAM_START`, `TITLE`, `DURATION`, `EXAM_END`; mọi `PART`/`GROUP`/`PASSAGE` đều được đóng.
2. Part chỉ là 5, 6 hoặc 7.
3. Mỗi câu có đủ 4 đáp án A–D và đúng **1** `ANSWER` thuộc A–D.
4. Số thứ tự câu tăng liên tục, không trùng (101, 102, …).
5. Khoảng "Questions X-Y" trong `INSTRUCTION` khớp với số câu của nhóm.
6. Part 6: mỗi `{{n}}` trong bài đọc có câu hỏi số `n` tương ứng.

7. Bảng (table) Word chưa được hỗ trợ trong phần đề: chuyển thành văn bản hoặc ảnh.

## Hình ảnh (ảnh nhúng trong DOCX)

Ảnh được lấy trực tiếp từ file Word (không dùng đường dẫn trên máy giảng viên) và gắn vào **đúng bài đọc** theo vị trí:

- Ảnh nằm **giữa** `[MSSV_PASSAGE]` … `[MSSV_PASSAGE_END]` → ảnh của bài đọc đó (bài đọc vừa có chữ vừa có ảnh).
- Ảnh nằm ngay **sau** `[MSSV_IMAGE] <tiêu đề>` (cùng đoạn hoặc đoạn kế tiếp, trước thẻ tiếp theo) → bài đọc chỉ có ảnh.
- Mỗi bài đọc tối đa **1 ảnh**; nhiều ảnh → tách thành nhiều PASSAGE / IMAGE.
- Ảnh ở nơi khác trong đề (trong câu hỏi, đáp án, Part 5…) → **lỗi** có số đoạn, vì không xác định được ảnh thuộc bài đọc nào. Ảnh ngoài `EXAM_START`…`EXAM_END` (logo) được bỏ qua.
- Định dạng: PNG, JPEG, GIF, WEBP (kiểm tra theo nội dung file, không theo đuôi); tối đa 5 MB/ảnh; ảnh "liên kết" (linked) thay vì nhúng → lỗi.

Ảnh được lưu trong CSDL (bảng `exam_image`, ảnh trùng nội dung chỉ lưu 1 lần) và trả về qua API dưới dạng
`image_url` = `/api/v1/images/<id>` (cần đăng nhập).

## File mẫu

- `../samples/TOEIC_Reading_DeMau_Tags.docx` – file hợp lệ (Part 5: 101–104, Part 6: 131–134, Part 7: 147–148).
- `../samples/TOEIC_Reading_DeMau_LOI_thieu-dap-an_sai-thu-tu.docx` – file lỗi cố ý (câu 103 thiếu đáp án, câu 150 sai thứ tự) để demo chức năng báo lỗi.
- `../samples/make_docx.py` – script sinh lại file mẫu: `uv run --with python-docx python make_docx.py . <MSSV>`.
