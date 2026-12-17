import { writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));

/** Prototype series; only index 7 is 0 → neighbor interpolate for continuous curve */
const RAW = [3200, 4100, 5200, 4800, 6100, 9100, 5500, 0, 7200, 6800, 5900, 8100, 7600, 8560];
const STORE_SLOTS = 14;
const data = RAW.map((v, i, arr) => {
  if (v > 0) return v;
  const prev = arr.slice(0, i).reverse().find((x) => x > 0);
  const next = arr.slice(i + 1).find((x) => x > 0);
  if (prev != null && next != null) return (prev + next) / 2;
  return prev || next || 1;
});

const CARD_W = 366;
const CARD_H = 141;
const bubble = { x: 13, y: 11, w: 340, h: 54 };
const tip = { x: 278, y: 64, w: 14, h: 7 }; // 80% of bubble wrap
const plot = { x: 13, y: 70, w: 340, h: 50 };
const axis = { x: 13, y: 120, w: 272, h: 14 };
const CONTENT_W = 0.8;
const PEAK = 0.8;
const maxVal = Math.max(...data);
const todayIdx = data.length - 1;

function xAt(i) {
  return (i / (STORE_SLOTS - 1)) * (plot.w * CONTENT_W);
}
function yAt(v) {
  return plot.h - (v / maxVal) * (plot.h * PEAK);
}

function smoothLine(pts) {
  if (!pts.length) return "";
  if (pts.length === 1) return `M${pts[0].x.toFixed(3)} ${pts[0].y.toFixed(3)}`;
  let d = `M${pts[0].x.toFixed(3)} ${pts[0].y.toFixed(3)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i === 0 ? i : i - 1];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[i + 2] || p2;
    const cp1x = p1.x + (p2.x - p0.x) / 6;
    const cp1y = p1.y + (p2.y - p0.y) / 6;
    const cp2x = p2.x - (p3.x - p1.x) / 6;
    const cp2y = p2.y - (p3.y - p1.y) / 6;
    d += ` C${cp1x.toFixed(3)} ${cp1y.toFixed(3)}, ${cp2x.toFixed(3)} ${cp2y.toFixed(3)}, ${p2.x.toFixed(3)} ${p2.y.toFixed(3)}`;
  }
  return d;
}

function smoothArea(pts, baseY) {
  const line = smoothLine(pts);
  const last = pts[pts.length - 1];
  const first = pts[0];
  return `${line} L${last.x.toFixed(3)} ${baseY.toFixed(3)} L${first.x.toFixed(3)} ${baseY.toFixed(3)} Z`;
}

const pts = data.map((v, i) => ({ x: xAt(i), y: yAt(v), v, i }));
const lineD = smoothLine(pts);
const areaD = smoothArea(pts, plot.h);

let maxIdx = 0;
data.forEach((v, i) => {
  if (v > data[maxIdx]) maxIdx = i;
});
const showMax = maxIdx !== todayIdx;
const tipX = xAt(todayIdx);
const todayY = yAt(data[todayIdx]);
const maxX = xAt(maxIdx);
const maxY = yAt(data[maxIdx]);
const maxDisp = Number.isInteger(data[maxIdx])
  ? String(data[maxIdx])
  : String(Math.round(data[maxIdx]));

const tipMid = tip.x + tip.w / 2;
const tipPoly = `${tip.x},${tip.y} ${tip.x + tip.w},${tip.y} ${tipMid},${tip.y + tip.h}`;

const hLines = [0, plot.h / 3, (2 * plot.h) / 3, plot.h];
const vLines = [0.2, 0.4, 0.6, 0.8, 1].map((p) => plot.w * p);

const grid = [
  ...hLines.map(
    (y) =>
      `<line x1="${plot.x}" y1="${plot.y + y}" x2="${plot.x + plot.w}" y2="${plot.y + y}" stroke="#A8B8C2" stroke-opacity="0.2" stroke-width="1"/>`
  ),
  ...vLines.map(
    (x) =>
      `<line x1="${plot.x + x}" y1="${plot.y}" x2="${plot.x + x}" y2="${plot.y + plot.h}" stroke="#A8B8C2" stroke-opacity="0.2" stroke-width="1"/>`
  ),
].join("\n  ");

const maxTagX = plot.x + maxX + 7;
const maxTagY = plot.y + maxY - 6;

const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="366" height="141" viewBox="0 0 366 141" fill="none">
  <defs>
    <linearGradient id="storeGradCont" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7FA8BC" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#7FA8BC" stop-opacity="0"/>
    </linearGradient>
    <filter id="cardShadowCont" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="rgb(40,64,84)" flood-opacity="0.1"/>
    </filter>
  </defs>

  <rect x="0.5" y="0.5" width="365" height="140" rx="20" fill="#FFFFFF" stroke="rgba(74,125,148,0.12)" stroke-width="0.5" filter="url(#cardShadowCont)"/>

  <rect x="${bubble.x}" y="${bubble.y}" width="${bubble.w}" height="${bubble.h}" rx="12" fill="#EAF5F6"/>
  <polygon points="${tipPoly}" fill="#EAF5F6"/>

  <text x="${bubble.x + 12}" y="${bubble.y + 24}" fill="#2C3E4A" font-family="Noto Sans SC, sans-serif" font-size="18" font-weight="900">店铺营收</text>
  <text x="${bubble.x + bubble.w - 12}" y="${bubble.y + 28}" fill="#2C3E4A" font-family="Noto Sans SC, sans-serif" font-size="14" font-weight="500" text-anchor="end">¥<tspan font-size="26" font-weight="500">8560</tspan><tspan font-size="14" font-weight="500">.00</tspan></text>
  <text x="${bubble.x + bubble.w - 12}" y="${bubble.y + 46}" fill="#737C80" font-family="Noto Sans SC, sans-serif" font-size="14" font-weight="400" text-anchor="end">8单</text>

  ${grid}

  <path d="${areaD}" transform="translate(${plot.x},${plot.y})" fill="url(#storeGradCont)" stroke="none"/>
  <path d="${lineD}" transform="translate(${plot.x},${plot.y})" fill="none" stroke="#7FA8BC" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>

  <line x1="${plot.x + tipX}" y1="${plot.y}" x2="${plot.x + tipX}" y2="${plot.y + todayY}" stroke="#9BB8C8" stroke-width="1" stroke-dasharray="2.5 2.5"/>

  ${
    showMax
      ? `<circle cx="${plot.x + maxX}" cy="${plot.y + maxY}" r="3.25" fill="#FFFFFF" stroke="#4A7D94" stroke-width="1.5"/>
  <text x="${maxTagX}" y="${maxTagY + 8}" font-family="Noto Sans SC, sans-serif">
    <tspan fill="#74ABC3" font-size="6" font-weight="500">最高</tspan><tspan dx="2" fill="#4A7D94" font-size="10" font-weight="500">¥${maxDisp}</tspan>
  </text>`
      : ""
  }

  <circle cx="${plot.x + tipX}" cy="${plot.y + todayY}" r="4" fill="#4A7D94"/>

  <text x="${axis.x + 2}" y="${axis.y + 11}" fill="#A8B8C2" font-family="Noto Sans SC, sans-serif" font-size="9">14天前</text>
  <text x="${axis.x + axis.w / 2}" y="${axis.y + 11}" fill="#A8B8C2" font-family="Noto Sans SC, sans-serif" font-size="9" text-anchor="middle">7天前</text>
  <text x="${axis.x + axis.w - 2}" y="${axis.y + 11}" fill="#A8B8C2" font-family="Noto Sans SC, sans-serif" font-size="9" text-anchor="end">今天</text>
</svg>
`;

const out = resolve(__dirname, "../assets/brief/store-card-continuous.svg");
writeFileSync(out, svg);
writeFileSync(
  resolve(__dirname, "../assets/brief/store-card-continuous-meta.json"),
  JSON.stringify({ data, maxIdx, maxVal: data[maxIdx], tipX, todayY, showMax }, null, 2)
);
console.log(JSON.stringify({ out, interpolatedAt: 7, value: data[7], maxIdx, showMax }, null, 2));
