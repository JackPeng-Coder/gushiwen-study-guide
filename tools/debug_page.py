# -*- coding: utf-8 -*-
"""Open the built HTML in Chromium and print console/page errors."""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent


async def main(src: str) -> None:
    path = (ROOT / src).resolve()
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page()
        page.on("console", lambda msg: print("CONSOLE", msg.type, msg.text))
        page.on("pageerror", lambda exc: print("PAGEERROR", exc))
        await page.goto(path.as_uri(), wait_until="load")
        await page.wait_for_timeout(8000)
        print("pages", await page.locator(".pagedjs_page").count())
        print("body", (await page.locator("body").inner_text())[:500])
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
