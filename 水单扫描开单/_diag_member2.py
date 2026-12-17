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
              setSample('jjf', {silent:true});
              editState.member = {id:'m1', name:'陈女士', card:'25', phone:'', vip:true};
              editState.pay = 'card';
              renderBill();
              waterShow('bill2');
            }"""
        )
        await page.wait_for_timeout(400)
        info = await page.evaluate(
            """() => {
              const card = document.querySelector('.member-card');
              const r = card.getBoundingClientRect();
              // sample pixels around expected white zone (right side of card)
              const samples = [];
              const pts = [
                [r.left + r.width - 50, r.top + 40],
                [r.left + r.width - 90, r.top + 40],
                [r.left + 200, r.top + 40],
                [r.left + 40, r.top + 40],
                [r.left + 40, r.top + r.height - 8],
              ];
              // elements at white-ish area
              const el = document.elementFromPoint(r.left + r.width - 60, r.top + 36);
              const chain = [];
              let n = el;
              while (n && n !== document.body) {
                const s = getComputedStyle(n);
                chain.push({
                  tag: n.tagName, id: n.id, cls: n.className && String(n.className).slice(0,80),
                  bg: s.backgroundColor, bgImg: s.backgroundImage.slice(0,80),
                  w: s.width, h: s.height, br: s.borderRadius, flex: s.flex,
                });
                n = n.parentElement;
              }
              // also check global .btn applied flex
              const btn = document.querySelector('.member-card .ops .btn');
              const bs = getComputedStyle(btn);
              return {
                flex: bs.flex, flexGrow: bs.flexGrow, width: bs.width, height: bs.height,
                bgImg: bs.backgroundImage, bg: bs.backgroundColor,
                chain,
                btnHtml: btn.outerHTML,
                opsHtml: document.querySelector('.member-card .ops').outerHTML,
              };
            }"""
        )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        card = page.locator(".member-card")
        await card.screenshot(path=str(OUT / "bill2_member_crop.png"))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
