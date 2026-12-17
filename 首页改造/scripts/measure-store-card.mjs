import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const require = createRequire(
  resolve("C:/Users/Administrator/.cursor/skills/run-to-figma/scripts/package.json")
);
const puppeteer = require("puppeteer-core");

const url =
  "http://127.0.0.1:8768/" +
  encodeURIComponent("首页改造-方案原型.html") +
  "?capture=brief-store";

const browser = await puppeteer.launch({
  executablePath: "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  headless: true,
  args: ["--hide-scrollbars"],
});
const page = await browser.newPage();
await page.setViewport({ width: 400, height: 220, deviceScaleFactor: 1 });
await page.goto(url, { waitUntil: "networkidle0", timeout: 60000 });
await page.waitForSelector(".brief-card.is-store");
await new Promise((r) => setTimeout(r, 800));

const geom = await page.evaluate(() => {
  const card = document.querySelector(".brief-card.is-store");
  const bubbleWrap = document.querySelector(".store-bubble-wrap");
  const bubble = document.querySelector(".store-bubble");
  const tip = document.querySelector(".store-bubble__tip");
  const plot = document.querySelector(".store-chart-plot");
  const axis = document.querySelector(".store-axis");
  const svg = document.querySelector("#storeChartSvg");
  const todayDot = document.querySelector("#storeTodayDot");
  const maxDot = document.querySelector("#storeMaxDot");
  const maxTag = document.querySelector("#storeMaxTag");
  const cr = card.getBoundingClientRect();
  function rel(el) {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return {
      x: r.left - cr.left,
      y: r.top - cr.top,
      w: r.width,
      h: r.height,
      left: el.style.left || null,
      top: el.style.top || null,
    };
  }
  return {
    card: { w: cr.width, h: cr.height },
    bubbleWrap: rel(bubbleWrap),
    bubble: rel(bubble),
    tip: rel(tip),
    plot: rel(plot),
    axis: rel(axis),
    svg: rel(svg),
    todayDot: rel(todayDot),
    maxDot: rel(maxDot),
    maxTag: {
      ...rel(maxTag),
      text: maxTag ? maxTag.textContent : null,
      hidden: maxTag ? maxTag.hidden : true,
      className: maxTag ? maxTag.className : null,
    },
    svgHTML: svg ? svg.innerHTML : null,
  };
});

writeFileSync(resolve(__dirname, "../assets/brief/store-card-measure.json"), JSON.stringify(geom, null, 2));
console.log(JSON.stringify({
  card: geom.card,
  bubbleWrap: geom.bubbleWrap,
  tip: geom.tip,
  plot: geom.plot,
  axis: geom.axis,
  todayDot: geom.todayDot,
  maxDot: geom.maxDot,
  maxTag: geom.maxTag,
}, null, 2));
await browser.close();
