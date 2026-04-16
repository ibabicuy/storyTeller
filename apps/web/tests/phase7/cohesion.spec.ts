import { test, expect } from "@playwright/test";

test.describe("@phase7-smoke cohesion", () => {
  test("home route renders without runtime error", async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (err) => errors.push(err.message));
    await page.goto("/");
    await page.waitForLoadState("networkidle");
    expect(errors, `runtime errors on /: ${errors.join(", ")}`).toEqual([]);
  });

  test("/dev/palettes renders three palette cards", async ({ page }) => {
    await page.goto("/dev/palettes");
    const sections = page.locator("section[data-palette]");
    await expect(sections).toHaveCount(3);
    await expect(sections.nth(0)).toHaveAttribute("data-palette", "A");
    await expect(sections.nth(1)).toHaveAttribute("data-palette", "B");
    await expect(sections.nth(2)).toHaveAttribute("data-palette", "C");
  });

  test("cross-surface journey stub", async ({ page }) => {
    await page.goto("/");
    test.fixme(
      true,
      "awaiting Slice 6 — full cohesion journey with visual snapshots (Plan 07-06)",
    );
  });
});
