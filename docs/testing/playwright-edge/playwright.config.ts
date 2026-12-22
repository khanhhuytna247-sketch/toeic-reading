import { defineConfig } from "@playwright/test"

export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 120_000,
  expect: { timeout: 30_000 },
  reporter: "list",
  use: {
    baseURL: "http://localhost:5174",
    browserName: "chromium",
    channel: "msedge",
    headless: !process.env.HEADED,
    viewport: { width: 1440, height: 900 },
  },
})
