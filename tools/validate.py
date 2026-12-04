# -*- coding: utf-8 -*-
"""Validate all work YAML files and the rendered PDF."""
import re
import sys
from pathlib import Path

import pymupdf
import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    catalog = yaml.safe_load((ROOT / "data" / "catalog.yml").read_text(encoding="utf-8"))
    problems = []
    total = 0
    for item in catalog:
        path = ROOT / "data" / "works" / f"{item['id']}.yml"
        if not path.exists():
            problems.append(f"missing file: {item['id']}")
            continue
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        pairs = data.get("pairs") or []
        total += len(pairs)
        if not pairs:
            problems.append(f"no pairs: {item['id']}")
        for n, pair in enumerate(pairs, 1):
            orig = pair.get("orig", "")
            trans = pair.get("trans", "")
            if not orig.strip():
                problems.append(f"{item['id']} #{n}: empty orig")
            if not trans.strip():
                problems.append(f"{item['id']} #{n}: empty trans")
            if orig.count("[[") != orig.count("]]"):
                problems.append(f"{item['id']} #{n}: unbalanced note markers")
            if "[[" in trans or "]]" in trans:
                problems.append(f"{item['id']} #{n}: note marker in trans")
        if not data.get("intro"):
            problems.append(f"no intro: {item['id']}")

    print(f"works: {len(catalog)}, pairs: {total}, problems: {len(problems)}")
    for p in problems[:80]:
        print(" -", p)

    pdf = pymupdf.open(ROOT / "dist" / "book.pdf")
    full = "\n".join(page.get_text() for page in pdf)
    flat = re.sub(r"\s+", "", full).replace("（", "").replace("）", "")
    print("pdf pages:", pdf.page_count, "chars:", len(full))
    print("stray note markers:", full.count("[["), full.count("]]"))
    print("empty translations visible:", full.count("译 \n"))
    for item in catalog:
        title_key = re.sub(r"\s+", "", item["title"].replace("（", "").replace("）", ""))[:6]
        if title_key not in flat:
            print("title not found in PDF:", item["id"], item["title"])


if __name__ == "__main__":
    main()
