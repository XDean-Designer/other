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
              setSample('gms', {silent:true});
              editState.pay = 'wechat';
              renderBill();
              waterShow('bill2');
            }"""
        )
        await page.wait_for_timeout(400)
        info = await page.evaluate(
            """() => {
              const card = document.querySelector('#s6 .guest-card');
              const r = card.getBoundingClientRect();
              const el = document.elementFromPoint(r.left + 40, r.top + 40);
              const chain = [];
              let n = el;
              while (n && chain.length < 8) {
                const s = getComputedStyle(n);
                chain.push({
                  tag: n.tagName, cls: String(n.className||'').slice(0,60),
                  bg: s.backgroundColor, disp: s.display, w: s.width, h: s.height,
                  br: s.borderRadius, pos: s.position, left: s.left, top: s.top
                });
                n = n.parentElement;
              }
              const gender = document.querySelector('.avatars-gender');
              const def = document.querySelector('.avatars-default');
              const btn = document.querySelector('.guest-card .btn');
              return {
                chain,
                genderDisp: gender && getComputedStyle(gender).display,
                defDisp: def && getComputedStyle(def).display,
                btn: btn && {
                  bg: getComputedStyle(btn).backgroundImage,
                  bgc: getComputedStyle(btn).backgroundColor,
                  flex: getComputedStyle(btn).flex,
                  h: getComputedStyle(btn).height,
                  w: getComputedStyle(btn).width,
                },
                confirmMcardAffects: !!document.querySelector('#s6 .member-card.mcard'),
                memberDisp: getComputedStyle(document.querySelector('#s6 .member-card')).display,
              };
            }"""
        )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        await page.locator("#s6 .guest-card").screenshot(path=str(OUT / "qa_guest_crop.png"))
        # also confirm guest mcard
        await page.evaluate("waterShow('confirm')")
        await page.wait_for_timeout(300)
        await page.locator("#phone").screenshot(path=str(OUT / "qa_confirm_guest.png"))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
