# -*- coding: utf-8 -*-
"""Render an HTML file to PDF through Chromium + Paged.js."""
import asyncio
import sys
from pathlib import Path

import pymupdf
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "fonts" / "SourceHanSerifCN-Regular.otf"


def stamp_page_numbers(pdf_path: Path) -> None:
    doc = pymupdf.open(pdf_path)
    doc.set_metadata(
        {
            "title": "高中古诗文对照译注",
            "author": "JackPeng",
            "subject": "部编版高中语文全五册古诗文 + 新课标72篇，原文·译文·注释对照",
            "keywords": "高中语文,古诗文,文言文,72篇,高考,背诵,译文,注释",
            "creator": "Paged.js + Playwright + PyMuPDF",
            "producer": "gushiwen-study-guide",
        }
    )
    for i, page in enumerate(doc):
        if i == 0:
            continue
        # stamp the correct physical page number (CSS counters are unreliable
        # after Paged.js splits content across pages)
        rect = pymupdf.Rect(255, 800, 340, 820)
        page.insert_textbox(
            rect,
            str(i + 1),
            fontsize=8.5,
            fontname="helv",
            color=(0.12, 0.12, 0.12),
            align=1,
        )
    tmp = pdf_path.with_suffix(".tmp.pdf")
    doc.save(tmp, garbage=4, deflate=True, incremental=False)
    doc.close()
    tmp.replace(pdf_path)


async def main(src: str, out: str) -> None:
    src_path = (ROOT / src).resolve()
    out_path = (ROOT / out).resolve()
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page(viewport={"width": 1200, "height": 1600})
        await page.goto(src_path.as_uri(), wait_until="load")
        await page.wait_for_selector(".pagedjs_page", timeout=30000)
        # Paged.js paginates incrementally; wait until the chunker reports done.
        await page.wait_for_function(
            """() => window.PagedPolyfill
                && window.PagedPolyfill.chunker
                && window.PagedPolyfill.chunker.rendered === true""",
            timeout=180000,
        )
        await page.evaluate("() => document.fonts.ready")
        await page.wait_for_timeout(800)
        # Resolve TOC page numbers from the actual paginated DOM; Paged.js
        # target-counter is unreliable for split <article> targets.
        await page.evaluate(
            """() => {
                const map = {};
                document.querySelectorAll('[id]').forEach((el) => {
                    const pg = el.closest('.pagedjs_page');
                    if (pg && pg.dataset.pageNumber) map[el.id] = pg.dataset.pageNumber;
                });
                document.querySelectorAll('.toc .pg[data-href]').forEach((td) => {
                    const id = (td.getAttribute('data-href') || '').replace(/^#/, '');
                    if (map[id]) {
                        td.textContent = map[id];
                        td.classList.add('static');
                        td.removeAttribute('data-href');
                    }
                });
                document.querySelectorAll('.checklist a[href^="#"]').forEach((a) => {
                    const id = (a.getAttribute('href') || '').replace(/^#/, '');
                    if (map[id]) {
                        a.textContent = map[id];
                        a.classList.add('static');
                        a.removeAttribute('href');
                    }
                });
            }"""
        )
        pages = await page.locator(".pagedjs_page").count()
        print("pages:", pages)
        await page.pdf(
            path=str(out_path),
            prefer_css_page_size=True,
            print_background=False,
            outline=True,
            tagged=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        await browser.close()
    stamp_page_numbers(out_path)
    print("wrote", out_path, out_path.stat().st_size)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
