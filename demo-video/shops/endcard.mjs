// Photograph the end card frame by frame:  node endcard.mjs en|es <out-dir>
// Needs playwright-core and Chrome, like render.mjs:  PLAYWRIGHT_CORE=/path/to/playwright-core
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_CORE || "playwright-core");
const [lang = "en", out = "generated/endcard-" + lang] = process.argv.slice(2);
const FPS = 24;
const here = path.dirname(fileURLToPath(import.meta.url));
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(pathToFileURL(path.join(here, "endcard.html")).href + "?lang=" + lang);
await page.evaluate(() => window.ready);
const frames = Math.round((await page.evaluate(() => window.DURATION)) * FPS);
for (let i = 0; i < frames; i++) {
  await page.evaluate(t => window.seek(t), i / FPS);
  await page.screenshot({ path: path.join(out, String(i).padStart(4, "0") + ".png") });
}
await browser.close();
console.log(`${frames} frames in ${out}`);
