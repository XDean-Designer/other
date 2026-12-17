import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"
OUT = Path(__file__).parent / "_figma_shots"


async def shot(page, name):
    await page.locator("#phone").screenshot(path=str(OUT / f"pay_{name}.png"))


async def toast(page):
    return await page.evaluate("(document.getElementById('waterToast')||document.querySelector('.toast')||{}).textContent||''")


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

        # 指定 switch
        if not await page.locator("#confirmBody [data-ap-ri]").count():
            await page.click("#confirmBody [data-act=staff]")
            await page.wait_for_timeout(150)
            await page.click("#liveStaffBody [data-sid='st1']")
            await page.wait_for_timeout(150)
        sw = page.locator("#confirmBody [data-ap-ri]").first
        print("switch label before:", await sw.inner_text(), await page.evaluate("editState.roles.map(r=>r.appoint)"))
        await sw.locator(".ap-sw").click()
        await page.wait_for_timeout(100)
        sw = page.locator("#confirmBody [data-ap-ri]").first
        print("switch label after:", await sw.inner_text(), await page.evaluate("editState.roles.map(r=>r.appoint)"))
        print("staff sheet opened by switch:", await page.evaluate("document.getElementById('liveStaffMask').classList.contains('on')"))
        print("appoint seg gone:", await page.evaluate("!document.getElementById('liveStaffAppoint')"))
        await shot(page, "switch")

        # pick member then open pay
        await page.evaluate("waterOnCustPick('water-cust-pick',{kind:'member',name:'王女士',card:'8001',vip:true})")
        await page.wait_for_timeout(200)
        print("pays after member:", await page.evaluate("JSON.stringify(editState.pays)"))
        await page.click("[data-act=pay]")
        await page.wait_for_timeout(200)
        await shot(page, "sheet_member")
        payable = await page.evaluate("editState.payable")
        print("payable:", payable)

        # tap wechat empty box → fills remainder? member has full → clears others, wechat full
        await page.click("[data-pay-box=wechat]")
        await page.wait_for_timeout(100)
        print("after wechat tap:", await page.evaluate("[...document.querySelectorAll('#paySheetList [data-pay-box]')].map(b=>b.dataset.payBox+':'+b.querySelector('input').value).filter(s=>!s.endsWith(':0.00'))"))
        # type 10 in wechat, blur, tap cash → remainder
        await page.fill("[data-pay-box=wechat] .pay-amt", "10")
        await page.click("#livePayAmt")
        await page.click("[data-pay-box=cash]")
        await page.wait_for_timeout(100)
        print("combo:", await page.evaluate("[...document.querySelectorAll('#paySheetList [data-pay-box]')].map(b=>b.dataset.payBox+':'+b.querySelector('input').value+(b.classList.contains('on')?'*':'')).filter(s=>!s.includes(':0.00'))"))
        await shot(page, "combo")

        # underpay
        await page.fill("[data-pay-box=cash] .pay-amt", "1")
        await page.click("#livePayAmt")
        await page.click("#livePayOk")
        await page.wait_for_timeout(100)
        print("underpay toast:", await toast(page), "still open:", await page.evaluate("document.getElementById('livePayMask').classList.contains('on')"))

        # member: clear others by tapping member (others sum < payable → remainder)
        await page.fill("[data-pay-box=cash] .pay-amt", "0")
        await page.click("#livePayAmt")
        await page.click("[data-pay-box=member]")
        await page.wait_for_timeout(100)
        print("member fill:", await page.evaluate("document.querySelector('[data-pay-box=member] input').value"))
        await page.click("[data-pay-box=member]")
        await page.wait_for_timeout(150)
        print("alloc open:", await page.evaluate("document.getElementById('livePayMask').classList.contains('is-alloc')"),
              await page.evaluate("[payAllocRecharge.value, payAllocGift.value]"))
        await shot(page, "alloc")
        await page.fill("#payAllocRecharge", "5000")
        await page.click(".pay-alloc__title")
        await page.click("#livePayAllocOk")
        print("over balance toast:", await toast(page))
        await page.click("[data-alloc-clear=recharge]")
        await page.fill("#payAllocGift", "20")
        await page.click(".pay-alloc__title")
        await page.click("#livePayAllocOk")
        await page.wait_for_timeout(100)
        print("member after alloc:", await page.evaluate("document.querySelector('[data-pay-box=member] input').value"))
        await page.click("#livePayOk")
        print("underpay again:", await toast(page))
        await page.fill("[data-pay-box=wechat] .pay-amt", "")
        await page.click("#livePayAmt")
        await page.click("[data-pay-box=wechat]")
        await page.click("#livePayAmt")
        print("wechat remainder:", await page.evaluate("document.querySelector('[data-pay-box=wechat] input').value"))
        await page.click("#livePayOk")
        await page.wait_for_timeout(150)
        print("pays saved:", await page.evaluate("JSON.stringify(editState.pays)"))
        print("pay row:", await page.locator("[data-act=pay] .val").inner_text())
        await shot(page, "confirm_after")

        # change payable → combo cleared
        await page.click("[data-act=payable]")
        for k in ["clear", "9", "9", "ok"]:
            await page.click(f"#liveAmtKeys [data-k='{k}']")
        print("pays after payable change:", await page.evaluate("JSON.stringify(editState.pays)"))
        print("errors:", errs)
        await b.close()


asyncio.run(main())
