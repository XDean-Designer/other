# -*- coding: utf-8 -*-
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parent / "_figma_shots"
URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
        await page.goto(URL, wait_until="networkidle")
        await page.evaluate(
            """() => {
              localStorage.clear();
              setSample('gms', {silent:true});
              const k = stationComboKey(currentSample());
              setStationDecision(k, 'mapped');
              applyStationMode('mapped');
              editState.pay = 'wechat';
              waterShow('confirm');
              document.getElementById('stationDlg').classList.remove('on');
            }"""
        )
        await page.wait_for_timeout(400)
        info = await page.evaluate(
            """() => {
              const card = document.querySelector('#confirmBody .mcard');
              const r = card.getBoundingClientRect();
              // probe right side where white appears
              const pts = [0.15, 0.5, 0.75, 0.9].map(p => {
                const x = r.left + r.width * p;
                const y = r.top + r.height / 2;
                const el = document.elementFromPoint(x, y);
                const s = getComputedStyle(el);
                const cs = getComputedStyle(card);
                return {
                  p,
                  tag: el && el.tagName,
                  cls: el && String(el.className||'').slice(0,40),
                  elBg: s.backgroundColor,
                  cardBg: cs.backgroundColor,
                  cardBgImg: cs.backgroundImage,
                };
              });
              const s = getComputedStyle(card);
              return {
                tag: card.tagName,
                bg: s.backgroundColor,
                bgImg: s.backgroundImage,
                appearance: s.appearance || s.webkitAppearance,
                pad: s.padding,
                display: s.display,
                pts,
                html: card.outerHTML.slice(0, 280),
              };
            }"""
        )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        await page.locator("#confirmBody .mcard").screenshot(path=str(OUT / "qa_confirm_mcard_crop.png"))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
