import { expect, test } from "@playwright/test"

test("Edge opens the teacher website", async ({ page, browser }) => {
  console.log("browser", browser.browserType().name(), browser.version())
  await page.goto("/login")
  await expect(page.getByRole("button", { name: /log in|đăng nhập/i })).toBeVisible()
})
