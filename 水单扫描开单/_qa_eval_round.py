import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"
OUT = Path(__file__).parent / "_figma_shots"
OUT.mkdir(exist_ok=True)


async def phone_shot(page, name):
    await page.locator("#phone").screenshot(path=str(OUT / f"eval_{name}.png"))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": 1440, "height": 1000})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(URL)
        await page.evaluate("localStorage.clear()")
        await page.reload()
        await page.wait_for_timeout(500)

        # cam shutter
        await page.evaluate("waterShow('cam')")
        await page.wait_for_timeout(200)
        await phone_shot(page, "cam")
        await page.click("#btnCamShot")
        await page.wait_for_timeout(1500)
        print("after shutter:", await page.evaluate("currentFlowScreen"))
        print("station dlg on:", await page.evaluate("document.getElementById('stationDlg').classList.contains('on')"))
        print("shop names:", await page.inner_text("#stationShopNames"))
        await phone_shot(page, "station")
        await page.click("#btnStationNo")
        await page.wait_for_timeout(200)
        await phone_shot(page, "jjf_confirm")

        # gms
        await page.evaluate("setSample('gms',{silent:true}); waterShow('confirm')")
        await page.wait_for_timeout(300)
        if await page.evaluate("document.getElementById('stationDlg').classList.contains('on')"):
            await page.click("#btnStationOk")
        await page.wait_for_timeout(200)
        await phone_shot(page, "gms_confirm")
        print("gms confirm text:", (await page.inner_text("#confirmBody")).replace("\n", " | ")[:400])
        # fill required staff? 小张 matched, no card -> need pay
        await page.evaluate("editState.pay='wechat'; renderConfirm();")
        await page.click("#btnToBill2")
        await page.wait_for_timeout(400)
        await phone_shot(page, "gms_bill2")
        for i in ["billDate", "billItemPrice", "billLinePay", "coPay", "billManual", "billRemark", "billAnchorHint"]:
            print(i, "=", await page.evaluate(f"(document.getElementById('{i}')||{{}}).textContent"))
        # pay -> rescan same slip -> dup hint
        await page.evaluate("window.waterOnPaid(); waterShow('home')")
        await page.evaluate("waterShow('confirm')")
        await page.wait_for_timeout(300)
        print("dup hint:", await page.evaluate("!!document.querySelector('#confirmBody .dup-hint')"))
        await phone_shot(page, "gms_dup")
        print("errors:", errs)
        await b.close()


asyncio.run(main())
