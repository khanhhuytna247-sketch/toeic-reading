import { expect, type Page, test } from "@playwright/test"

const ROOT = "D:/HUTECH/full-stack-fastapi/full-stack-fastapi-template-0.12.0"
const SHOTS = `${ROOT}/docs/screenshots/web`
const DOCX = `${ROOT}/docs/samples/TOEIC_Reading_DEMO_Practice_2.docx`
const shot = (page: Page, name: string, fullPage = false) =>
  page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage })

test.describe.configure({ mode: "serial" })

test("teacher flow on Edge", async ({ page }) => {
  // 1. login
  await page.goto("/login")
  await shot(page, "01-login")
  await page.getByPlaceholder("user@example.com").fill("gv.demo@example.com")
  await page.getByPlaceholder("Password").fill(process.env.TEACHER_PW ?? "")
  await page.getByRole("button", { name: /log in/i }).click()
  await page.waitForURL((u) => !u.pathname.startsWith("/login"))
  await shot(page, "02-dashboard")

  // 2. exam list: 5 DEMO tests, published, 100 questions
  await page.goto("/exams")
  for (let n = 1; n <= 5; n++) {
    const row = page.getByRole("row", {
      name: new RegExp(`\\[DEMO\\] TOEIC Reading Practice Test ${n}(?! \\()`),
    })
    await expect(row.first()).toBeVisible()
    await expect(row.first()).toContainText("100")
  }
  await shot(page, "03-exam-list")

  // 3. invalid DOCX is refused, nothing saved
  await page.goto("/exams/import")
  await page.getByTestId("docx-input").setInputFiles({
    name: "khong-hop-le.docx",
    mimeType:
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    buffer: Buffer.from("not a word file"),
  })
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByText(/File không hợp lệ/)).toBeVisible()
  await shot(page, "04-import-invalid")

  // 4. upload + preview the 100-question sample
  await page.getByRole("button", { name: "Chọn file khác" }).click()
  await page.getByTestId("docx-input").setInputFiles(DOCX)
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByRole("button", { name: "Xác nhận tạo đề" })).toBeVisible({
    timeout: 60_000,
  })
  await expect(page.getByText("100 câu", { exact: true })).toBeVisible()
  await expect(page.getByText("Part 5: 30 câu")).toBeVisible()
  await expect(page.getByText("Part 6: 16 câu")).toBeVisible()
  await expect(page.getByText("Part 7: 54 câu")).toBeVisible()
  await shot(page, "05-import-preview")
  await shot(page, "05b-import-preview-full", true)

  // 5. confirm import
  await page.getByRole("button", { name: "Xác nhận tạo đề" }).click()
  await page.getByRole("button", { name: "Tạo đề", exact: true }).click()
  await expect(page.getByText(/Đã tạo đề:/)).toBeVisible({ timeout: 60_000 })
  await expect(page.getByText(/100 câu hỏi/)).toBeVisible()
  await shot(page, "06-import-done")

  // 6. edit the new exam (its description)
  await page.getByRole("link", { name: "Xem & chỉnh sửa" }).click()
  await page.getByRole("button", { name: "Sửa thông tin" }).click()
  await page
    .getByLabel("Mô tả")
    .fill(
      "DỮ LIỆU DEMO – bản import từ docs/samples, KHÔNG phải đề thi TOEIC thật (kiểm thử CP3).",
    )
  await page.getByRole("button", { name: "Lưu" }).click()
  await expect(page.getByText(/kiểm thử CP3/)).toBeVisible()
  await shot(page, "07-exam-detail-edited")
  const examUrl = page.url()

  // 7. publish it from the list
  await page.goto("/exams")
  const row = page.getByRole("row", {
    name: /\[DEMO\] TOEIC Reading Practice Test 2 \(import DOCX\)/,
  })
  await row.getByRole("button", { name: "Xuất bản" }).click()
  await shot(page, "08-publish-dialog")
  await page.getByRole("dialog").getByRole("button", { name: "Xuất bản" }).click()
  await expect(row).toContainText(/Đang mở|PUBLISHED|Đã xuất bản/i)
  await shot(page, "09-exam-list-published")

  // 8. statistics of a seeded DEMO exam
  await page
    .getByRole("row", { name: /Practice Test 1(?! \()/ })
    .first()
    .getByRole("link", { name: "Thống kê" })
    .click()
  await expect(page.getByText("Có dữ liệu DEMO")).toBeVisible()
  await expect(page.getByText("Top 10 câu hỏi sai nhiều nhất")).toBeVisible()
  await shot(page, "10-analytics", true)
  console.log("imported exam:", examUrl)
})
