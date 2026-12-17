import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const require = createRequire(resolve("C:/Users/Administrator/.cursor/skills/run-to-figma/scripts/package.json"));
const puppeteer = require("puppeteer-core");

const out = resolve(__dirname, "../assets/brief/figma-store-card-px.png");
const url =
  "http://127.0.0.1:8767/" +
  encodeURIComponent("首页改造-方案原型.html") +
  "?capture=brief-store";

const browser = await puppeteer.launch({
  executablePath: "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  headless: true,
  args: ["--hide-scrollbars"],
});
const page = await browser.newPage();
await page.setViewport({ width: 400, height: 220, deviceScaleFactor: 3 });
await page.goto(url, { waitUntil: "networkidle0", timeout: 60000 });
await page.waitForSelector(".brief-card.is-store", { timeout: 15000 });
await new Promise((r) => setTimeout(r, 1000));
const el = await page.$(".brief-card.is-store");
if (!el) throw new Error("store card not found");
const box = await el.boundingBox();
const buf = await el.screenshot({ type: "png" });
writeFileSync(out, buf);
console.log(JSON.stringify({ out, box, bytes: buf.length }));
await browser.close();
