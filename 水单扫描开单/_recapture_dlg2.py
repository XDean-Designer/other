# -*- coding: utf-8 -*-
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parent / "_figma_shots"
URL = "http://127.0.0.1:8767/水单扫描开单-方案原型.html"


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
        await page.goto(URL, wait_until="networkidle")
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="networkidle")
        await page.wait_for_timeout(800)
        await page.evaluate("setSample('jjf', {silent:true}); waterShow('confirm');")
        await page.wait_for_selector("#stationDlg.on", timeout=5000)
        info = await page.evaluate(
            """() => {
          const d = document.getElementById('stationDlg');
          const r = d.getBoundingClientRect();
          const s = getComputedStyle(d);
          return {cls:d.className, display:s.display, z:s.zIndex, w:r.width, h:r.height, top:r.top, t:d.querySelector('.dlg-t')?.textContent};
        }"""
        )
        print(info)
        await page.wait_for_timeout(300)
        path = OUT / "07_station_dlg.png"
        await page.locator("#phone").screenshot(path=str(path))
        print("bytes", path.stat().st_size)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
