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
FONT_NUM = ROOT / "assets" / "fonts" / "DejaVuSans-Digits.ttf"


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
    num_font = pymupdf.Font(fontfile=str(FONT_NUM))
    for i, page in enumerate(doc):
        if i == 0:
            continue
        # stamp the correct physical page number (CSS counters are unreliable
        # after Paged.js splits content across pages)
        label = str(i + 1)
        width = num_font.text_length(label, fontsize=8.5)
        page.insert_font(fontname="DejaVuSansDigits", fontfile=str(FONT_NUM))
        page.insert_text(
            (297.5 - width / 2, 808),
            label,
            fontsize=8.5,
            fontname="DejaVuSansDigits",
            fontfile=str(FONT_NUM),
            color=(0.12, 0.12, 0.12),
        )
    # Normalize every page (including the cover) to exact A4; Chromium/Paged.js
    # rounds the 210mm width down by ~0.1mm.
    for page in doc:
        page.set_mediabox(pymupdf.Rect(0, 0, 595.276, 841.89))
    toc = doc.get_toc(simple=True)
    toc.insert(1, [1, "目录", 4])
    doc.set_toc(toc)
    tmp = pdf_path.with_suffix(".tmp.pdf")
    doc.save(tmp, garbage=4, deflate=True, incremental=False)
    doc.close()

    # A second pass catches rare pages whose resource dictionary did not accept
    # the newly embedded page-number font during the first save.
    doc = pymupdf.open(tmp)
    for i, page in enumerate(doc):
        if i == 0:
            continue
        label = str(i + 1)
        page.insert_font(fontname="DejaVuSansDigits", fontfile=str(FONT_NUM))
        nums = [w[4] for w in page.get_text("words") if w[1] > 790]
        if label in nums:
            continue
        width = num_font.text_length(label, fontsize=8.5)
        page.insert_text(
            (297.5 - width / 2, 808),
            label,
            fontsize=8.5,
            fontname="DejaVuSansDigits",
            fontfile=str(FONT_NUM),
            color=(0.12, 0.12, 0.12),
        )
    tmp2 = pdf_path.with_suffix(".tmp2.pdf")
    doc.save(tmp2, garbage=4, deflate=True, incremental=False)
    doc.close()
    tmp2.replace(pdf_path)
    tmp.unlink(missing_ok=True)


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
                // Per-page running header: the piece/section that starts the
                // page, or the previous piece on continuation pages. A new
                // section heading near the bottom of a page must not steal the
                // header from the content above it.
                let last = '';
                document.querySelectorAll('.pagedjs_page').forEach((pg) => {
                    let title = '';
                    if (pg.querySelector('.cover') || pg.querySelector('.colophon')) {
                        title = '';
                    } else if (pg.querySelector('.toc-page')) {
                        title = pg.querySelector('.toc-page .front-title') ? '' : '目　录';
                    } else {
                        const pageRect = pg.getBoundingClientRect();
                        const markers = [];
                        pg.querySelectorAll('.piece-head h2, .part-recap h2, .appendix h1').forEach((el) => {
                            const r = el.getBoundingClientRect();
                            if (r.height <= 0) return;
                            let kind = 'piece';
                            let text = (el.textContent || '').trim();
                            if (el.matches('.part-recap h2')) kind = 'recap';
                            if (el.matches('.appendix h1')) {
                                kind = 'appendix';
                                text = '附　录';
                            }
                            markers.push({ y: r.top - pageRect.top, kind, text });
                        });
                        markers.sort((a, b) => a.y - b.y);
                        const firstMarker = markers[0];
                        const firstPair = pg.querySelector('.pair');
                        let pairTitle = '';
                        let pairY = Infinity;
                        if (firstPair) {
                            const piece = firstPair.closest('.piece[data-title]');
                            if (piece) {
                                pairTitle = piece.getAttribute('data-title') || '';
                                pairY = firstPair.getBoundingClientRect().top - pageRect.top;
                            }
                        }
                        if (pairTitle && (!firstMarker || pairY <= firstMarker.y)) {
                            title = pairTitle;
                        } else if (firstMarker) {
                            title = firstMarker.text;
                        } else {
                            title = last;
                        }
                        if (title) last = title;
                    }
                    const m = pg.querySelector('.pagedjs_margin-top-right .pagedjs_margin-content');
                    if (m) m.textContent = title;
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
