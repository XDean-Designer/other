import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"
OUT = Path(__file__).parent / "_figma_shots"


async def shot(page, name):
    await page.locator("#phone").screenshot(path=str(OUT / f"ui_{name}.png"))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": 1440, "height": 1000})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(URL)
        await page.evaluate("localStorage.clear()")
        await page.reload()
        await page.wait_for_timeout(400)
        await page.evaluate("waterShow('confirm')")
        await page.wait_for_timeout(300)
        await shot(page, "station")
        await page.click("#btnStationNo")
        await page.wait_for_timeout(200)
        await shot(page, "jjf_need")
        await page.evaluate("waterPickMember('陈女士','25','138****0025',true)")
        await page.wait_for_timeout(300)
        await shot(page, "jjf_member")
        await page.evaluate("setSample('gms',{silent:true}); waterShow('confirm'); closeStationDlg()")
        await page.wait_for_timeout(300)
        await shot(page, "gms_guest")
        print("errors:", errs)
        await b.close()


asyncio.run(main())
