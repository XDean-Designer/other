# -*- coding: utf-8 -*-
"""Assemble 水单扫描开单-方案原型.html with inlined home + bill2 (no iframe)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent
HOME_SRC = DOCS / "首页改造" / "首页改造-方案原型.html"
BILL_SRC = ROOT / "_live" / "开单结算-水单预填.html"
OUT = ROOT / "水单扫描开单-方案原型.html"
# 首页资源落在 _live/home-assets（扁平：原 assets/live/* 与 avatar），避免 ../首页改造 404
HOME_ASSET = "_live/home-assets/"
HOME_ASSET_SRC = DOCS / "首页改造" / "assets"
BILL_ASSET = "_live/"


def sync_home_assets() -> None:
    """Copy 首页改造 icons/fonts into _live/home-assets for self-contained proto."""
    import shutil

    dst = ROOT / "_live" / "home-assets"
    dst.mkdir(parents=True, exist_ok=True)
    live = HOME_ASSET_SRC / "live"
    if live.exists():
        for f in live.iterdir():
            if f.is_file():
                shutil.copy2(f, dst / f.name)
    for name in ("avatar-placeholder-home.jpg",):
        p = HOME_ASSET_SRC / name
        if p.exists():
            shutil.copy2(p, dst / name)
    fonts_src = HOME_ASSET_SRC / "fonts"
    fonts_dst = dst / "fonts"
    if fonts_src.exists():
        fonts_dst.mkdir(exist_ok=True)
        for f in fonts_src.iterdir():
            if f.is_file():
                shutil.copy2(f, fonts_dst / f.name)


def extract_home(html: str) -> tuple[str, str, str]:
    styles = re.findall(r"<style>([\s\S]*?)</style>", html)
    style = "\n".join(styles)
    # ./assets/live/xxx → _live/home-assets/xxx ；./assets/fonts → home-assets/fonts
    style = style.replace("./assets/live/", HOME_ASSET)
    style = style.replace("./assets/fonts/", HOME_ASSET + "fonts/")
    style = style.replace("./assets/", HOME_ASSET)
    style = re.sub(
        r'url\((["\']?)\./',
        rf"url(\1{HOME_ASSET}",
        style,
    )
    # 避免 html.embed-water / body 规则污染整页外壳
    style = style.replace("html.embed-water, html.embed-water body", "#homeInline")
    style = style.replace("html.embed-water .shell", "#homeInline .shell")
    style = style.replace("html.embed-water .shell > .side", "#homeInline .side")
    style = style.replace("html.embed-water .cap", "#homeInline .cap")
    style = style.replace("html.embed-water .device", "#homeInline .device")
    style = style.replace("html.capture-mode", "#homeInline.capture-never")
    # body/html 全局规则改为仅作用于内联根
    style = re.sub(
        r"(?m)^(html|body)\s*\{",
        r"#homeInline /* \1 */ {",
        style,
    )
    # 仅给尚未带 #homeInline 前缀的选择器加作用域，避免双重替换
    def scope_sel(css: str, sel: str) -> str:
        return re.sub(
            rf"(?<!#homeInline )(?<!#homeInline\.capture-never ){re.escape(sel)}",
            f"#homeInline {sel}",
            css,
        )

    for sel in (
        ".shell {",
        ".side {",
        ".device {",
        ".screens {",
        ".screen {",
        ".screen.active",
        # 首页运营卡 .ops 与结算会员卡 .ops 同名，必须限制在 #homeInline
        ".ops {",
        ".ops h3",
        ".ops-line",
        ".ops-sec",
        ".ops-metrics",
        ".ops-rank",
    ):
        style = scope_sel(style, sel)
    style = scope_sel(style, ".device.is-floor-dragging")
    # device block
    m = re.search(
        r'(<div class="device" id="device">[\s\S]*?<div class="toast" id="toast"></div>\s*</div>)',
        html,
    )
    if not m:
        raise SystemExit("home device block not found")
    device = m.group(1)
    device = device.replace("./assets/live/", HOME_ASSET)
    device = device.replace("./assets/", HOME_ASSET)
    device = device.replace('src="./', f'src="{HOME_ASSET}')
    device = device.replace("src='./", f"src='{HOME_ASSET}")
    # main app script (before trailing embed-water style)
    sm = re.search(r"<script>([\s\S]*?)</script>\s*<style>", html)
    if not sm:
        sm = re.search(r"<script>([\s\S]*?)</script>\s*</body>", html)
    if not sm:
        raise SystemExit("home script not found")
    script = sm.group(1)
    # strip capture/side-only bits that break without side panel — keep water embed forced
    script = script.replace(
        'if (q.get("embed") !== "water" || window.__WATER_EMBED__ === 1)',
        "if (false)",  # noop old check if present
    )
    inject = """
  // —— 水单主原型内联：扫码进入水单流（不给 html 加 embed-water，避免压扁整页）——
  (function forceWaterHomeInline() {
    var root = document.getElementById("homeInline");
    if (root) root.classList.add("embed-water");
    var scan = document.querySelector('#homeInline .top-right img[alt="扫码"]');
    if (scan) {
      scan.style.cursor = "pointer";
      scan.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        if (typeof window.waterShow === "function") window.waterShow("cam");
      });
    }
  })();
"""
    if "水单扫描开单原型嵌入" in script:
        script = re.sub(
            r"/\* 水单扫描开单原型嵌入：[\s\S]*?\}\)\(\);\s*",
            inject,
            script,
            count=1,
        )
    else:
        script += "\n" + inject
    # disable bindSide errors: guard missing side labels
    script = script.replace(
        "function bindSide() {",
        "function bindSide() {\n    if (!document.querySelector('#homeInline .side label[data-g]') && !document.querySelector('.side label[data-g]')) return;",
    )
    # 避免首页脚本选中外壳 .screen / .device
    script = script.replace(
        'document.querySelectorAll(".screen")',
        'document.querySelectorAll("#homeInline .screen")',
    )
    script = script.replace(
        'document.getElementById("device")',
        '(document.querySelector("#homeInline .device")||document.getElementById("device"))',
    )
    script = script.replace(
        "document.querySelectorAll('.side label[data-g]')",
        "document.querySelectorAll('#homeInline .side label[data-g]')",
    )
    # 快捷入口等图标：指向已同步的 _live/home-assets/
    script = script.replace(
        'const LIVE = "./assets/live/";',
        f'const LIVE = "{HOME_ASSET}";',
    )
    script = script.replace(
        "const LIVE = './assets/live/';",
        f"const LIVE = '{HOME_ASSET}';",
    )
    # goScreen detail iframe — soften
    script = script.replace(
        'document.getElementById("detailFrame")',
        '(document.getElementById("detailFrame")||{src:"",srcdoc:"",removeAttribute:function(){},setAttribute:function(){}})',
    )
    return style, device, script


def extract_bill(html: str) -> tuple[str, str]:
    # keep link to css with path under _live
    css_link = '<link rel="stylesheet" href="_live/bill2-extract.css?v=20260304i" />'
    body_m = re.search(r"<body>([\s\S]*?)</body>", html)
    if not body_m:
        raise SystemExit("bill body not found")
    body = body_m.group(1)
    # unwrap outer #frame if present — keep frame
    body = body.replace('src="billing-assets/', 'src="_live/billing-assets/')
    # neutralize parent postMessage → waterShow
    body = body.replace(
        "function notify(type, extra) {\n    try { parent.postMessage(Object.assign({ type: type }, extra || {}), \"*\"); } catch (e) {}\n  }",
        """function notify(type, extra) {
    if (typeof window.waterShow !== "function") return;
    if (type === "water-bill2-back") window.waterShow("confirm");
    else if (type === "water-bill2-hang") { if (window.waterToast) window.waterToast("已挂单"); window.waterShow("home"); }
    else if (type === "water-bill2-paid") { if (window.waterOnPaid) window.waterOnPaid(); window.waterShow("home"); }
  }""",
    )
    return css_link, body


def scope_css(css: str, root: str = "#pickCust") -> str:
    """Prefix every selector with root so inlined page CSS cannot crush the shell."""
    out: list[str] = []
    i, n = 0, len(css)
    while i < n:
        if css.startswith("/*", i):
            j = css.find("*/", i + 2)
            out.append(css[i : (j + 2 if j >= 0 else n)])
            i = j + 2 if j >= 0 else n
            continue
        if css[i].isspace():
            out.append(css[i])
            i += 1
            continue
        brace = css.find("{", i)
        if brace < 0:
            out.append(css[i:])
            break
        selectors = css[i:brace].strip()
        depth, j = 1, brace + 1
        while j < n and depth:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        body = css[brace + 1 : j - 1]
        if selectors.startswith("@"):
            # keep @keyframes / @media as-is (no nested rules in our extract)
            out.append(f"{selectors}{{{body}}}")
        else:
            parts: list[str] = []
            for raw in selectors.split(","):
                s = raw.strip()
                if not s:
                    continue
                if s in (":root", "html", "body") or re.match(r"^html\s*,\s*body$", s):
                    parts.append(root)
                elif s == "*":
                    parts.append(f"{root}, {root} *")
                elif s.startswith(root):
                    parts.append(s)
                else:
                    parts.append(f"{root} {s}")
            out.append(", ".join(parts) + "{" + body + "}")
        i = j
    return "".join(out)


def extract_pick_cust() -> tuple[str, str]:
    """Inline 现网 s4 选择顾客：全部选择器挂到 #pickCust，避免污染首页/结算图标。"""
    src = (ROOT / "_live" / "选择顾客.html").read_text(encoding="utf-8")
    styles = re.findall(r"<style>([\s\S]*?)</style>", src)
    style = "\n".join(styles)
    style = style.replace("#frame", "#pickCustFrame")
    style = scope_css(style, "#pickCust")
    style = (
        "#pickCust { background:#fff; position:relative; overflow:hidden; "
        "width:390px; height:844px; font-family:inherit; color:#1a1a1a; }\n"
        + style
    )

    frame_m = re.search(r'<div id="frame">([\s\S]*?)</div>\s*<script>', src)
    if not frame_m:
        raise SystemExit("pickCust frame not found")
    body = frame_m.group(1).strip()
    body = body.replace('src="billing-assets/', 'src="_live/billing-assets/')
    body = body.replace("src='billing-assets/", "src='_live/billing-assets/")
    body = body.replace('\\"', '"')  # fix any leftover escaped attrs
    body = f'<div id="pickCustFrame">{body}</div>'
    return style, body


def load_live_fragments() -> tuple[str, str]:
    staff = (ROOT / "_live" / "选员工-sheet.fragment.html").read_text(encoding="utf-8")
    pay = (ROOT / "_live" / "支付-sheet.fragment.html").read_text(encoding="utf-8")
    edit = (ROOT / "_live" / "识别结果-编辑sheets.fragment.html").read_text(encoding="utf-8")
    return staff, pay + edit


def shell_template() -> str:
    # Read current prototype and strip iframe home/bill; keep cam/confirm/side
    cur = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    return cur


def main() -> None:
    sync_home_assets()
    home_html = HOME_SRC.read_text(encoding="utf-8")
    bill_html = BILL_SRC.read_text(encoding="utf-8")
    home_style, home_device, home_script = extract_home(home_html)
    bill_css, bill_body = extract_bill(bill_html)
    pick_style, pick_body = extract_pick_cust()
    staff_frag, pay_frag = load_live_fragments()

    # Build from existing side/cam/confirm structure (hardcoded minimal shell)
    # Re-read current file for side + other screens content between markers
    cur = OUT.read_text(encoding="utf-8")

    # Extract aside
    aside_m = re.search(r"(<aside class=\"side\">[\s\S]*?</aside>)", cur)
    if not aside_m:
        raise SystemExit("aside not found in current proto")
    aside = aside_m.group(1)

    # Extract cam through confirm screens (ids cam, verify, recog, confirm)
    cam_m = re.search(
        r'(<!-- 2 现网扫码 -->[\s\S]*?<!-- 5 真实结算 -->)',
        cur,
    )
    if not cam_m:
        # fallback markers
        cam_m = re.search(
            r'(<section class="screen" id="cam">[\s\S]*?<section class="screen" id="confirm">[\s\S]*?</section>)',
            cur,
        )
        mid = cam_m.group(1) if cam_m else ""
    else:
        mid = cam_m.group(1).replace("<!-- 5 真实结算 -->", "")

    out = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />
  <title>水单扫描开单 · 方案原型（现网页内联）</title>
  {bill_css}
  <style>
/* ===== 外壳 ===== */
:root {{
  --brand: #F32F41;
  --brand-soft: #FFF2F2;
  --ink: #1A1A1A;
  --text: #333;
  --muted: #929292;
  --line: #EDEDED;
  --border: #D7D7D5;
  --page: #F7F7F7;
  --ok: #2F9B5F;
  --ok-soft: #EAF7F0;
  --warn: #C47A00;
  --warn-soft: #FFF6E8;
  --font: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", sans-serif;
}}
* {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
body {{
  margin: 0; font-family: var(--font); background: #e8e6e1; color: var(--ink); font-size: 14px;
}}
.shell {{
  display: flex; gap: 28px; align-items: flex-start; justify-content: center;
  padding: 28px 20px 60px; flex-wrap: wrap;
}}
.side {{
  width: 260px; background: #1c1c1e; color: #e8e8e8; border-radius: 16px;
  padding: 18px 16px 22px; position: sticky; top: 16px;
}}
.side h1 {{ font-size: 15px; margin: 0 0 4px; color: #fff; }}
.side .ver {{ font-size: 11px; color: #9a9a9a; margin-bottom: 12px; line-height: 1.45; }}
.side button {{
  display: block; width: 100%; text-align: left; border: 0; background: transparent;
  padding: 9px 10px; border-radius: 8px; font-size: 13px; color: #d8d8d8;
  cursor: pointer; margin-bottom: 2px; font-family: inherit;
}}
.side button.on {{ background: rgba(243,47,65,.22); color: #fff; font-weight: 600; }}
.side .g-t {{ font-size: 11px; color: #9a9a9a; margin: 14px 0 6px; font-weight: 600; }}
.side .demo-row {{ display: flex; flex-direction: column; gap: 4px; }}
.side .demo-row button {{ background: rgba(255,255,255,.06); color: #e0e0e0; }}
.side .demo-row button.primary {{ background: rgba(243,47,65,.85); color: #fff; font-weight: 600; }}
.side .note {{ font-size: 11px; color: #8a8a8a; line-height: 1.5; margin-top: 12px; }}
.side a {{ color: #ffb4b8; }}

.tip-panel {{
  width: 300px; max-height: 844px; overflow: auto; position: sticky; top: 16px;
  background: #fff; border-radius: 16px; border: 1px solid #ddd8d0;
  box-shadow: 0 10px 28px rgba(0,0,0,.06); padding: 16px 16px 20px;
}}
.tip-panel h2 {{
  margin: 0 0 4px; font-size: 14px; color: #1a1a1a; font-weight: 700;
}}
.tip-panel .tip-screen {{
  font-size: 11px; color: #929292; margin-bottom: 12px; line-height: 1.4;
}}
.tip-panel .tip-sec {{ margin-bottom: 12px; }}
.tip-panel .tip-sec h3 {{
  margin: 0 0 6px; font-size: 12px; color: #666; font-weight: 700;
}}
.tip-panel .tip-item {{
  padding: 8px 10px; border-radius: 8px; font-size: 12px; line-height: 1.5;
  margin-bottom: 6px; background: #F7F7F7; color: #333;
}}
.tip-panel .tip-item.learn {{ background: #EEF3FF; color: #3B5BDB; }}
.tip-panel .tip-item.warn {{ background: var(--warn-soft); color: var(--warn); }}
.tip-panel .tip-item.conflict {{ background: #FFF1F0; color: #CF1322; }}
.tip-panel .tip-item.block {{ background: #FFF7E6; color: #AD6800; }}
.tip-panel .tip-empty {{ font-size: 12px; color: #929292; line-height: 1.5; }}

.device {{
  width: 390px; height: 844px; border-radius: 36px; border: 3px solid #1c1c1c;
  background: var(--page); position: relative; overflow: hidden;
  box-shadow: 0 18px 48px rgba(0,0,0,.14);
}}
.screen {{ display: none; position: absolute; inset: 0; flex-direction: column; background: var(--page); min-height: 0; }}
.screen.on {{ display: flex; }}
#homeInline, #billInline {{
  flex: 1; min-height: 0; width: 390px; height: 844px; position: relative; overflow: hidden;
}}
#homeInline .device {{
  border: 0 !important; border-radius: 0 !important; box-shadow: none !important;
  width: 390px; height: 844px;
}}
#billInline #frame {{
  transform: none !important; margin: 0 !important; box-shadow: none !important;
}}

/* ===== 扫码/确认（主流程）===== */
.statusbar {{
  height: 44px; padding: 12px 20px 0; display: flex; justify-content: space-between;
  font-size: 12px; font-weight: 600; color: #fff; background: #0E1113; flex: none;
}}
.btoolbar {{
  height: 44px; display: flex; align-items: center; justify-content: center;
  background: #0E1113; color: #fff; font-size: 17px; font-weight: 500; position: relative; flex: none;
}}
.btoolbar .back {{
  position: absolute; left: 8px; top: 0; bottom: 0; width: 40px;
  display: grid; place-items: center; border: 0; background: transparent; color: #fff;
  font-size: 28px; line-height: 1; cursor: pointer; padding: 0;
}}
.scan {{
  flex: 1; position: relative; background: #0E1113; display: flex; flex-direction: column;
  align-items: center; justify-content: center; overflow: hidden; padding-bottom: 64px;
}}
.scan::after {{
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(circle at 50% 44%, transparent 109px, rgba(0,0,0,.55) 200px);
}}
.scan-frame {{
  width: 206px; height: 206px; border-radius: 12px; position: relative; z-index: 2; flex-shrink: 0;
  overflow: hidden;
}}
.scan-frame.is-water {{ width: 280px; height: 340px; }}
.scan-frame img {{
  position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: .95;
}}
.scan-frame .corners span {{
  position: absolute; width: 26px; height: 26px; border: 3px solid #4ADE80; z-index: 3;
}}
.scan-frame .corners span:nth-child(1){{left:0;top:0;border-right:0;border-bottom:0;border-radius:6px 0 0 0;}}
.scan-frame .corners span:nth-child(2){{right:0;top:0;border-left:0;border-bottom:0;border-radius:0 6px 0 0;}}
.scan-frame .corners span:nth-child(3){{left:0;bottom:0;border-right:0;border-top:0;border-radius:0 0 0 6px;}}
.scan-frame .corners span:nth-child(4){{right:0;bottom:0;border-left:0;border-top:0;border-radius:0 0 6px 0;}}
.scan-tip {{
  position: relative; z-index: 2; text-align: center; color: #D5D5D5;
  font-size: 13px; line-height: 1.7; margin-top: 22px;
}}
.scan-shutter {{
  position: absolute; bottom: 70px; left: 50%; transform: translateX(-50%); z-index: 3;
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  border: 0; background: transparent; cursor: pointer; font-family: inherit;
}}
.scan-shutter .ring {{
  width: 56px; height: 56px; border-radius: 50%; background: #fff;
  box-shadow: 0 0 0 4px rgba(255,255,255,.35);
}}
.scan-shutter .t {{ color: #fff; font-size: 12px; }}
.dup-hint {{
  margin: 0 0 10px; padding: 10px 12px; border-radius: 8px; background: #FFF8E8; color: #8A5A00;
  font-size: 13px; line-height: 1.5;
}}
.dup-hint .dup-acts {{ display: flex; gap: 8px; margin-top: 8px; }}
.dup-hint .dup-acts button {{
  border: 1px solid #E5C68A; background: #fff; color: #8A5A00; border-radius: 14px;
  padding: 3px 12px; font-size: 12px; font-family: inherit; cursor: pointer;
}}
.scan-hand {{
  position: absolute; bottom: 30px; left: 0; right: 0; text-align: center; color: #BEBEBE;
  font-size: 12px; z-index: 2; line-height: 1.5; border: 0; background: transparent;
  font-family: inherit; cursor: pointer;
}}
.detect-pill {{
  position: absolute; top: 14px; left: 50%; transform: translateX(-50%); z-index: 4;
  padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 600;
  background: rgba(47,155,95,.92); color: #fff; white-space: nowrap;
}}
.detect-pill.qr {{ background: rgba(51,51,51,.88); }}
.detect-pill.unk {{ background: rgba(196,122,0,.95); }}
.sheet-mask {{
  position: absolute; inset: 0; background: rgba(0,0,0,.45);
  display: none; align-items: flex-end; z-index: 20;
}}
.sheet-mask.on {{ display: flex; }}
.sheet {{
  width: 100%; background: #fff; border-radius: 16px 16px 0 0; padding: 12px 16px 28px;
}}
.sheet .handle {{ width: 36px; height: 4px; border-radius: 2px; background: #D0D0D0; margin: 0 auto 12px; }}
.sheet h3 {{ margin: 0 0 6px; text-align: center; font-size: 16px; }}
.sheet .sub {{ margin: 0 0 12px; text-align: center; font-size: 12px; color: var(--muted); }}
.mode-card {{
  display: flex; gap: 12px; align-items: center; padding: 14px;
  border: 1.5px solid var(--border); border-radius: 12px; margin-bottom: 10px;
  cursor: pointer; background: #fff;
}}
.mode-card strong {{ display: block; font-size: 15px; }}
.mode-card span {{ font-size: 12px; color: var(--muted); }}
.center-dlg {{
  position: absolute; inset: 0; background: rgba(0,0,0,.5);
  display: none; align-items: center; justify-content: center; z-index: 120;
  pointer-events: auto;
}}
.center-dlg.on {{ display: flex; }}
.center-dlg .dlg-card {{ pointer-events: auto; position: relative; z-index: 1; }}
.center-dlg .dbtn {{ pointer-events: auto; cursor: pointer; }}
.dlg-card {{ width: 300px; background: #fff; border-radius: 14px; padding: 22px 18px 16px; }}
.dlg-t {{ font-size: 17px; font-weight: 600; text-align: center; color: #222; }}
.dlg-s {{ font-size: 13px; color: #666; line-height: 1.65; text-align: center; margin-top: 8px; }}
.dlg-kv {{
  margin-top: 14px; background: #F7F8FA; border-radius: 8px; padding: 10px 12px;
  font-size: 12px; color: #666; line-height: 1.95;
}}
.dlg-kv b {{ color: #222; font-weight: 600; }}
.dlg-acts {{ display: flex; gap: 10px; margin-top: 16px; }}
.dlg-acts .dbtn {{
  flex: 1; height: 40px; border-radius: 20px; display: flex; align-items: center;
  justify-content: center; font-size: 14px; font-weight: 600; border: 0; cursor: pointer; font-family: inherit;
}}
.dbtn.ghost {{ background: #F5F5F5; color: #333; font-weight: 400; }}
.dbtn.solid {{ background: #F32F41; color: #fff; }}
.recog {{
  flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 12px; background: var(--page);
}}
.recog .thumb {{
  width: 160px; height: 210px; object-fit: cover; border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0,0,0,.1);
}}
.spinner {{
  width: 28px; height: 28px; border: 3px solid #ddd; border-top-color: var(--brand);
  border-radius: 50%; animation: spin .8s linear infinite;
}}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
.topbar-light {{
  height: 44px; display: flex; align-items: center; justify-content: center;
  background: #fff; font-size: 17px; font-weight: 500; flex: none; border-bottom: .5px solid var(--line);
  position: relative;
}}
.topbar-light .back {{
  position: absolute; left: 8px; width: 40px; height: 44px; border: 0; background: transparent;
  display: grid; place-items: center; cursor: pointer;
}}
.confirm-scroll {{
  flex: 1; overflow: auto; padding: 10px 12px 20px; background: var(--page);
}}
.pick-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
.chip {{
  border: 1px solid var(--border); background: #fff; border-radius: 16px;
  padding: 6px 12px; font-size: 13px; font-family: inherit; cursor: pointer; color: #333;
}}
.chip.on {{ border-color: var(--brand); background: var(--brand-soft); color: var(--brand); font-weight: 600; }}
.pay-card {{
  background: #fff; border-radius: 12px; padding: 12px 16px; margin-bottom: 10px;
}}
button.pay-card {{
  width: 100%; border: 0; display: block; position: relative; text-align: left; cursor: pointer;
  font-family: inherit; -webkit-appearance: none; appearance: none;
}}
.pay-card .k {{ display: block; font-size: 12px; color: var(--muted); }}
.pay-card .v {{ display: block; }}
.pay-card .pay-chev {{ position: absolute; right: 16px; top: 50%; transform: translateY(-50%); font-size: 20px; }}
.qty-mini {{ font-size: 13px; color: #929292; margin-left: 2px; }}
.ap-wrap {{ display: inline-flex; align-items: center; gap: 6px; margin-right: 8px; vertical-align: middle; }}
.ap-lab {{ font-size: 12px; color: #929292; font-weight: 400; min-width: 36px; text-align: right; }}
.ap-wrap.on .ap-lab {{ color: #F77357; }}
.ap-sw {{
  position: relative; width: 32px; height: 18px; border-radius: 9px; background: #E0E0E0;
  flex: none; cursor: pointer; transition: background .18s;
}}
.ap-sw::after {{
  content: ""; position: absolute; left: 2px; top: 2px; width: 14px; height: 14px; border-radius: 50%;
  background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.18); transition: transform .18s;
}}
.ap-wrap.on .ap-sw {{ background: #F77357; }}
.ap-wrap.on .ap-sw::after {{ transform: translateX(14px); }}
.it-del {{
  width: 28px; height: 28px; flex: none; display: inline-flex; align-items: center; justify-content: center;
  border-radius: 6px; margin-right: 2px; cursor: pointer;
}}
.it-del:active {{ background: #F2F2F2; }}
.co-sec-lab {{ font-size: 12px; color: #929292; padding: 10px 16px 0; }}
.co-tag-mini.prod {{ background: #F32F41; }}
.it-paper {{ display: block; margin-top: 2px; margin-left: 0; }}
.add-row .lbl {{ color: #F32F41; display: inline-flex; align-items: center; gap: 4px; }}
.add-row .add-ico {{
  width: 16px; height: 16px; border-radius: 50%; border: 1px solid #F32F41; color: #F32F41;
  display: inline-flex; align-items: center; justify-content: center; font-size: 13px; line-height: 1;
}}
.pay-card .v {{
  font-size: 22px; font-weight: 700; color: var(--ink); margin-top: 2px;
  border: 0; background: transparent; padding: 0; font-family: inherit; cursor: pointer; text-align: left;
}}
.btn:disabled {{ opacity: .45; cursor: not-allowed; }}
.side .demo-row button.sample-on {{ outline: 1px solid rgba(243,47,65,.55); }}
.co-row .val.wrap {{ white-space: normal; text-align: right; line-height: 1.35; }}
#billBanner {{ display: none !important; }}
.mcard.edit-block {{
  width: 100%; border: 0; text-align: left; cursor: pointer; font-family: inherit;
  -webkit-appearance: none; appearance: none;
}}
button.co-row.edit-row, button.co-top.edit-row {{
  width: 100%; border: 0; background: #fff; font-family: inherit; cursor: pointer; text-align: left;
}}
button.co-top.edit-row {{
  display: flex; align-items: center; gap: 9px; padding: 12px 16px; border-bottom: .5px solid #E7E7E7;
}}
.co-thumb-mini {{
  width: 44px; height: 44px; border-radius: 6px; background: #e7e7e7; flex: none;
  display: flex; align-items: center; justify-content: center; font-size: 16px; color: #c7c7cc;
}}
.co-info-mini {{ flex: 1; min-width: 0; }}
.co-nm-mini {{ display: flex; align-items: center; gap: 4px; }}
.co-tag-mini {{
  width: 17px; height: 17px; border-radius: 2.2px; background: #06f; color: #fff;
  font-size: 10px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex: none;
}}
.co-price-mini {{ margin-top: 2px; font-size: 12px; color: #929292; }}
.need {{ color: var(--brand); font-weight: 600; }}
.need-wrap {{
  display: inline-flex; align-items: center; gap: 4px; vertical-align: middle;
}}
.need-ico {{
  display: inline-flex; flex: none; width: 14px; height: 14px; line-height: 0;
}}
.need-ico svg {{ display: block; }}
.raw-mini {{ font-size: 11px; color: #929292; font-weight: 400; }}
.chev {{ color: #c7c7cc; margin-left: 4px; }}
.muted-row .val {{ color: #bbb; }}
.mode-card.is-on {{ border-color: var(--brand); background: var(--brand-soft); }}
.sheet .search {{
  width: 100%; height: 36px; border-radius: 8px; border: 1px solid var(--border);
  padding: 0 12px; margin-bottom: 10px; font-size: 14px; font-family: inherit;
}}
.sheet .list {{ max-height: 360px; overflow: auto; }}
.mcard {{
  background: #333 !important; border-radius: 12px; padding: 14px 16px; color: #fff; margin-bottom: 10px;
  display: flex; align-items: center; gap: 12px;
  border: 0; box-shadow: none;
  -webkit-appearance: none; appearance: none;
}}
/* 勿用 !important 强显，否则盖过 #s6.cust-guest .mcard {{ display:none }} */
#s6 .member-card.mcard {{
  margin-bottom: 0;
  color: inherit;
}}
#s6.cust-member .member-card.mcard {{ display: block; }}
#s6.cust-guest .member-card.mcard {{ display: none; }}
.mcard img {{
  width: 44px; height: 44px; border-radius: 50%; object-fit: cover; flex: none;
  background: #3a3a3a; overflow: hidden;
}}
.mcard-main {{ flex: 1; min-width: 0; text-align: left; }}
.mcard-chev {{ margin-left: auto; color: rgba(255,255,255,.55); font-size: 20px; line-height: 1; flex: none; }}
.mcard .nm {{ font-size: 16px; font-weight: 500; }}
.mcard .vip {{
  display: inline-block; font-size: 9px; font-weight: 700; color: #3a2200;
  padding: 2px 4px; border-radius: 7px; background: linear-gradient(to right,#ffe6ce,#ffba75); margin-left: 5px;
}}
.mcard .sub {{ font-size: 12px; color: #fff1d6; margin-top: 2px; }}
.mcard.is-need .need {{ color: #ff8a93; }}
.mcard.is-need .need-ico circle[fill] {{ fill: rgba(243,47,65,.2); }}
/* 识别结果页会员位：白卡 + 显性按钮 + 必填态（结算页仍用现网深色卡） */
.wcard {{
  width: 100%; background: #fff; border-radius: 12px; padding: 14px 14px 14px 16px; margin-bottom: 10px;
  display: flex; align-items: center; gap: 12px; text-align: left; cursor: pointer; font-family: inherit;
  border: 1px solid transparent; box-shadow: none; -webkit-appearance: none; appearance: none;
}}
.wcard.is-need {{ border-color: #F9C5CA; }}
.wcard .wav {{
  width: 44px; height: 44px; border-radius: 50%; flex: none; overflow: hidden;
  display: flex; align-items: center; justify-content: center;
  background: #F5F5F5; border: 1px dashed #D7D7D5;
}}
.wcard .wav img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.wcard.has-member .wav {{ border: 0; background: transparent; }}
.wcard .wmain {{ flex: 1; min-width: 0; }}
.wcard .wt {{ display: flex; align-items: center; gap: 6px; font-size: 16px; font-weight: 600; color: #1A1A1A; }}
.wcard .wreq {{
  font-size: 10px; font-weight: 600; color: #F32F41; background: #FFF2F2;
  border: 1px solid #F9C5CA; border-radius: 4px; padding: 0 4px; line-height: 16px;
}}
.wcard .wvip {{
  font-size: 9px; font-weight: 700; color: #3a2200; padding: 2px 4px; border-radius: 7px;
  background: linear-gradient(to right,#ffe6ce,#ffba75);
}}
.wcard .ws {{ display: block; font-size: 12px; color: #929292; margin-top: 3px; }}
.wcard .wbtn {{
  flex: none; height: 30px; padding: 0 14px; border-radius: 15px; font-size: 13px; font-weight: 600;
  display: inline-flex; align-items: center; justify-content: center;
}}
.wcard .wbtn.solid {{ background: #F32F41; color: #fff; }}
.wcard .wbtn.line {{ background: #fff; color: #333; border: 1px solid #D7D7D5; font-weight: 400; }}
/* 剑琅规范 ModalPopup/centered/dual/default：左右 32px（宽 326）· 圆角 16 · 内边距 20 · 无阴影 */
.mp-card {{
  width: 326px; box-sizing: border-box; background: #fff; border-radius: 16px; padding: 20px;
  box-shadow: none; display: flex; flex-direction: column; align-items: stretch;
}}
.mp-title {{ font-size: 17px; font-weight: 600; color: #333; text-align: center; line-height: 24px; }}
.mp-sub {{ font-size: 16px; font-weight: 400; color: #929292; text-align: center; line-height: 24px; margin-top: 8px; }}
.mp-acts {{ display: flex; gap: 12px; margin-top: 8px; padding-top: 12px; }}
.mp-btn {{
  flex: 1; height: 48px; border-radius: 12px; font-size: 16px; font-weight: 500; font-family: inherit;
  display: flex; align-items: center; justify-content: center; cursor: pointer; pointer-events: auto;
  box-shadow: none; -webkit-appearance: none; appearance: none;
}}
.mp-btn.outline {{ background: #fff; color: #F32F41; border: 1px solid #F32F41; }}
.mp-btn.primary {{ background: #F32F41; color: #fff; border: 0; }}
.co-card {{
  background: #fff; border-radius: 12px; margin-bottom: 10px; overflow: hidden;
}}
.co-top {{
  display: flex; align-items: center; gap: 9px; padding: 12px 16px;
  border-bottom: .5px solid #E7E7E7;
}}
.co-tag {{
  font-size: 11px; font-weight: 700; color: #fff; background: #06f;
  padding: 1px 5px; border-radius: 3px; margin-right: 4px;
}}
.co-name {{ font-size: 15px; font-weight: 500; }}
.co-price {{ margin-left: auto; font-size: 15px; font-weight: 600; }}
.co-row {{
  display: flex; align-items: center; min-height: 40px; padding: 0 16px;
  font-size: 14px; border-bottom: .5px dashed #E7E7E7;
}}
.co-row:last-child {{ border-bottom: 0; }}
.co-row .lbl {{ color: #333; }}
.co-row .val {{ margin-left: auto; color: #333; max-width: 220px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.co-row .val.muted {{ color: var(--muted); }}
.tag {{
  font-size: 11px; padding: 2px 6px; border-radius: 4px; font-weight: 600; margin-left: 6px;
}}
.tag.learn {{ background: #EEF3FF; color: #3B5BDB; }}
.tag.hand {{ background: var(--warn-soft); color: var(--warn); }}
.foot {{
  flex: none; padding: 10px 16px calc(10px + 18px); background: #fff;
  box-shadow: 0 -4px 8px -6px rgba(0,0,0,.12); display: flex; gap: 10px;
}}
.btn {{
  flex: 1; height: 46px; border-radius: 6.5px; border: 0; font-size: 17px;
  font-weight: 500; font-family: inherit; cursor: pointer;
}}
.btn.primary {{ background: #f42f41; color: #fff; }}
.btn.ghost {{ background: #fff2f2; color: #f32f41; }}
.toast {{
  position: absolute; left: 50%; bottom: 110px; transform: translateX(-50%);
  background: rgba(0,0,0,.78); color: #fff; padding: 8px 14px; border-radius: 8px;
  font-size: 12px; z-index: 50; display: none; white-space: nowrap;
}}
.toast.on {{ display: block; }}

/* ===== 内联首页样式（来自首页改造原型）===== */
{home_style}

/* 内联时压制首页外壳，并恢复主壳布局（防首页 CSS 泄漏） */
#homeInline .shell {{ display:block !important; padding:0 !important; margin:0 !important; gap:0 !important; width:390px !important; min-height:844px !important; }}
#homeInline .side, #homeInline .cap {{ display:none !important; }}
#homeInline .device {{
  border:0 !important; border-radius:0 !important; box-shadow:none !important;
  width:390px !important; height:844px !important; margin:0 !important;
}}
body > .shell {{
  display:flex !important; gap:28px !important; padding:28px 20px 60px !important;
  align-items:flex-start !important; justify-content:center !important; flex-wrap:wrap !important;
  width:auto !important; min-height:0 !important; margin:0 !important;
}}
body > .shell > .side {{
  display:block !important; width:260px !important; position:sticky !important;
  background:#1c1c1e !important; color:#e8e8e8 !important;
}}
body > .shell > .device#phone {{
  width:390px !important; height:844px !important; border-radius:36px !important;
  border:3px solid #1c1c1c !important; box-shadow:0 18px 48px rgba(0,0,0,.14) !important;
  position:relative !important; overflow:hidden !important; flex:none !important;
}}
body > .shell > .tip-panel {{
  display:block !important; width:300px !important; flex:none !important;
}}
html, body {{ width:auto !important; height:auto !important; overflow:auto !important; }}

/* ===== 现网选择顾客 s4（内联）===== */
{pick_style}
  </style>
</head>
<body>
  <div class="shell">
    {aside}

    <div class="device" id="phone">
      <div class="toast" id="flowToast"></div>

      <!-- 1 现网首页（内联，无 iframe） -->
      <section class="screen on" id="home">
        <div id="homeInline">
          {home_device}
        </div>
      </section>

      {mid}

      <!-- 4b 现网选择顾客 s4 -->
      <section class="screen" id="pickCust">
        {pick_body}
      </section>

      {staff_frag}
      {pay_frag}

      <div class="center-dlg" id="stationDlg">
        <div class="mp-card" data-spec="ModalPopup/centered/dual/default">
          <div class="mp-title" id="stationNames">—</div>
          <div class="mp-sub">按水单上的这些工位名设置本店吗？<br>本店当前：<span id="stationShopNames">大工 / 中工 / 小工</span><br>每种版式只问一次</div>
          <div class="mp-acts">
            <button type="button" class="mp-btn outline" id="btnStationNo">先不修改</button>
            <button type="button" class="mp-btn primary" id="btnStationOk">按此设置</button>
          </div>
        </div>
      </div>

      <!-- 5 现网开单结算（内联，无 iframe） -->
      <section class="screen" id="bill2">
        <div id="billInline">
          {bill_body}
        </div>
      </section>
    </div>

    <aside class="tip-panel" id="tipPanel" aria-label="方案说明">
      <h2>方案说明</h2>
      <div class="tip-screen" id="tipScreenLab">当前屏</div>
      <div id="tipBody"><div class="tip-empty">切换左侧流程或样本后，说明显示在这里（不进入真机页）。</div></div>
    </aside>
  </div>

  <script>
<<<WATER_FLOW_JS>>>
  </script>

  <script>
  /* ===== 内联首页逻辑（来自首页改造原型）===== */
  {home_script}
  </script>
</body>
</html>
"""
    flow_js = (ROOT / "_water_flow.js").read_text(encoding="utf-8")
    out = out.replace("<<<WATER_FLOW_JS>>>", flow_js)
    OUT.write_text(out, encoding="utf-8")
    print("wrote", OUT, "bytes", OUT.stat().st_size)


if __name__ == "__main__":
    main()
