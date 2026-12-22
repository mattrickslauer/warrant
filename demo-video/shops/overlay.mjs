// Photograph the app-screen overlay frame by frame, with a clear background:
//   node overlay.mjs en|es <plan.json> <out-dir> [seconds,to,test]
// The plan (written by cut.py) says when each screen is up. Needs playwright-core and Chrome:
//   PLAYWRIGHT_CORE=/path/to/node_modules/playwright-core
import { createRequire } from "node:module";
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_CORE || "playwright-core");
const [lang, planFile, out, test] = process.argv.slice(2);
const FPS = 24;
const here = path.dirname(fileURLToPath(import.meta.url));
const plan = JSON.parse(readFileSync(planFile, "utf8"));
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(pathToFileURL(path.join(here, "overlay.html")).href + "?lang=" + lang);
await page.evaluate(p => window.setPlan(p), plan.screens);
await page.evaluate(() => window.ready);
const name = i => path.join(out, String(i).padStart(4, "0") + ".png");
if (test) {
  for (const t of test.split(",").map(Number)) {
    await page.evaluate(s => window.seek(s), t);
    await page.screenshot({ path: path.join(out, `test-${t}.png`), omitBackground: true });
  }
} else {
  const frames = Math.round(plan.seconds * FPS);
  let blank = null, shown = 0;
  for (let i = 0; i < frames; i++) {
    const visible = await page.evaluate(s => window.seek(s), i / FPS);
    if (!visible && blank !== null) { copyFileSync(name(blank), name(i)); continue; }
    await page.screenshot({ path: name(i), omitBackground: true });
    if (!visible) blank = i; else shown++;
  }
  console.log(`${frames} frames in ${out}, ${shown} with a screen`);
}
await browser.close();
