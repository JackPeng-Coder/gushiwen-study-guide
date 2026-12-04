# -*- coding: utf-8 -*-
import sys

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
d = pymupdf.open("dist/book.pdf")
book = {title: page for level, title, page in d.get_toc() if level == 2}
bad = []
rows = 0
for pno in (121, 122, 123):
    words = [w for w in d[pno].get_text("words") if w[0] > 35 and w[1] > 60]
    # group by vertical position
    groups = []
    for w in sorted(words, key=lambda w: (round(w[1], 0), w[0])):
        if groups and abs(groups[-1][0] - w[1]) < 3:
            groups[-1][1].append(w)
        else:
            groups.append([w[1], [w]])
    for y, ws in groups:
        ws.sort(key=lambda w: w[0])
        vals = [w[4] for w in ws]
        if not vals or not vals[0] == "□":
            continue
        page_token = vals[-1]
        if not page_token.isdigit():
            continue
        title = "".join(vals[1:-3])
        pg = int(page_token)
        rows += 1
        if title in book and book[title] != pg:
            bad.append((pno + 1, title, pg, book[title]))
print("rows", rows, "bad", len(bad))
for b in bad:
    print(b)
