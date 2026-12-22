import { expect, type Page, test } from "@playwright/test"

// Demo video, teacher part: real interactions on Edge, recorded by Playwright.
// Creates ONE new exam, clearly marked [DEMO], in the dev database.
const ROOT = "D:/HUTECH/full-stack-fastapi/full-stack-fastapi-template-0.12.0"
const DOCX = `${ROOT}/docs/samples/TOEIC_Reading_DEMO_Practice_3.docx`
export const VIDEO_TITLE = "[DEMO] Đề minh họa – video demo"

test.use({
  viewport: { width: 1280, height: 800 },
  video: { mode: "on", size: { width: 1280, height: 800 } },
  launchOptions: { slowMo: 250 },
})
test.setTimeout(300_000)


const pause = (page: Page, ms = 1500) => page.waitForTimeout(ms)

async function slowScroll(page: Page, px: number, steps = 6) {
  for (let i = 0; i < steps; i++) {
    await page.mouse.wheel(0, px / steps)
    await page.waitForTimeout(350)
  }
}

test("teacher demo video", async ({ page }) => {
  // hide the dev-only TanStack devtools buttons on every page load
  await page.addInitScript(() => {
    const css =
      ".tsqd-parent-container, .TanStackRouterDevtools, [aria-label*='TanStack'], footer + div > button { display: none !important; }"
    document.addEventListener("DOMContentLoaded", () => {
      const s = document.createElement("style")
      s.textContent = css
      document.head.appendChild(s)
    })
  })

  // 1. login
  await page.goto("/login")
  await pause(page)
  await page.getByPlaceholder("user@example.com").pressSequentially("gv.demo@example.com", { delay: 40 })
  await page.getByPlaceholder("Password").fill(process.env.TEACHER_PW ?? "")
  await pause(page, 800)
  await page.getByRole("button", { name: /log in/i }).click()
  await page.waitForURL((u) => !u.pathname.startsWith("/login"))
  await pause(page, 2500)

  // 2. exam list
  await page.goto("/exams")
  await expect(page.getByText("[DEMO] TOEIC Reading Practice Test 1").first()).toBeVisible()
  await pause(page, 3000)

  // 3. import: an invalid file is refused
  await page.goto("/exams/import")
  await pause(page)
  await page.getByTestId("docx-input").setInputFiles({
    name: "khong-hop-le.docx",
    mimeType: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    buffer: Buffer.from("not a word file"),
  })
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByText(/File không hợp lệ/)).toBeVisible()
  await pause(page, 3000)

  // 4. upload the 100-question DEMO sample, preview
  await page.getByRole("button", { name: "Chọn file khác" }).click()
  await page.getByTestId("docx-input").setInputFiles(DOCX)
  await pause(page, 800)
  await page.getByRole("button", { name: "Kiểm tra file" }).click()
  await expect(page.getByRole("button", { name: "Xác nhận tạo đề" })).toBeVisible({ timeout: 60_000 })
  await expect(page.getByText("Part 7: 54 câu")).toBeVisible()
  await pause(page, 2500)
  await slowScroll(page, 1600, 8)
  await pause(page, 1500)
  await slowScroll(page, -1600, 4)

  // 5. confirm
  await page.getByRole("button", { name: "Xác nhận tạo đề" }).click()
  await pause(page, 1200)
  await page.getByRole("button", { name: "Tạo đề", exact: true }).click()
  await expect(page.getByText(/Đã tạo đề:/)).toBeVisible({ timeout: 60_000 })
  await pause(page, 2500)

  // 6. edit: title + description
  await page.getByRole("link", { name: "Xem & chỉnh sửa" }).click()
  await expect(page.getByText("Chỉnh sửa đề")).toBeVisible()
  await pause(page, 2000)
  await page.getByRole("button", { name: "Sửa thông tin" }).click()
  await pause(page, 800)
  await page.getByLabel("Tên đề").fill("")
  await page.getByLabel("Tên đề").pressSequentially(VIDEO_TITLE, { delay: 30 })
  await page.getByLabel("Mô tả").fill("")
  await page
    .getByLabel("Mô tả")
    .pressSequentially("DỮ LIỆU DEMO – đề import từ docs/samples để quay video, không phải đề TOEIC thật.", {
      delay: 15,
    })
  await pause(page, 1000)
  await page.getByRole("button", { name: "Lưu" }).click()
  await expect(page.getByText(/để quay video/)).toBeVisible()
  await pause(page, 2000)
  await slowScroll(page, 1200, 6)
  await pause(page, 1500)

  // 7. publish from the list
  await page.goto("/exams")
  const row = page.getByRole("row", { name: new RegExp(VIDEO_TITLE.replace(/[[\]]/g, "\\$&")) })
  await expect(row).toBeVisible()
  await pause(page, 1500)
  await row.getByRole("button", { name: "Xuất bản" }).click()
  await pause(page, 2000)
  await page.getByRole("dialog").getByRole("button", { name: "Xuất bản" }).click()
  await expect(row.getByRole("button", { name: "Đóng đề" })).toBeVisible()
  await pause(page, 2500)

  // 8. statistics of a DEMO test that already has (DEMO) attempts
  await page
    .getByRole("row", { name: /Practice Test 1(?! \()/ })
    .first()
    .getByRole("link", { name: "Thống kê" })
    .click()
  await expect(page.getByText("Top 10 câu hỏi sai nhiều nhất")).toBeVisible()
  await pause(page, 3000)
  await slowScroll(page, 1400, 8)
  await pause(page, 3000)
})
