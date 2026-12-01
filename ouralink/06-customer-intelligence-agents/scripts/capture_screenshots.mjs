// Captures the seven dashboard pages as README screenshots.
// Run after `make run-api` and `make run-dashboard`, once real feedback has been ingested and scored:
//   npm i -D playwright && npx playwright install chromium
//   node scripts/capture_screenshots.mjs            (or BASE=http://localhost:8501 node ...)
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const BASE = process.env.BASE ?? "http://localhost:8501";
const OUT = "docs/screenshots";
const QUESTION = process.env.QUESTION ?? "What do parents say about remembering school deadlines?";
const PAGES = [
  ["01-home", "/"],
  ["02-ingest", "/Ingest"],
  ["03-pain-points", "/Pain_Points"],
  ["04-feature-requests", "/Feature_Requests"],
  ["05-opportunities", "/Opportunities"],
  ["07-report", "/Weekly_Report"],
];

mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });

async function settle() {
  // Streamlit renders over a websocket: wait until it stops showing the "running" indicator.
  await page.waitForSelector('[data-testid="stApp"]', { timeout: 30000 });
  await page.waitForFunction(() => !document.querySelector('[data-testid="stStatusWidget"]'), null, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(1500);
}

for (const [name, path] of PAGES) {
  await page.goto(BASE + path);
  await settle();
  await page.screenshot({ path: `${OUT}/${name}.png`, fullPage: true });
  console.log(`saved ${OUT}/${name}.png`);
}

// Research Copilot: ask one question so the screenshot shows a grounded answer with sources.
await page.goto(BASE + "/Chat");
await settle();
await page.getByRole("textbox").last().fill(QUESTION);
await page.keyboard.press("Enter");
await page.waitForTimeout(3000);
await settle();
await page.screenshot({ path: `${OUT}/06-chat.png`, fullPage: true });
console.log(`saved ${OUT}/06-chat.png`);

await browser.close();
