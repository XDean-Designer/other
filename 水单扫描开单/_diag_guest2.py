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
              const gender = document.querySelector('#s6 .avatars-gender');
              const def = document.querySelector('#s6 .avatars-default');
              const img = def && def.querySelector('img');
              const r = card.getBoundingClientRect();
              // sample pixels left of avatar area
              return {
                dataG: card.getAttribute('data-g'),
                s6: document.getElementById('s6').className,
                guestDisp: getComputedStyle(card).display,
                memberDisp: getComputedStyle(document.querySelector('#s6 .member-card')).display,
                genderDisp: gender && getComputedStyle(gender).display,
                defDisp: def && getComputedStyle(def).display,
                img: img && {
                  src: img.getAttribute('src'),
                  w: getComputedStyle(img).width,
                  h: getComputedStyle(img).height,
                  br: getComputedStyle(img).borderRadius,
                  bg: getComputedStyle(img).backgroundColor,
                  maxW: getComputedStyle(img).maxWidth,
                },
                avWrap: def && {
                  w: getComputedStyle(def).width,
                  h: getComputedStyle(def).height,
                  br: getComputedStyle(def).borderRadius,
                  overflow: getComputedStyle(def).overflow,
                  bg: getComputedStyle(def).backgroundColor,
                },
              };
            }"""
        )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        await page.locator("#s6 .guest-card").screenshot(path=str(OUT / "qa_guest_crop_v2.png"))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
