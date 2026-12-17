# -*- coding: utf-8 -*-
"""Capture #phone screenshots for Figma flow wall (jjf + gms)."""
from __future__ import annotations

import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parent / "_figma_shots"
URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"


async def shot(page, name: str) -> Path:
    phone = page.locator("#phone")
    path = OUT / f"{name}.png"
    await phone.screenshot(path=str(path))
    print("wrote", path.name, path.stat().st_size)
    return path


async def capture_sample(page, sample: str, prefix: str) -> None:
    await page.evaluate(f"setSample('{sample}', {{silent:true}})")
    await page.wait_for_timeout(200)

    # shared shell for jjf only (home/cam/unknown/verify) — gms focuses on sample-specific
    if sample == "jjf":
        await page.evaluate("waterShow('home')")
        await page.wait_for_timeout(350)
        await shot(page, f"{prefix}01_home")

        await page.evaluate("waterShow('cam'); setDetect('water', {skipAuto:true})")
        await page.wait_for_timeout(350)
        await shot(page, f"{prefix}02_cam")

        await page.evaluate("waterShow('unknown')")
        await page.wait_for_timeout(350)
        await shot(page, f"{prefix}03_unknown")

        await page.evaluate("waterShow('verify')")
        await page.wait_for_timeout(350)
        await shot(page, f"{prefix}04_verify")

    await page.evaluate("waterShow('cam'); setDetect('water', {skipAuto:true})")
    await page.wait_for_timeout(300)
    await shot(page, f"{prefix}02_cam")

    await page.evaluate("waterShow('recog')")
    await page.wait_for_timeout(250)
    await shot(page, f"{prefix}05_recog")

    await page.evaluate(
        """() => {
          const s = currentSample();
          const k = stationComboKey(s);
          setStationDecision(k, 'mapped');
          applyStationMode('mapped');
          waterShow('confirm');
        }"""
    )
    await page.wait_for_timeout(450)
    await shot(page, f"{prefix}06_confirm")

    await page.evaluate(
        """() => {
          const s = currentSample();
          const k = stationComboKey(s);
          try { localStorage.removeItem('waterStationMap:' + k); } catch(e) {}
          editState.stationMode = null;
          waterShow('confirm');
          showStationDlgIfNeeded();
        }"""
    )
    await page.wait_for_timeout(350)
    await shot(page, f"{prefix}07_station_dlg")
    await page.evaluate("document.getElementById('stationDlg').classList.remove('on')")

    await page.evaluate("waterShow('pickCust')")
    await page.wait_for_timeout(450)
    await shot(page, f"{prefix}08_pick_cust")

    await page.evaluate(
        """() => {
          waterShow('confirm');
          openLiveStaff(0);
        }"""
    )
    await page.wait_for_timeout(350)
    await shot(page, f"{prefix}09_staff_sheet")
    await page.evaluate("closeSheets()")

    await page.evaluate(
        """() => {
          if (editState) {
            editState.member = {id:'m1', name:'陈女士', card:'25', phone:'', vip:true};
            editState.pay = 'card';
          }
          renderConfirm();
          openLivePay();
        }"""
    )
    await page.wait_for_timeout(350)
    await shot(page, f"{prefix}10_pay_sheet")
    await page.evaluate("closeSheets()")

    await page.evaluate(
        """() => {
          if (editState && editState.roles && editState.roles[0]) {
            editState.roles[0].staffName = '林屿森';
            editState.roles[0].staffId = 'st1';
          }
          if (editState && editState.roles && editState.roles[1]) {
            editState.roles[1].staffName = '何苏叶';
            editState.roles[1].staffId = 'st2';
          }
          renderConfirm();
          renderBill();
          waterShow('bill2');
        }"""
    )
    await page.wait_for_timeout(500)
    await shot(page, f"{prefix}11_bill2")


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
        await page.goto(URL, wait_until="networkidle")
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="networkidle")
        await page.wait_for_timeout(500)

        await capture_sample(page, "jjf", "jjf_")
        await page.evaluate("localStorage.clear(); closeSheets && closeSheets()")
        await capture_sample(page, "gms", "gms_")

        await browser.close()
    print("done", OUT)


if __name__ == "__main__":
    asyncio.run(main())
