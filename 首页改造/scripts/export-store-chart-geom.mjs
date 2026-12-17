/** Export store chart geometry from the same rules as the prototype. */
import { writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const STORE_SLOTS = 14;
const STORE_SERIES = [3200, 4100, 5200, 4800, 6100, 9100, 5500, 0, 7200, 6800, 5900, 8100, 7600, 8560];
const CARD_W = 366;
const CARD_H = 141;
const PAD_X = 12;
const PAD_TOP = 10;
const PAD_BOT = 6;
const BUBBLE_H = 42 + 6; // approx bubble + tip padding (refine after measure)
const AXIS_H = 14;
const INNER_W = CARD_W - PAD_X * 2; // 342
const CONTENT_W_PCT = 0.8;
const PEAK = 0.8;

function segments(data) {
  const segs = [];
  let cur = [];
  data.forEach((v, i) => {
    if (v > 0) cur.push({ i, v });
    else if (cur.length) {
      segs.push(cur);
      cur = [];
    }
  });
  if (cur.length) segs.push(cur);
  return segs;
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
  if (!line) return "";
  const last = pts[pts.length - 1];
  const first = pts[0];
  return `${line} L${last.x.toFixed(3)} ${baseY.toFixed(3)} L${first.x.toFixed(3)} ${baseY.toFixed(3)} Z`;
}

// Plot box inside card (matches CSS flex under bubble). Use measured bubble wrap ~55px.
const BUBBLE_WRAP = 55;
const plotX = PAD_X;
const plotY = PAD_TOP + BUBBLE_WRAP - 1;
const plotW = INNER_W;
const plotH = CARD_H - PAD_TOP - PAD_BOT - BUBBLE_WRAP + 1 - AXIS_H;

const data = STORE_SERIES;
const positives = data.filter((v) => v > 0);
const maxVal = Math.max(...positives);
const todayIdx = data.length - 1;
const contentW = plotW * CONTENT_W_PCT;

function xAt(i) {
  return (i / (STORE_SLOTS - 1)) * contentW;
}
function yAt(v) {
  return plotH - (v / maxVal) * (plotH * PEAK);
}

const segs = segments(data).map((seg) => {
  const pts = seg.map((p) => ({ x: xAt(p.i), y: yAt(p.v), i: p.i, v: p.v }));
  return {
    line: smoothLine(pts),
    area: smoothArea(pts, plotH),
    pts,
  };
});

const tipX = xAt(todayIdx);
const todayY = yAt(data[todayIdx]);
let maxIdx = 0;
data.forEach((v, i) => {
  if (v > data[maxIdx]) maxIdx = i;
});

const out = {
  card: { w: CARD_W, h: CARD_H, padX: PAD_X, padTop: PAD_TOP, padBot: PAD_BOT },
  bubble: { wrapH: BUBBLE_WRAP, tipW: 14, tipH: 7, tipLeftPct: tipX / plotW },
  plot: { x: plotX, y: plotY, w: plotW, h: plotH, axisH: AXIS_H },
  colors: {
    bubble: "#E3EEF3",
    line: "#7FA8BC",
    deep: "#4A7D94",
    dash: "#9BB8C8",
    grid: "rgba(168,184,194,0.32)",
    title: "#4A7D94",
    amt: "#2C3E4A",
    axis: "#A8B8C2",
    orders: "#4C5A68",
  },
  tipXInPlot: tipX,
  today: { x: tipX, y: todayY },
  max: { x: xAt(maxIdx), y: yAt(data[maxIdx]), v: data[maxIdx], idx: maxIdx },
  segs,
  grid: {
    hLines: [0, plotH / 3, (2 * plotH) / 3, plotH],
    vLines: [plotW * 0.2, plotW * 0.4, plotW * 0.6, plotW * 0.8, plotW],
  },
};

const svgPaths = segs
  .map((s, i) => {
    return `<path class="fill${i}" d="${s.area}" fill="url(#g)"/>\n<path class="line${i}" d="${s.line}" fill="none" stroke="#7FA8BC" stroke-width="1.8" stroke-linecap="round"/>`;
  })
  .join("\n");

const chartSvg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${plotW}" height="${plotH}" viewBox="0 0 ${plotW} ${plotH}" fill="none">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7FA8BC" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#7FA8BC" stop-opacity="0"/>
    </linearGradient>
  </defs>
  ${out.grid.hLines.map((y) => `<line x1="0" y1="${y}" x2="${plotW}" y2="${y}" stroke="#A8B8C2" stroke-opacity="0.32" stroke-width="1"/>`).join("\n  ")}
  ${out.grid.vLines.map((x) => `<line x1="${x}" y1="0" x2="${x}" y2="${plotH}" stroke="#A8B8C2" stroke-opacity="0.32" stroke-width="1"/>`).join("\n  ")}
  ${svgPaths}
  <line x1="${tipX}" y1="0" x2="${tipX}" y2="${todayY}" stroke="#9BB8C8" stroke-width="1" stroke-dasharray="2.5 2.5"/>
</svg>`;

writeFileSync(resolve(__dirname, "../assets/brief/store-chart-geom.json"), JSON.stringify(out, null, 2));
writeFileSync(resolve(__dirname, "../assets/brief/store-chart.svg"), chartSvg);
console.log(JSON.stringify({ plotW, plotH, tipX, todayY, maxIdx, segs: segs.length }, null, 2));
