import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"
OUT = Path(__file__).parent / "_figma_shots"


async def shot(page, name, full=False):
    if full:
        await page.evaluate("document.getElementById('confirmBody').scrollTop = 9999")
    await page.locator("#phone").screenshot(path=str(OUT / f"hjz_{name}.png"))


async def state(page, expr):
    return await page.evaluate(expr)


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
        await page.click("#btnSampleHjz")
        await page.evaluate("waterShow('confirm')")
        await page.wait_for_timeout(200)
        print("station dlg:", await state(page, "document.getElementById('stationDlg').classList.contains('on')"))
        await page.click("#btnStationOk")
        await page.wait_for_timeout(200)
        await shot(page, "confirm")
        print("items:", await state(page, "editState.items.map(i=>[i.name,i.unitPrice,i.paperPrice,i.linePrice,i.needConfirm])"))
        print("payable:", await state(page, "editState.payable"), "sum lines:", await state(page, "editState.items.reduce((a,i)=>a+i.linePrice,0)"))
        print("pays:", await state(page, "JSON.stringify(editState.pays)"), "needConfirm:", await state(page, "editState.payNeedConfirm"))
        print("miss:", await state(page, "missingRequired()"))
        await shot(page, "confirm_bottom", full=True)

        # 确认分类格：染色 → 植物染
        await page.evaluate("document.getElementById('confirmBody').scrollTop = 0")
        await page.click("#confirmBody [data-act=project][data-ii='1']")
        await page.wait_for_timeout(200)
        print("price sheet title/group:", await state(page, "[livePriceTitle.textContent, priceUi.group, priceUi.tab]"))
        await shot(page, "price_confirm")
        await page.click(".v2-cat-item[data-pname='植物染']")
        await page.click("#livePriceOk")
        await page.click("#confirmBody [data-act=project][data-ii='2']")
        await page.wait_for_timeout(150)
        print("product sheet tab:", await state(page, "priceUi.tab"))
        await page.click("#livePriceOk")
        print("after confirm items:", await state(page, "editState.items.map(i=>[i.name,i.linePrice,i.needConfirm])"), "payable", await state(page, "editState.payable"))

        # add + delete item
        await page.click("#confirmBody [data-act=addItem]")
        await page.click(".v2-cat-item[data-pname='护发']")
        await page.click("#livePriceOk")
        print("after add:", await state(page, "editState.items.map(i=>[i.name,i.linePrice])"), "payable", await state(page, "editState.payable"))
        await page.click("#confirmBody [data-del-ii='3']")
        print("after del:", await state(page, "editState.items.map(i=>[i.name,i.linePrice])"), "payable", await state(page, "editState.payable"))

        # member (圈会员无卡号) → 消卡并入
        await page.evaluate("waterOnCustPick('water-cust-pick',{kind:'member',name:'李女士',card:'6602',vip:true})")
        await page.wait_for_timeout(150)
        print("pays after member:", await state(page, "JSON.stringify(editState.pays.map(p=>[p.id,p.amount]))"))
        print("miss:", await state(page, "missingRequired()"))

        # staff 5 → pick
        await page.click("#confirmBody [data-act=staff][data-ri='1']")
        await page.click("#liveStaffBody [data-sid='st2']")

        # pay sheet: prefilled, add cash remainder
        await page.click("[data-act=pay]")
        await page.wait_for_timeout(150)
        print("sheet prefill:", await state(page, "[...document.querySelectorAll('#paySheetList [data-pay-box]')].map(b=>b.dataset.payBox+':'+b.querySelector('input').value).filter(s=>!s.endsWith(':0.00'))"))
        await shot(page, "pay_prefill")
        await page.click("[data-pay-box=cash]")
        await page.click("#livePayAmt")
        await page.click("#livePayOk")
        await page.wait_for_timeout(150)
        print("pays saved:", await state(page, "JSON.stringify(editState.pays.map(p=>[p.id,p.amount]))"), "needConfirm", await state(page, "editState.payNeedConfirm"))
        print("miss:", await state(page, "missingRequired()"))
        print("btn:", await page.locator("#btnToBill2").inner_text())
        await page.click("#btnToBill2")
        await page.wait_for_timeout(250)
        print("bill items:", await state(page, "[...document.querySelectorAll('#coItems .co-item')].map(e=>e.querySelector('.co-name').textContent+'|'+e.querySelector('.co-sum-row .num').textContent)"))
        print("coPay:", await state(page, "coPay.textContent"), "hint:", await state(page, "billAnchorHint.hidden ? '' : billAnchorHint.textContent"))
        await page.locator("#phone").screenshot(path=str(OUT / "hjz_bill.png"))

        # regression: jjf single item still renders staff inside card
        await page.click("#btnSampleJjf")
        await page.evaluate("waterShow('confirm')")
        await page.wait_for_timeout(200)
        print("jjf items:", await state(page, "editState.items.length"), "staff card label:", await state(page, "!!document.querySelector('.co-sec-lab')"))
        print("jjf station dlg (other shop):", await state(page, "document.getElementById('stationDlg').classList.contains('on')"))
        print("errors:", errs)
        await b.close()


asyncio.run(main())
