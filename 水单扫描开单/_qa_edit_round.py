import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"
OUT = Path(__file__).parent / "_figma_shots"


async def shot(page, name):
    await page.locator("#phone").screenshot(path=str(OUT / f"edit_{name}.png"))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": 1440, "height": 1000})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("dialog", lambda d: errs.append("native dialog: " + d.message))
        await page.goto(URL)
        await page.evaluate("localStorage.clear()")
        await page.reload()
        await page.wait_for_timeout(400)
        await page.evaluate("waterShow('confirm')")
        await page.wait_for_timeout(200)
        await page.click("#btnStationNo")
        await page.wait_for_timeout(200)
        await shot(page, "confirm")
        body = page.locator("#confirmBody")
        print("has 纸面 row:", await page.evaluate("[...document.querySelectorAll('#confirmBody .co-row .lbl')].some(e=>e.textContent.trim()==='纸面')"))
        print("has 必填:", "必填" in await body.inner_text())

        # project
        await page.click("[data-act=project]")
        await page.wait_for_timeout(200)
        await page.click(".v2-cat-item[data-pname='单剪']")
        await page.click(".v2-cat-item.is-picking [data-step='1']")
        await shot(page, "price")
        await page.click("#livePriceOk")
        print("project:", await page.evaluate("[editState.items[0].name, editState.items[0].qty, editState.items[0].unitPrice, editState.items[0].linePrice, editState.payable]"))

        # payable keypad
        await page.click("[data-act=payable]")
        for k in ["clear", "8", "8", "ok"]:
            await page.click(f"#liveAmtKeys [data-k='{k}']")
        print("payable:", await page.evaluate("[editState.payable, editState.items[0].linePrice]"))

        # staff with appoint
        await page.click("[data-act=staff][data-ri='0']")
        await shot(page, "staff")
        await page.click("#liveStaffBody [data-sid='st1']")
        await page.click("#confirmBody [data-ap-ri='0'] .ap-sw")
        print("role0:", await page.evaluate("[editState.roles[0].staffName, editState.roles[0].appoint, editState.roles[0].label]"))

        # add staff
        await page.click("[data-act=addStaff]")
        await page.wait_for_timeout(150)
        await shot(page, "addstaff")
        await page.click("#liveStaffBody [data-sid='st4']")
        print("roles:", await page.evaluate("editState.roles.map(r=>[r.label,r.staffName,r.appoint])"))
        print("addStaff row left:", await page.evaluate("!!document.querySelector('[data-act=addStaff]')"))

        # manual
        await page.click("[data-act=manual]")
        await page.fill("#liveManualInput", "0017358")
        await page.click("#liveManualOk")
        # date
        await page.click("[data-act=date]")
        await shot(page, "date")
        print("date disabled 12-08:", await page.evaluate("document.querySelector('#liveDateGrid [data-d=\"2026-12-08\"]').disabled"))
        await page.click("#liveDateGrid [data-d='2026-12-05']")
        await page.click("#liveDateOk")
        # remark
        await page.click("[data-act=remark]")
        await page.fill("#liveRemarkInput", "测试备注")
        await shot(page, "remark")
        await page.click("#liveRemarkOk")
        print("fields:", await page.evaluate("[editState.serial, editState.date, editState.remark]"))
        await shot(page, "confirm_after")
        print("errors:", errs)
        await b.close()


asyncio.run(main())
