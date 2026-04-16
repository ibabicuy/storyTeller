import { test, expect } from "@playwright/test";

test.use({ reducedMotion: "reduce" });

test.describe("@phase7-smoke reduced motion", () => {
  test("prefers-reduced-motion is honored", async ({ page }) => {
    // NOTE: fixme must come BEFORE assertions so Playwright skips the test
    // body. The actual prefers-reduced-motion emulation happens via test.use()
    // above; this test will be un-fixmed once Slices 3-5 wire useMotionPreset
    // into the animated surfaces (tabContentVariants, cardSelectVariants,
    // drawerContentVariants, panelVariants) and we can assert real animation
    // collapse on the rendered motion targets.
    test.fixme(
      true,
      "awaiting Slices 3-5 — useMotionPreset wired into tabContentVariants, cardSelectVariants, drawerContentVariants, panelVariants",
    );
    await page.goto("/");
    const mq = await page.evaluate(() =>
      window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    );
    expect(mq).toBe(true);
  });
});
