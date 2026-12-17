# -*- coding: utf-8 -*-
"""Verify bill2 layout after CSS fix; shoot jjf + gms."""
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parent / "_figma_shots"
URL = "http://127.0.0.1:8768/水单扫描开单-方案原型.html"


async def prep_bill(page, sample: str) -> None:
    await page.evaluate(
        f"""() => {{
          setSample('{sample}', {{silent:true}});
          const combo = stationComboKey(currentSample());
          setStationDecision(combo, 'mapped');
          applyStationMode('mapped');
          editState.member = {{id:'m1', name:'陈女士', card:'25', phone:'', vip:true}};
          editState.pay = 'card';
          if (editState.roles && editState.roles[0]) {{
            editState.roles[0].staffName = '林屿森';
            editState.roles[0].staffId = 'st1';
          }}
          if (editState.roles && editState.roles[1]) {{
            editState.roles[1].staffName = '何苏叶';
            editState.roles[1].staffId = 'st2';
          }}
          renderConfirm();
          renderBill();
          waterShow('bill2');
        }}"""
    )
    await page.wait_for_timeout(700)


async def dump_styles(page) -> dict:
    return await page.evaluate(
        """() => {
          const pick = (sel) => {
            const el = document.querySelector(sel);
            if (!el) return null;
            const s = getComputedStyle(el);
            return {
              text: (el.textContent||'').trim().slice(0,80),
              fontSize: s.fontSize,
              padding: s.padding,
              margin: s.margin,
              display: s.display,
              width: s.width,
            };
          };
          return {
            payRow: pick('#s6 .pay-row'),
            remark: pick('#s6 .remark-card'),
            staff: pick('#billStaff'),
            pay: pick('#billPayWay'),
            item: pick('#billItemName'),
            price: pick('#billItemPrice'),
          };
        }"""
    )


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
        await page.goto(URL, wait_until="networkidle")
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="networkidle")
        await page.wait_for_timeout(400)

        for sample in ("jjf", "gms"):
            await prep_bill(page, sample)
            path = OUT / f"bill2_{sample}_check.png"
            await page.locator("#phone").screenshot(path=str(path))
            info = await dump_styles(page)
            print(sample, path.name, json.dumps(info, ensure_ascii=False))

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
