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
        await page.wait_for_timeout(500)
        info = await page.evaluate(
            """() => {
              const card = document.querySelector('.member-card');
              const btn = document.querySelector('.member-card .ops .btn');
              const cards = document.querySelector('.member-card .cards');
              const guest = document.querySelector('.guest-card');
              const s = getComputedStyle(card);
              const bs = getComputedStyle(btn);
              const cs = getComputedStyle(cards);
              const gs = getComputedStyle(guest);
              const rect = card.getBoundingClientRect();
              const cr = cards.getBoundingClientRect();
              const br = btn.getBoundingClientRect();
              return {
                s6: document.getElementById('s6').className,
                card: {h:s.height, overflow:s.overflow, bg:s.backgroundColor, pad:s.padding},
                btn: {
                  bg: bs.backgroundColor,
                  bgImg: bs.backgroundImage,
                  w: bs.width, h: bs.height,
                  pad: bs.padding, border: bs.border,
                  color: bs.color,
                  left: br.left - rect.left,
                  top: br.top - rect.top,
                },
                cards: {
                  display: cs.display,
                  top: cr.top - rect.top,
                  bottom: cr.bottom - rect.top,
                  clipped: cr.bottom > rect.bottom + 0.5,
                },
                guestDisplay: gs.display,
                cardH: rect.height,
              };
            }"""
        )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        await page.locator("#phone").screenshot(path=str(OUT / "bill2_member_diag.png"))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
