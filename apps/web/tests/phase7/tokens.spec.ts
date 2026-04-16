import { test, expect } from "@playwright/test";

test.describe("@phase7-smoke tokens", () => {
  test("body renders with Georgia serif", async ({ page }) => {
    await page.goto("/");
    const family = await page.evaluate(() => getComputedStyle(document.body).fontFamily);
    expect(family).toContain("Georgia");
  });

  test("Palette B tokens are active on :root", async ({ page }) => {
    await page.goto("/");
    const bg = await page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue("--background").trim()
    );
    const primary = await page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue("--primary").trim()
    );
    const radius = await page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue("--radius").trim()
    );
    // Tailwind v4 / Lightning CSS minifies hex values to lowercase and strips
    // leading zeros from lengths. Compare case-insensitively so authored
    // "#FAFAF7" / "#A02538" / "0.5rem" (UI-SPEC) and the runtime "#fafaf7" /
    // "#a02538" / ".5rem" (post-minify) both pass. Plan acceptance criteria
    // pin the source-level values; runtime values are the same, just minified.
    expect(bg.toLowerCase()).toBe("#fafaf7");
    expect(primary.toLowerCase()).toBe("#a02538");
    const normalizedRadius = radius.startsWith(".") ? `0${radius}` : radius;
    expect(normalizedRadius).toBe("0.5rem");
  });
});
