# -*- coding: utf-8 -*-
"""Reverse QA for water-slip billing prototype."""
import asyncio
import json
from pathlib import Path

from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"
OUT = Path(__file__).resolve().parent / "_figma_shots"


async def main() -> None:
    findings = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
        await page.goto(URL, wait_until="networkidle")
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="networkidle")

        # ---- GMS confirm baseline ----
        await page.evaluate(
            """() => {
              setSample('gms', {silent:true});
              const k = stationComboKey(currentSample());
              setStationDecision(k, 'mapped');
              applyStationMode('mapped');
              waterShow('confirm');
            }"""
        )
        await page.wait_for_timeout(300)
        gms = await page.evaluate(
            """() => {
              const btn = document.getElementById('btnToBill2');
              return {
                payable: editState.payable,
                linePrice: editState.linePrice,
                pay: editState.pay,
                member: editState.member,
                hasCard: editState.hasCard,
                btnText: btn && btn.textContent,
                btnDisabled: btn && btn.disabled,
                miss: missingRequired(),
                roles: editState.roles.map(r => ({
                  label: r.label, raw: r.raw, staff: r.staffName, req: r.required
                })),
              };
            }"""
        )
        findings.append({"case": "gms_confirm", "data": gms})

        # click while incomplete
        await page.evaluate("document.getElementById('btnToBill2').click()")
        await page.wait_for_timeout(200)
        findings.append(
            {
                "case": "gms_click_incomplete_stays",
                "data": await page.evaluate(
                    "() => ({ bill2on: document.getElementById('bill2').classList.contains('on'), confirmOn: document.getElementById('confirm').classList.contains('on') })"
                ),
            }
        )

        # pay only -> should unlock (guest, staff already matched)
        await page.evaluate(
            """() => {
              editState.pay = 'wechat';
              renderConfirm();
              renderBill();
            }"""
        )
        await page.wait_for_timeout(150)
        findings.append(
            {
                "case": "gms_after_pay",
                "data": await page.evaluate(
                    """() => ({
                      miss: missingRequired(),
                      btnDisabled: document.getElementById('btnToBill2').disabled,
                      btnText: document.getElementById('btnToBill2').textContent,
                    })"""
                ),
            }
        )

        await page.click("#btnToBill2")
        await page.wait_for_timeout(400)
        findings.append(
            {
                "case": "gms_bill2",
                "data": await page.evaluate(
                    """() => ({
                      onBill2: document.getElementById('bill2').classList.contains('on'),
                      s6: document.getElementById('s6').className,
                      guestDisp: getComputedStyle(document.getElementById('billGuest')).display,
                      memberDisp: getComputedStyle(document.getElementById('billMember')).display,
                      guestNm: document.getElementById('billGuestName').textContent,
                      payWay: document.getElementById('billPayWay').textContent.trim(),
                      coPay: document.getElementById('coPay').textContent.trim(),
                      linePay: document.getElementById('billLinePay').textContent.trim(),
                      itemPrice: document.getElementById('billItemPrice').textContent.trim(),
                      remark: document.getElementById('billRemark').textContent.trim(),
                      staff: document.getElementById('billStaff').textContent.trim(),
                    })"""
                ),
            }
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_gms_bill2.png"))

        # ---- JJF confirm: short card, staff pending ----
        await page.evaluate("localStorage.clear()")
        await page.evaluate(
            """() => {
              setSample('jjf', {silent:true});
              const k = stationComboKey(currentSample());
              setStationDecision(k, 'mapped');
              applyStationMode('mapped');
              waterShow('confirm');
            }"""
        )
        await page.wait_for_timeout(300)
        findings.append(
            {
                "case": "jjf_confirm",
                "data": await page.evaluate(
                    """() => ({
                      hasCard: editState.hasCard,
                      cardNo: editState.cardNo,
                      member: editState.member,
                      pay: editState.pay,
                      payable: editState.payable,
                      miss: missingRequired(),
                      btnDisabled: document.getElementById('btnToBill2').disabled,
                      roles: editState.roles.map(r => ({
                        label: r.label, raw: r.raw, staff: r.staffName, req: r.required
                      })),
                    })"""
                ),
            }
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_jjf_confirm.png"))

        # sequential cancel mapping
        await page.evaluate(
            """() => {
              const k = stationComboKey(currentSample());
              try { localStorage.removeItem('waterStationMap:' + k); } catch (e) {}
              setStationDecision(k, 'sequential');
              applyStationMode('sequential');
              renderConfirm();
            }"""
        )
        findings.append(
            {
                "case": "jjf_sequential_labels",
                "data": await page.evaluate(
                    "() => editState.roles.map(r => ({label:r.label, raw:r.raw, req:r.required}))"
                ),
            }
        )

        # GMS role double display
        await page.evaluate(
            """() => {
              setSample('gms', {silent:true});
              setStationDecision(stationComboKey(currentSample()), 'mapped');
              applyStationMode('mapped');
              waterShow('confirm');
            }"""
        )
        await page.wait_for_timeout(250)
        findings.append(
            {
                "case": "gms_role_rows",
                "data": await page.evaluate(
                    """() => [...document.querySelectorAll('#confirmBody .edit-row, #confirmBody .co-row')]
                      .map(el => el.innerText.replace(/\\s+/g,' ').trim())"""
                ),
            }
        )
        await page.locator("#phone").screenshot(path=str(OUT / "qa_gms_confirm.png"))

        # JJF bill2 after filling required
        await page.evaluate(
            """() => {
              setSample('jjf', {silent:true});
              setStationDecision(stationComboKey(currentSample()), 'mapped');
              applyStationMode('mapped');
              editState.member = {id:'m1', name:'陈女士', card:'25', phone:'', vip:true};
              editState.roles[0].staffName = '林屿森';
              editState.roles[0].staffId = 'st1';
              editState.roles[1].staffName = '何苏叶';
              editState.roles[1].staffId = 'st2';
              editState.pay = 'card';
              renderConfirm();
              renderBill();
              waterShow('bill2');
            }"""
        )
        await page.wait_for_timeout(400)
        findings.append(
            {
                "case": "jjf_bill2_amounts",
                "data": await page.evaluate(
                    """() => ({
                      coPay: document.getElementById('coPay').textContent.trim(),
                      linePay: document.getElementById('billLinePay').textContent.trim(),
                      itemPrice: document.getElementById('billItemPrice').textContent.trim(),
                      payWay: document.getElementById('billPayWay').textContent.trim(),
                      cardsText: document.querySelector('#s6 .member-card .cards')
                        ? document.querySelector('#s6 .member-card .cards').innerText.replace(/\\s+/g,' ').trim()
                        : null,
                      opsBg: getComputedStyle(document.querySelector('#s6 .member-card .ops')).backgroundColor,
                    })"""
                ),
            }
        )

        # bill2 staff row: multi-role collapse?
        findings.append(
            {
                "case": "jjf_bill2_staff_collapse",
                "data": await page.evaluate(
                    "() => document.getElementById('billStaff').textContent.trim()"
                ),
            }
        )

        # learning toast timing: only on pick, not on enter bill2
        # pickCust from confirm without selecting member then back
        await page.evaluate(
            """() => {
              setSample('jjf', {silent:true});
              setStationDecision(stationComboKey(currentSample()), 'mapped');
              applyStationMode('mapped');
              editState.member = null;
              waterShow('confirm');
            }"""
        )
        await page.wait_for_timeout(200)
        await page.evaluate("waterShow('pickCust')")
        await page.wait_for_timeout(300)
        findings.append(
            {
                "case": "pick_cust_screen",
                "data": await page.evaluate(
                    "() => ({ on: document.getElementById('pickCust').classList.contains('on'), title: document.querySelector('#pickCust .title') && document.querySelector('#pickCust .title').textContent })"
                ),
            }
        )

        # switch sample mid-confirm: does station decision leak?
        await page.evaluate(
            """() => {
              setSample('jjf', {silent:true});
              setStationDecision(stationComboKey(currentSample()), 'mapped');
              setSample('gms', {silent:true});
              waterShow('confirm');
              return {
                gmsMode: editState.stationMode,
                gmsCombo: stationComboKey(currentSample()),
                jjfDecision: getStationDecision('设计师/助理/技师'),
                gmsDecision: getStationDecision(stationComboKey(currentSample())),
              };
            }"""
        )
        findings.append(
            {
                "case": "sample_switch_station",
                "data": await page.evaluate(
                    """() => ({
                      sample: editState.sampleId,
                      mode: editState.stationMode,
                      combo: stationComboKey(currentSample()),
                      gmsDec: getStationDecision(stationComboKey(currentSample())),
                    })"""
                ),
            }
        )

        # renderBill line vs payable divergence visibility
        findings.append(
            {
                "case": "prd_amount_rule_check",
                "data": {
                    "gms": {"orderAnchor": 30, "linePrice": 68, "note": "应付锚30 vs 行价68"},
                    "jjf": {"orderAnchor": None, "linePrice": 68, "note": "无合计则应付=行价"},
                },
            }
        )

        print(json.dumps(findings, ensure_ascii=False, indent=2))
        (OUT / "qa_reverse.json").write_text(
            json.dumps(findings, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
