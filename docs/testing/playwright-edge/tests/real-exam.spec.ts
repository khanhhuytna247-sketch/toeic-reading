import fs from "node:fs"
import { expect, type Page, test } from "@playwright/test"

// Real-exam demo, teacher part (Edge, recorded by Playwright).
// Imports the tagged DOCX of the real test (docs/real_exam/, local only, not
// committed) through the website, edits the description and publishes it.
// Credentials come from TEACHER_EMAIL / TEACHER_PW (never stored here).
const ROOT = "D:/HUTECH/full-stack-fastapi/full-stack-fastapi-template-0.12.0"
const DOCX = `${ROOT}/docs/real_exam/TOEIC_Reading_v03_tagged.docx`
const SHOTS = `${ROOT}/docs/screenshots/real_exam`
export const REAL_TITLE = "TOEIC Reading – Test 3 (Reading v03)"
const DESCRIPTION =
  "Đề TOEIC Reading thật (Test 3, file Reading v03) – 100 câu Part 5–7, 75 phút. " +
  "Đáp án do nhóm tự giải, chưa đối chiếu đáp án chính thức. Chỉ dùng trong môi trường trình diễn nội bộ."

test.use({
  viewport: { width: 1280, height: 800 },
  video: { mode: "on", size: { width: 1280, height: 800 } },
  launchOptions: { slowMo: 200 },
  actionTimeout: 30_000,
})
test.setTimeout(600_000)

const pause = (page: Page, ms = 1500) => page.waitForTimeout(ms)
const shot = (page: Page, name: string, fullPage = false) =>
  page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage })

async function slowScroll(page: Page, px: number, steps = 6) {
  for (let i = 0; i < steps; i++) {
    await page.mouse.wheel(0, px / steps)
    await page.waitForTimeout(350)
  }
}

async function hideDevtools(page: Page) {
  await page.addInitScript(() => {
    const css =
      ".tsqd-parent-container, .TanStackRouterDevtools, [aria-label*='TanStack'], footer + div > button { display: none !important; }"
    document.addEventListener("DOMContentLoaded", () => {
      const s = document.createElement("style")
      s.textContent = css
      document.head.appendChild(s)
    })
  })
}

async function login(page: Page) {
  await page.goto("/login")
  await pause(page)
  await page
    .getByPlaceholder("user@example.com")
    .pressSequentially(process.env.TEACHER_EMAIL ?? "", { delay: 40 })
  await page.getByPlaceholder("Password").fill(process.env.TEACHER_PW ?? "")
  await pause(page, 800)
  await page.getByRole("button", { name: /log in/i }).click()
  await page.waitForURL((u) => !u.pathname.startsWith("/login"))
}

test("real exam – import, edit, publish", async ({ page }) => {
  fs.mkdirSync(SHOTS, { recursive: true })
  await hideDevtools(page)

  // 1. login + dashboard
  await login(page)
  await pause(page, 2000)
  await shot(page, "t01-dashboard")

  // 2. exam list (DEMO data removed)
  await page.goto("/exams")
  await expect(page.getByRole("heading", { name: "Đề thi TOEIC Reading" })).toBeVisible()
  await pause(page, 2500)
  await shot(page, "t02-exam-list-before")

  // 3. import the real exam DOCX
  await page.goto("/exams/import")
  await pause(page)
  await page.getByTestId("docx-input").setInputFiles(DOCX)
  await pause(page, 1000)
  await shot(page, "t03-import-selected")
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByRole("button", { name: "Xác nhận tạo đề" })).toBeVisible({ timeout: 120_000 })
  await expect(page.getByText("Part 5: 30 câu")).toBeVisible()
  await expect(page.getByText("Part 6: 16 câu")).toBeVisible()
  await expect(page.getByText("Part 7: 54 câu")).toBeVisible()
  await pause(page, 2500)
  await shot(page, "t04-preview-summary")

  // 4. preview Part 5 / 6 / 7
  await slowScroll(page, 900, 5)
  await pause(page, 1500)
  await shot(page, "t05-preview-part5")
  await page.getByRole("tab", { name: "Part 6" }).click()
  await pause(page, 1500)
  await slowScroll(page, 500, 4)
  await pause(page, 2000)
  await shot(page, "t06-preview-part6")
  await page.getByRole("tab", { name: "Part 7" }).click()
  await pause(page, 2000)
  await expect(page.locator("img[alt]").first()).toBeVisible({ timeout: 30_000 })
  await slowScroll(page, 700, 5)
  await pause(page, 2500)
  await shot(page, "t07-preview-part7")
  await slowScroll(page, 2400, 10)
  await pause(page, 1500)
  await slowScroll(page, -6000, 6)
  await pause(page, 1000)

  // 5. confirm
  await page.getByRole("button", { name: "Xác nhận tạo đề" }).click()
  await pause(page, 1200)
  await page.getByRole("button", { name: "Tạo đề", exact: true }).click()
  await expect(page.getByText(/Đã tạo đề:/)).toBeVisible({ timeout: 120_000 })
  await pause(page, 2500)
  await shot(page, "t08-imported")

  // 6. edit the description (status of the answer key)
  await page.getByRole("link", { name: "Xem & chỉnh sửa" }).click()
  await expect(page.getByRole("heading", { name: REAL_TITLE })).toBeVisible({ timeout: 30_000 })
  await pause(page, 2000)
  await page.getByRole("button", { name: "Sửa thông tin" }).click()
  await pause(page, 800)
  await page.getByLabel("Mô tả").fill("")
  await page.getByLabel("Mô tả").pressSequentially(DESCRIPTION, { delay: 8 })
  await pause(page, 1000)
  await shot(page, "t09-edit-form")
  await page.getByRole("button", { name: "Lưu" }).click()
  await expect(page.getByText(/Chỉ dùng trong môi trường trình diễn nội bộ/)).toBeVisible()
  await pause(page, 2000)
  await shot(page, "t10-exam-detail")
  await slowScroll(page, 1500, 6)
  await pause(page, 1500)

  // 7. publish from the list
  await page.goto("/exams")
  const row = page.getByRole("row", { name: new RegExp(REAL_TITLE.replace(/[()[\]]/g, "\\$&")) })
  await expect(row).toBeVisible()
  await pause(page, 1500)
  await row.getByRole("button", { name: "Xuất bản" }).click()
  await pause(page, 2000)
  await shot(page, "t11-publish-dialog")
  await page.getByRole("dialog").getByRole("button", { name: "Xuất bản" }).click()
  await expect(row.getByRole("button", { name: "Đóng đề" })).toBeVisible()
  await pause(page, 2500)
  await shot(page, "t12-published")
})

test("real exam – statistics", async ({ page }) => {
  await hideDevtools(page)
  await login(page)
  await page.goto("/exams")
  const row = page.getByRole("row", { name: new RegExp(REAL_TITLE.replace(/[()[\]]/g, "\\$&")) })
  await expect(row).toBeVisible()
  await pause(page, 1500)
  await row.getByRole("link", { name: "Thống kê" }).click()
  await expect(page.getByText("Top 10 câu hỏi sai nhiều nhất")).toBeVisible()
  await pause(page, 2500)
  await shot(page, "t13-statistics")
  await slowScroll(page, 1400, 8)
  await pause(page, 3000)
})
