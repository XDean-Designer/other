import { readFileSync, writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const measure = JSON.parse(
  readFileSync(resolve(__dirname, "../assets/brief/store-card-measure.json"), "utf8")
);

const SX = measure.plot.w / 100; // 3.4
const SY = measure.plot.h / 100; // 0.5

function mapPath(d) {
  // Map numbers in path: odd positions in pairs are x,y — safer: replace all number tokens with scaled by alternating x/y for M/L/C commands.
  // Use a state machine on SVG path.
  const tokens = d.match(/[MmLlHhVvCcSsQqTtAaZz]|-?\d*\.?\d+(?:e[-+]?\d+)?/g) || [];
  let i = 0;
  let out = "";
  let cmd = "";
  let numsForCmd = 0;
  let numIdx = 0;

  function emitNum(n, isX) {
    const v = isX ? n * SX : n * SY;
    out += (out.endsWith(" ") || out.endsWith(",") || /[A-Za-z]$/.test(out) ? "" : " ") + v.toFixed(3);
  }

  while (i < tokens.length) {
    const t = tokens[i++];
    if (/^[MmLlHhVvCcSsQqTtAaZz]$/.test(t)) {
      cmd = t;
      out += (out ? " " : "") + t;
      numIdx = 0;
      continue;
    }
    const n = parseFloat(t);
    const abs = cmd.toUpperCase();
    if (abs === "H") {
      emitNum(n, true);
    } else if (abs === "V") {
      emitNum(n, false);
    } else if (abs === "Z") {
      // no nums
    } else {
      // pairs x,y
      emitNum(n, numIdx % 2 === 0);
      numIdx++;
    }
  }
  return out;
}

const html = measure.svgHTML;
const pathRe = /<path d="([^"]+)"([^>]*)>/g;
const paths = [];
let m;
while ((m = pathRe.exec(html))) {
  const d = m[1];
  const attrs = m[2];
  const isFill = /fill="url\(#storeGrad\)"/.test(attrs);
  const isStroke = /stroke="#7FA8BC"/.test(attrs);
  paths.push({ d: mapPath(d), isFill, isStroke });
}

const plot = measure.plot;
const tip = measure.tip;
const bubble = measure.bubble;
const axis = measure.axis;
const today = measure.todayDot;
const maxD = measure.maxDot;
const maxT = measure.maxTag;

const hLines = [0, plot.h / 3, (2 * plot.h) / 3, plot.h];
const vLines = [plot.w * 0.2, plot.w * 0.4, plot.w * 0.6, plot.w * 0.8, plot.w];

const grid = [
  ...hLines.map(
    (y) =>
      `<line x1="${plot.x}" y1="${plot.y + y}" x2="${plot.x + plot.w}" y2="${plot.y + y}" stroke="#A8B8C2" stroke-opacity="0.32" stroke-width="1"/>`
  ),
  ...vLines.map(
    (x) =>
      `<line x1="${plot.x + x}" y1="${plot.y}" x2="${plot.x + x}" y2="${plot.y + plot.h}" stroke="#A8B8C2" stroke-opacity="0.32" stroke-width="1"/>`
  ),
].join("\n  ");

const tipMidX = tip.x + tip.w / 2;
const tipPoly = `${tip.x},${tip.y} ${tip.x + tip.w},${tip.y} ${tipMidX},${tip.y + tip.h}`;

const chartPaths = paths
  .map((p) => {
    if (p.isFill) {
      return `<path d="${p.d}" transform="translate(${plot.x},${plot.y})" fill="url(#storeGrad)" stroke="none"/>`;
    }
    if (p.isStroke) {
      return `<path d="${p.d}" transform="translate(${plot.x},${plot.y})" fill="none" stroke="#7FA8BC" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>`;
    }
    return "";
  })
  .join("\n  ");

const dashX = plot.x + 80 * SX;
const dashY2 = plot.y + 24.75 * SY;

const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="366" height="141" viewBox="0 0 366 141" fill="none">
  <defs>
    <linearGradient id="storeGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7FA8BC" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#7FA8BC" stop-opacity="0"/>
    </linearGradient>
    <filter id="cardShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="rgb(40,64,84)" flood-opacity="0.1"/>
    </filter>
  </defs>

  <!-- card -->
  <rect x="0.5" y="0.5" width="365" height="140" rx="20" fill="#FFFFFF" stroke="rgba(74,125,148,0.12)" stroke-width="0.5" filter="url(#cardShadow)"/>

  <!-- bubble body -->
  <rect x="${bubble.x}" y="${bubble.y}" width="${bubble.w}" height="${bubble.h}" rx="12" fill="#E3EEF3"/>
  <!-- tip triangle -->
  <polygon points="${tipPoly}" fill="#E3EEF3"/>

  <!-- title -->
  <text x="${bubble.x + 12}" y="${bubble.y + 22}" fill="#4A7D94" font-family="Noto Sans SC, PingFang SC, sans-serif" font-size="13" font-weight="700">店铺营收</text>
  <!-- amount -->
  <text x="${bubble.x + bubble.w - 12}" y="${bubble.y + 28}" fill="#2C3E4A" font-family="Noto Sans SC, sans-serif" font-size="14" font-weight="600" text-anchor="end">¥<tspan font-size="26" font-weight="600">8560</tspan><tspan font-size="14" font-weight="600">.00</tspan></text>
  <!-- orders -->
  <text x="${bubble.x + bubble.w - 12}" y="${bubble.y + 46}" fill="#4C5A68" font-family="Noto Sans SC, sans-serif" font-size="11" font-weight="600" text-anchor="end">8单</text>

  <!-- grid (lines only; left open) -->
  ${grid}

  <!-- fills + strokes -->
  ${chartPaths}

  <!-- dashed tip→today -->
  <line x1="${dashX}" y1="${plot.y}" x2="${dashX}" y2="${dashY2}" stroke="#9BB8C8" stroke-width="1" stroke-dasharray="2.5 2.5"/>

  <!-- max hollow -->
  <circle cx="${maxD.x + 4}" cy="${maxD.y + 4}" r="3.25" fill="#FFFFFF" stroke="#4A7D94" stroke-width="1.5"/>
  <!-- today solid -->
  <circle cx="${today.x + 4}" cy="${today.y + 4}" r="4" fill="#4A7D94"/>

  <!-- max tag -->
  <rect x="${maxT.x}" y="${maxT.y}" width="${maxT.w}" height="${maxT.h}" rx="4" fill="rgba(227,238,243,0.92)"/>
  <text x="${maxT.x + maxT.w / 2}" y="${maxT.y + 10.5}" fill="#4A7D94" font-family="Noto Sans SC, sans-serif" font-size="10" font-weight="600" text-anchor="middle">${maxT.text}</text>

  <!-- axis -->
  <text x="${axis.x + 2}" y="${axis.y + 11}" fill="#A8B8C2" font-family="Noto Sans SC, sans-serif" font-size="9">14天前</text>
  <text x="${axis.x + axis.w / 2}" y="${axis.y + 11}" fill="#A8B8C2" font-family="Noto Sans SC, sans-serif" font-size="9" text-anchor="middle">7天前</text>
  <text x="${axis.x + axis.w - 2}" y="${axis.y + 11}" fill="#A8B8C2" font-family="Noto Sans SC, sans-serif" font-size="9" text-anchor="end">今天</text>
</svg>
`;

const out = resolve(__dirname, "../assets/brief/store-card-editable.svg");
writeFileSync(out, svg);
console.log(JSON.stringify({ out, pathCount: paths.length, SX, SY }, null, 2));
