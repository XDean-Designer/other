# -*- coding: utf-8 -*-
"""Extract live 选择顾客 / 选员工 / 支付 fragments from 开单结账2.0 into _live."""
from __future__ import annotations

import json
import re
from pathlib import Path

LIVE = Path(r"D:\RTB打补丁工程\开单结账2.0")
SRC = (LIVE / "index.html").read_text(encoding="utf-8")
OUT = Path(__file__).resolve().parent / "_live"
ASSET = "billing-assets"  # relative to _live/; build rewrites to _live/billing-assets/


def extract_between(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        raise SystemExit(f"start not found: {start[:40]}")
    j = text.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"end not found after {start[:40]}")
    return text[i:j]


def rewrite_assets(html: str) -> str:
    html = html.replace('src="assets/', f'src="{ASSET}/')
    html = html.replace("src='assets/", f"src='{ASSET}/")
    html = html.replace("url(assets/", f"url({ASSET}/")
    html = html.replace('src="billing-assets/', f'src="{ASSET}/')
    html = html.replace("src='billing-assets/", f"src='{ASSET}/")
    return html


# ---- CSS: pick customer + chrome bits ----
pick_css = extract_between(SRC, "  /* ===== 选择顾客页 ===== */", "  /* ===== 会员开单 信息卡 ===== */")
chrome_css = """
:root {
  --brand: #F32F41;
  --bg-page: #F7F7F7;
  --text: #1a1a1a;
  --text-sec: #929292;
  --safe-bottom: 34px;
  --statusbar-h: 53px;
  --nav-h: 44px;
  --chrome-top: calc(var(--statusbar-h) + var(--nav-h));
  --font-text: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", sans-serif;
  --font-data: var(--font-text);
}
* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; margin: 0; padding: 0; }
html, body {
  width: 390px; height: 844px; overflow: hidden;
  font-family: var(--font-text); background: #fff; color: var(--text);
}
#frame { width: 390px; height: 844px; position: relative; overflow: hidden; background: #fff; }
.screen { position: absolute; inset: 0; display: flex; flex-direction: column; background: #fff; }
.status-bar {
  height: var(--statusbar-h); padding: 14px 20px 0; display: flex; justify-content: space-between;
  align-items: flex-start; font-size: 12px; font-weight: 600; flex: none;
}
.status-bar .icons { display: flex; gap: 6px; align-items: center; }
.nav-bar {
  height: var(--nav-h); display: flex; align-items: center; justify-content: center;
  position: relative; flex: none; background: #fff;
}
.nav-bar .title { font-size: 17px; font-weight: 500; }
.nav-bar .btn-back {
  position: absolute; left: 8px; top: 0; bottom: 0; width: 40px;
  border: 0; background: transparent; display: grid; place-items: center; cursor: pointer;
}
.nav-bar .btn-back img { width: 20px; height: 20px; }
.nav-hold {
  position: absolute; right: 12px; top: 50%; transform: translateY(-50%);
  display: flex; align-items: center; gap: 4px; border: 0; background: transparent;
  font-size: 12px; color: #1a1a1a; font-family: inherit; cursor: pointer;
}
.nav-hold .ic-gd { width: 16px; height: 16px; }
"""

s4_html = extract_between(
    SRC,
    '  <div class="screen" id="s4" data-name="选择顾客">',
    "  <!-- ============ 页面5 会员开单 ============ -->",
)
s4_html = rewrite_assets(s4_html)
s4_html = s4_html.replace('onclick="go(\'s0\')"', 'onclick="waterPickBack()"')
s4_html = s4_html.replace('onclick="openHoldList()"', 'onclick="void 0"')
s4_html = re.sub(
    r"""onclick=["']pickGuest\('(male|female)'\)["']""",
    lambda m: "onclick=\"waterPickGuest('%s')\"" % m.group(1),
    s4_html,
)
s4_html = s4_html.replace(
    'onclick="pickChen()"',
    "onclick=\"waterPickMember('陈女士','25','19900000255',true)\"",
)
s4_html = re.sub(
    r"""onclick=["']toast\('选择([^']+)'\)["']""",
    lambda m: "onclick=\"waterPickMember('%s','','',false)\"" % m.group(1),
    s4_html,
)

cust_page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />
<title>选择顾客 · 现网 s4</title>
<style>
{chrome_css}
{pick_css}
/* embedded in phone: absolute chrome for pick-search/list */
.pick-search {{ top: var(--chrome-top); }}
.pick-list {{ top: calc(var(--statusbar-h) + var(--nav-h) + 50px); }}
.index-bar {{ top: calc(var(--chrome-top) + 55px); }}
</style>
</head>
<body>
<div id="frame">
{s4_html}
</div>
<script>
function notify(type, payload) {{
  try {{
    if (typeof window.waterOnCustPick === "function") {{
      window.waterOnCustPick(type, payload || {{}});
      return;
    }}
    parent.postMessage(Object.assign({{ type: type }}, payload || {{}}), "*");
  }} catch (e) {{}}
}}
function waterPickBack() {{ notify("water-cust-back"); }}
function waterPickGuest(g) {{
  notify("water-cust-pick", {{ kind: "guest", gender: g, name: g === "male" ? "男散客" : "女散客" }});
}}
function waterPickMember(name, card, phone, vip) {{
  notify("water-cust-pick", {{ kind: "member", name: name, card: card || "", phone: phone || "", vip: !!vip }});
}}
(function bindSearch() {{
  var inp = document.querySelector("[data-pick-search]");
  var list = document.querySelector(".pick-list");
  var cancel = document.querySelector("[data-pick-search-cancel]");
  if (!inp || !list) return;
  function apply() {{
    var q = (inp.value || "").trim();
    list.classList.toggle("is-searching", !!q);
    list.querySelectorAll(".pick-row").forEach(function (row) {{
      if (row.closest("[data-add-wrap]") || row.getAttribute("data-s4-guest") != null) return;
      var t = row.textContent || "";
      row.style.display = !q || t.indexOf(q) >= 0 ? "" : "none";
    }});
  }}
  inp.addEventListener("input", apply);
  if (cancel) cancel.onclick = function () {{ inp.value = ""; apply(); inp.blur(); }};
}})();
</script>
</body>
</html>
"""
(OUT / "选择顾客.html").write_text(cust_page, encoding="utf-8")
print("wrote", OUT / "选择顾客.html")

# ---- Staff from live STAFFS ----
m = re.search(r"var STAFFS = \[([\s\S]*?)\];", SRC)
staff_objs = []
if m:
    block = m.group(1)
    for obj in re.finditer(
        r"\{\s*id:\s*'([^']+)',\s*name:\s*'([^']+)',\s*short:\s*'([^']*)',\s*role:\s*'([^']*)',\s*avatar:\s*'([^']+)'\s*\}",
        block,
    ):
        staff_objs.append(
            {
                "id": obj.group(1),
                "name": obj.group(2),
                "short": obj.group(3),
                "role": obj.group(4),
                "avatar": obj.group(5).replace("assets/", ASSET + "/"),
            }
        )
if not staff_objs:
    staff_objs = [
        {"id": "st1", "name": "林屿森", "short": "森", "role": "美容师", "avatar": f"{ASSET}/emp-avatars/man-a.jpg"},
        {"id": "st3", "name": "阿Ken", "short": "Ken", "role": "美容师", "avatar": f"{ASSET}/emp-avatars/man-b.jpg"},
    ]

# For proto embed, staff/pay fragments use _live/ prefix
PROTO_ASSET = "_live/billing-assets"
staff_objs_proto = [
    {**s, "avatar": s["avatar"].replace(ASSET + "/", PROTO_ASSET + "/", 1)} for s in staff_objs
]

(OUT / "live-staffs.json").write_text(
    json.dumps(staff_objs_proto, ensure_ascii=False, indent=2), encoding="utf-8"
)

staff_rows = "\n".join(
    (
        f'    <button type="button" class="sp-pick-row" data-sid="{s["id"]}" data-sname="{s["name"]}">'
        f'<img class="sp-pick-row__av" src="{s["avatar"]}" alt="" />'
        f'<span class="sp-pick-row__meta"><span class="sp-pick-row__nm">{s["name"]}</span>'
        f'<span class="sp-pick-row__role">{s["role"]}</span></span></button>'
    )
    for s in staff_objs_proto
)

staff_css = """
.addsheet-mask {
  position: absolute; inset: 0; background: rgba(0,0,0,.45);
  display: none; align-items: flex-end; z-index: 80;
}
.addsheet-mask.on { display: flex; }
.addsheet {
  width: 100%; background: #fff; border-radius: 16px 16px 0 0;
  max-height: 78%; display: flex; flex-direction: column;
}
.addsheet__head {
  height: 52px; display: flex; align-items: center; justify-content: center;
  border-bottom: .5px solid #EDEDED; flex: none;
}
.addsheet__title { font-size: 16px; font-weight: 600; }
.addsheet__body { overflow: auto; padding: 0 0 calc(8px + 18px); flex: 1; min-height: 0; }
.sp-pick-row {
  width: 100%; min-height: 64px; border: 0; border-bottom: .5px solid #F0F0F0;
  background: #fff; display: flex; align-items: center; gap: 12px; padding: 10px 20px;
  font-family: inherit; cursor: pointer; text-align: left;
}
.sp-pick-row.is-on { background: #FFF2F2; }
.sp-pick-row__av {
  width: 40px; height: 40px; border-radius: 50%; object-fit: cover; flex: none; display: block;
}
.sp-pick-row__meta { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.sp-pick-row__nm { font-size: 16px; color: #1a1a1a; font-weight: 500; }
.sp-pick-row__role { font-size: 12px; color: #929292; }
"""

staff_frag = f"""
<style>{staff_css}</style>
<div class="addsheet-mask" id="liveStaffMask">
  <div class="addsheet" role="dialog" aria-label="修改服务员工">
    <div class="addsheet__head"><div class="addsheet__title" id="liveStaffTitle">修改服务员工</div></div>
    <div class="addsheet__body" id="liveStaffBody">
{staff_rows}
    </div>
  </div>
</div>
"""
(OUT / "选员工-sheet.fragment.html").write_text(staff_frag, encoding="utf-8")
print("wrote staff fragment", len(staff_objs), "staff")

# ---- Pay sheet ----
pay_rows = extract_between(
    SRC,
    '      <div class="pay-sheet__list" id="paySheetList">',
    '      <div class="pay-sheet__foot">',
)
pay_rows = rewrite_assets(pay_rows).replace(f'src="{ASSET}/', f'src="{PROTO_ASSET}/')

pay_css = """
.pay-sheet-mask {
  position: absolute; inset: 0; background: rgba(0,0,0,.45);
  display: none; align-items: flex-end; z-index: 80;
}
.pay-sheet-mask.on { display: flex; }
.pay-sheet {
  width: 100%; background: #fff; border-radius: 16px 16px 0 0;
  max-height: 82%; display: flex; flex-direction: column; padding-bottom: 18px;
}
.pay-sheet__hero {
  padding: 20px 16px 8px; text-align: center; flex: none;
}
.pay-sheet__coin img { width: 48px; height: 48px; }
.pay-sheet__amt { margin-top: 6px; font-size: 28px; font-weight: 600; }
.pay-sheet__amt .yen { font-size: 18px; margin-right: 2px; }
.pay-sheet__list { overflow: auto; padding: 0 12px; flex: 1; min-height: 0; }
.pay-row {
  display: flex; align-items: center; gap: 10px;
  min-height: 56px; padding: 8px 8px; border-bottom: .5px solid #F0F0F0;
  background: #fff; border: 0; width: 100%; font-family: inherit; cursor: pointer; text-align: left;
}
.pay-row .ico { width: 28px; height: 28px; flex: none; }
.pay-row .ico img { width: 28px; height: 28px; display: block; }
.pay-row .nm, .pay-row .mid .nm { font-size: 15px; font-weight: 500; color: #1a1a1a; }
.pay-row .mid { flex: 1; }
.pay-row .box { display: none; }
.pay-row--member .pay-mem-line, .pay-row--member .pay-mem-bot { display: none; }
.pay-row--member { flex-wrap: wrap; }
.pay-row--member .pay-mem-top { display: flex; align-items: center; gap: 10px; width: 100%; }
.pay-row.is-on { background: #FFF2F2; }
.pay-sheet__hint { font-size: 12px; color: #929292; text-align: center; padding: 8px 16px 0; flex: none; }
"""

pay_frag = f"""
<style>{pay_css}</style>
<div class="pay-sheet-mask" id="livePayMask">
  <div class="pay-sheet" role="dialog" aria-label="确认支付">
    <div class="pay-sheet__hero">
      <div class="pay-sheet__coin" aria-hidden="true"><img src="{PROTO_ASSET}/pay/coin.png" alt="" /></div>
      <div class="pay-sheet__amt"><span class="yen">¥</span><span class="num" id="livePayAmt">0.00</span></div>
    </div>
{pay_rows}
    <div class="pay-sheet__hint">现网确认支付 · 点选后返回识别结果</div>
  </div>
</div>
"""
(OUT / "支付-sheet.fragment.html").write_text(pay_frag, encoding="utf-8")
print("wrote pay fragment")
