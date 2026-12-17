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
        await page.evaluate("localStorage.clear()")

        # GMS confirm: raw hint + hidden empty roles
        await page.evaluate(
            """() => {
              setSample('gms', {silent:true});
              setStationDecision(stationComboKey(currentSample()), 'mapped');
              applyStationMode('mapped');
              waterShow('confirm');
              document.getElementById('stationDlg').classList.remove('on');
            }"""
        )
        await page.wait_for_timeout(300)
        gms_rows = await page.evaluate(
            """() => [...document.querySelectorAll('#confirmBody .edit-row, #confirmBody .co-row, #confirmBody .muted-row')]
              .map(el => el.innerText.replace(/\\s+/g,' ').trim())"""
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_gms_confirm_v2.png"))

        # GMS bill2: anchor hint
        await page.evaluate(
            """() => {
              editState.pay = 'wechat';
              renderConfirm();
              renderBill();
              waterShow('bill2');
            }"""
        )
        await page.wait_for_timeout(400)
        gms_bill = await page.evaluate(
            """() => {
              const h = document.getElementById('billAnchorHint');
              return {
                hintHidden: h.hidden,
                hintText: h.textContent.trim(),
                coPay: document.getElementById('coPay').textContent.trim(),
                linePay: document.getElementById('billLinePay').textContent.trim(),
              };
            }"""
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_gms_bill2_v2.png"))

        # JJF sequential: empty hidden
        await page.evaluate(
            """() => {
              setSample('jjf', {silent:true});
              setStationDecision(stationComboKey(currentSample()), 'sequential');
              applyStationMode('sequential');
              waterShow('confirm');
              document.getElementById('stationDlg').classList.remove('on');
            }"""
        )
        await page.wait_for_timeout(300)
        jjf_seq = await page.evaluate(
            """() => [...document.querySelectorAll('#confirmBody .edit-row, #confirmBody .muted-row')]
              .map(el => el.innerText.replace(/\\s+/g,' ').trim())"""
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_jjf_seq_v2.png"))

        # JJF bill2 no hint when equal
        await page.evaluate(
            """() => {
              editState.member = {id:'m1', name:'陈女士', card:'25', phone:'', vip:true};
              editState.roles[0].staffName = '林屿森';
              editState.roles[1].staffName = '何苏叶';
              editState.pay = 'card';
              renderBill();
              waterShow('bill2');
            }"""
        )
        await page.wait_for_timeout(300)
        jjf_bill = await page.evaluate(
            "() => ({ hintHidden: document.getElementById('billAnchorHint').hidden })"
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_jjf_bill2_v2.png"))

        print(json.dumps({
            "gms_rows": gms_rows,
            "gms_bill": gms_bill,
            "jjf_seq": jjf_seq,
            "jjf_bill": jjf_bill,
        }, ensure_ascii=False, indent=2))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
