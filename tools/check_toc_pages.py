# -*- coding: utf-8 -*-
import sys

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
d = pymupdf.open("dist/book.pdf")
toc_entries = {}
for pno in (3, 4, 5):
    lines = [x.strip() for x in d[pno].get_text().split("\n") if x.strip()]
    for i, line in enumerate(lines):
        if line.isdigit() and i > 0:
            title = lines[i - 1].lstrip("◆").strip()
            toc_entries[title] = int(line)
bookmarks = {title: page for level, title, page in d.get_toc() if level == 2}
mismatch = []
for title, page in bookmarks.items():
    if title in toc_entries and toc_entries[title] != page:
        mismatch.append((title, toc_entries[title], page))
print("toc entries", len(toc_entries), "bookmarks", len(bookmarks), "mismatch", len(mismatch))
for m in mismatch:
    print(m)
