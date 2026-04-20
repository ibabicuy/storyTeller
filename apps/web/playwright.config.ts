import { defineConfig, devices } from "@playwright/test";

// Env defaults for phase7 helper that calls the API directly (not via browser proxy).
// API_BASE_URL: Docker maps host:8001 → container:8000.
// SEED_PROJECT_ID: The Lantern Dossier of Auric Bay — seeded demo project with curated
//   characters, relationships, and timeline data. Stable ID prevents picking up ephemeral
//   test-created projects that have no processed content.
if (!process.env.API_BASE_URL) process.env.API_BASE_URL = "http://localhost:8001";
if (!process.env.SEED_PROJECT_ID)
  process.env.SEED_PROJECT_ID = "aa1b4ca7-fa14-4683-aa79-04f3105c271b";

export default defineConfig({
  testDir: "./tests",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  reporter: "list",
  expect: {
    toHaveScreenshot: {
      maxDiffPixelRatio: 0.01,
      animations: "disabled",
    },
  },
  use: {
    baseURL: process.env.PLAYWRIGHT_BASE_URL ?? "http://127.0.0.1:3001",
    trace: "on-first-retry",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
});
