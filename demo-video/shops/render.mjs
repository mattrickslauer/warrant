#!/usr/bin/env node
// Records the mechanic-shop pitch film from film.html, one picture per frame.
//
//   node render.mjs en                 -> web/public/demo/warrant-shops-en.mp4 (+ poster .jpg)
//   node render.mjs es
//   node render.mjs en --shot 24.5     -> one still of second 24.5 (several: 4.5,21,59), path printed
//   node render.mjs en --voice vo.wav  -> lays a recorded voice track under the picture
//
// Needs playwright-core and Google Chrome. If playwright-core is not installed here, point
// PLAYWRIGHT_CORE at any copy of it:  PLAYWRIGHT_CORE=/path/to/node_modules/playwright-core
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "../..");
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_CORE || "playwright-core");

const args = process.argv.slice(2);
const lang = args[0] === "es" ? "es" : "en";
const flag = name => { const i = args.indexOf(name); return i < 0 ? null : args[i + 1]; };
const shot = flag("--shot"), voice = flag("--voice"), outDir = flag("--out") || join(root, "web/public/demo");
const FPS = 30;

const copy = readFileSync(join(root, "web/src/app/demo/copy.json"), "utf8");
const qr = readFileSync(join(here, "qr-demo.svg"), "utf8");   // points at warrant.tools/demo

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
await page.addInitScript(`window.COPY = ${copy}; window.QR = ${JSON.stringify(qr)};`);
await page.goto(pathToFileURL(join(here, "film.html")).href + `?lang=${lang}`);
await page.evaluate(() => window.ready);
const duration = await page.evaluate(() => window.DURATION);
mkdirSync(outDir, { recursive: true });

if (shot !== null) {
  const times = shot.split(",").map(Number);
  for (const t of times) {
    await page.evaluate(t => window.seek(t), t);
    const p = join(outDir, `shot-${lang}-${String(t).replace(".", "_")}.jpg`);
    writeFileSync(p, await page.screenshot({ type: "jpeg", quality: 88 }));
    console.log(p);
  }
  await browser.close();
  process.exit(0);
}

const out = join(outDir, `warrant-shops-${lang}.mp4`);
const ff = spawn("ffmpeg", [
  "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-",
  ...(voice ? ["-i", voice, "-c:a", "aac", "-b:a", "160k", "-shortest"] : []),
  // JPEG frames are full-range; phones and messaging apps expect the ordinary TV range, so
  // convert once here or the yellow and the blue shift on some players.
  "-vf", "scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p",
  "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
  "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-movflags", "+faststart", out,
], { stdio: ["pipe", "inherit", "inherit"] });
const done = new Promise((ok, no) => ff.on("close", c => (c === 0 ? ok() : no(new Error("ffmpeg exited " + c)))));

const frames = Math.round(duration * FPS);
for (let f = 0; f < frames; f++) {
  await page.evaluate(t => window.seek(t), f / FPS);
  const jpg = await page.screenshot({ type: "jpeg", quality: 96 });
  if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once("drain", r));
  if (f % 300 === 0) console.log(`${lang}: frame ${f} of ${frames}`);
}
ff.stdin.end();
await done;

// the still the page shows before anyone presses play: the loop, fully drawn
await page.evaluate(() => window.seek(59.5));
writeFileSync(join(outDir, `warrant-shops-${lang}.jpg`), await page.screenshot({ type: "jpeg", quality: 86 }));
await browser.close();
console.log("wrote", out);
