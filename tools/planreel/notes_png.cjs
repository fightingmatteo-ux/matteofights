// PNG stills of the notes-app plan screenshots: node tools/planreel/notes_png.cjs <notes.html> <outdir>
// Writes <name>-day1.png, -day2.png, -day3.png (one per .note in the page), at 1080-wide reel scale.
// The page comes from `python3 -P tools/planreel/reads.py notes <batch> <dir>`; Geist-latin.woff2 is copied next to it
// from production/editing/reel-kit/editorial/fonts so the type matches on a runner without Apple fonts.
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

(async () => {
  const [page_, out] = process.argv.slice(2);
  if (!page_ || !out) { console.error("usage: notes_png.cjs <notes.html> <outdir>"); process.exit(1); }
  const src = path.resolve(page_);
  const font = path.resolve(__dirname, "../../production/editing/reel-kit/editorial/fonts/Geist-latin.woff2");
  const beside = path.join(path.dirname(src), "Geist-latin.woff2");
  if (fs.existsSync(font) && !fs.existsSync(beside)) fs.copyFileSync(font, beside);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto("file://" + src);
  await page.evaluate(() => document.fonts.ready);
  const notes = await page.$$(".note");
  if (!notes.length) { console.error("no .note in " + src); process.exit(1); }
  const base = path.basename(src, ".html");
  for (let i = 0; i < notes.length; i++) {
    const file = path.join(out, `${base}-day${i + 1}.png`);
    await notes[i].screenshot({ path: file });
    console.log(file);
  }
  await browser.close();
})();
