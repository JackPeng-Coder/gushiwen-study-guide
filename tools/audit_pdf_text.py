# -*- coding: utf-8 -*-
import re
import sys
import unicodedata

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
d = pymupdf.open("dist/book.pdf")
bad_punct = []
pua = []
for i, page in enumerate(d):
    text = page.get_text()
    for m in re.finditer(r"(?<=[\u4e00-\u9fff])[!?;:,](?=[\u4e00-\u9fff])", text):
        bad_punct.append((i + 1, text[max(0, m.start() - 12) : m.end() + 12]))
    for ch in text:
        o = ord(ch)
        if 0xE000 <= o <= 0xF8FF or 0x20000 <= o <= 0x2FFFF:
            pua.append((i + 1, hex(o), ch))
print("halfwidth punct", len(bad_punct))
for x in bad_punct[:20]:
    print(x)
print("PUA/ext", len(pua))
for x in pua[:20]:
    print(x)
for needle in ("[[", "待补", "undefined", "\ufffd"):
    pages = [i + 1 for i in range(d.page_count) if needle in d[i].get_text()]
    print(needle, pages[:10], len(pages))
