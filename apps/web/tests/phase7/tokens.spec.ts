import { test, expect } from "@playwright/test";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { resolveSeedProjectId } from "./setup";

function walk(dir: string, files: string[] = []) {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    const st = statSync(full);
    if (st.isDirectory()) walk(full, files);
    else if (/\.(tsx|ts)$/.test(full)) files.push(full);
  }
  return files;
}

test("zero hex literals in production tsx/ts (dev/palettes excepted) @phase7-smoke", async () => {
  // Resolve relative to this test file so it works from any CWD
  const srcRoot = join(__dirname, "../../src");
  const files = walk(srcRoot).filter(
    (f) => !f.includes("/app/dev/palettes/"),
  );
  const offenders: Array<{ file: string; line: number; match: string }> = [];
  const hex = /#[0-9a-fA-F]{3,8}\b/;
  for (const f of files) {
    const lines = readFileSync(f, "utf8").split("\n");
    lines.forEach((line, i) => {
      const trimmed = line.trim();
      // Ignore comments + blob URLs + legit data-URI fragments
      if (trimmed.startsWith("//") || trimmed.startsWith("*")) return;
      const m = hex.exec(line);
      if (m) offenders.push({ file: f, line: i + 1, match: m[0] });
    });
  }
  expect(
    offenders,
    `hex literals found:\n${offenders.map((o) => `${o.file}:${o.line} ${o.match}`).join("\n")}`,
  ).toEqual([]);
});

test("body uses Georgia serif @phase7-smoke", async ({ page }) => {
  await page.goto("/");
  const family = await page.evaluate(
    () => getComputedStyle(document.body).fontFamily,
  );
  expect(family).toContain("Georgia");
});

test("Palette B tokens are active on :root @phase7-smoke", async ({ page }) => {
  await page.goto("/");
  const bg = await page.evaluate(() =>
    getComputedStyle(document.documentElement)
      .getPropertyValue("--background")
      .trim(),
  );
  const primary = await page.evaluate(() =>
    getComputedStyle(document.documentElement)
      .getPropertyValue("--primary")
      .trim(),
  );
  const radius = await page.evaluate(() =>
    getComputedStyle(document.documentElement)
      .getPropertyValue("--radius")
      .trim(),
  );
  expect(bg.toLowerCase()).toBe("#fafaf7");
  expect(primary.toLowerCase()).toBe("#a02538");
  const normalizedRadius = radius.startsWith(".") ? `0${radius}` : radius;
  expect(normalizedRadius).toBe("0.5rem");
});

test("cards use only token-backed shadows @phase7-smoke", async ({ page }) => {
  const projectId = await resolveSeedProjectId();
  await page.goto(`/projects/${projectId}`);
  const shadows = await page.$$eval('[class*="shadow-"]', (els) =>
    els.map((el) => getComputedStyle(el).boxShadow),
  );
  const TOKEN_ALLOWED_PATTERNS = [
    /rgba\(19, ?17, ?15/, // Palette B --shadow-ambient + --shadow-elevated use this ink
    /^none$/,
  ];
  const invalid = shadows.filter(
    (s) => !TOKEN_ALLOWED_PATTERNS.some((p) => p.test(s)),
  );
  expect(invalid, `non-token shadows: ${JSON.stringify(invalid)}`).toEqual([]);
});
