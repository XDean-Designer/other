# -*- coding: utf-8 -*-
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parent / "_figma_shots"
URL = "http://127.0.0.1:8767/水单扫描开单-方案原型.html"


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 1000})
        await page.goto(URL, wait_until="networkidle")
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="networkidle")
        await page.wait_for_timeout(600)
        await page.evaluate("setSample('jjf', {silent:true}); waterShow('confirm');")
        await page.wait_for_timeout(700)
        on = await page.evaluate("document.getElementById('stationDlg').classList.contains('on')")
        print("dlg on", on)
        await page.locator("#phone").screenshot(path=str(OUT / "07_station_dlg.png"))
        await page.evaluate("document.getElementById('stationDlg').classList.remove('on')")
        await page.evaluate(
            "editState.member={id:'m1',name:'陈女士',card:'25',phone:'',vip:true};"
            "editState.pay='card'; renderConfirm(); openLivePay();"
        )
        await page.wait_for_timeout(600)
        await page.locator("#phone").screenshot(path=str(OUT / "10_pay_sheet.png"))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
