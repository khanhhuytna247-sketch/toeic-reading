import { expect, type Page, test } from "@playwright/test"

// Screenshots of the teacher website after the Figma restyle.
// Read-only: the import preview is cancelled, the edit form is closed
// without saving, nothing is created in the database.
//   TEACHER_EMAIL=... TEACHER_PW=... node node_modules/@playwright/test/cli.js test teacher-ui
const ROOT = "D:/HUTECH/full-stack-fastapi/full-stack-fastapi-template-0.12.0"
const SHOTS = `${ROOT}/docs/screenshots/teacher`
const DOCX = `${ROOT}/docs/samples/TOEIC_Reading_DEMO_Practice_2.docx`

async function shot(page: Page, name: string, fullPage = false) {
  // dev-only TanStack devtools buttons are not part of the product
  await page.addStyleTag({
    content:
      ".tsqd-parent-container, .TanStackRouterDevtools, [aria-label*='TanStack'], footer + div > button { display: none !important; }",
  })
  await page.waitForTimeout(400)
  await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage })
}

test("teacher UI screenshots on Edge", async ({ page }) => {
  await page.goto("/login")
  await page.getByPlaceholder("user@example.com").fill(process.env.TEACHER_EMAIL ?? "")
  await page.getByPlaceholder("Password").fill(process.env.TEACHER_PW ?? "")
  await shot(page, "00-login")
  await page.getByRole("button", { name: /log in/i }).click()
  await page.waitForURL((u) => !u.pathname.startsWith("/login"))
  await shot(page, "01-dashboard")

  await page.goto("/exams")
  await expect(page.getByText("[DEMO] TOEIC Reading Practice Test 1").first()).toBeVisible()
  await shot(page, "02-exam-list")

  // import: invalid file refused
  await page.goto("/exams/import")
  await page.getByTestId("docx-input").setInputFiles({
    name: "khong-hop-le.docx",
    mimeType:
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    buffer: Buffer.from("not a word file"),
  })
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByText(/File không hợp lệ/)).toBeVisible()
  await shot(page, "03-import-invalid")

  // import: preview of the 100-question DEMO sample, then cancel
  await page.getByRole("button", { name: "Chọn file khác" }).click()
  await page.getByTestId("docx-input").setInputFiles(DOCX)
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByRole("button", { name: "Xác nhận tạo đề" })).toBeVisible({
    timeout: 60_000,
  })
  await shot(page, "04-import-preview")
  await page.getByRole("button", { name: "Hủy" }).first().click()

  // edit: detail of DEMO test 1 + edit dialog (closed without saving)
  await page.goto("/exams")
  await page
    .getByRole("row", { name: /Practice Test 1(?! \()/ })
    .first()
    .getByRole("link", { name: "Xem / Sửa" })
    .click()
  await expect(page.getByText("Chỉnh sửa đề")).toBeVisible()
  await shot(page, "05-edit-exam")
  await page.getByRole("button", { name: "Sửa thông tin" }).click()
  await expect(page.getByLabel("Mô tả")).toBeVisible()
  await shot(page, "06-edit-form")
  await page.getByRole("button", { name: "Hủy" }).first().click()

  // analytics of DEMO test 1
  await page.goto("/exams")
  await page
    .getByRole("row", { name: /Practice Test 1(?! \()/ })
    .first()
    .getByRole("link", { name: "Thống kê" })
    .click()
  await expect(page.getByText("Top 10 câu hỏi sai nhiều nhất")).toBeVisible()
  // taller window instead of fullPage: the sidebar is fixed to the viewport
  await page.setViewportSize({ width: 1440, height: 1340 })
  await shot(page, "07-analytics")
})
