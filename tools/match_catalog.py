# -*- coding: utf-8 -*-
"""Match catalog entries against the gushiwen dataset and print a coverage report."""
import json
import re
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"
CATALOG = ROOT / "data" / "catalog.yml"


def norm(s: str) -> str:
    s = re.sub(r"[《》〈〉（）()·・，,。！？；：、“”‘’\s]", "", s)
    s = re.sub(r"（.*?）", "", s)
    return s


def load_records():
    records = []
    for path in sorted(DATA.glob("*.json")):
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    records.append(json.loads(line))
    return records


def main() -> None:
    catalog = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    records = load_records()
    print("catalog entries:", len(catalog), "records:", len(records))
    for item in catalog:
        title = item["title"]
        core = re.sub(r"（.*?）", "", title)
        core = core.replace("并序", "").replace("（节选）", "").strip()
        key = norm(core)
        hits = []
        for rec in records:
            rt = norm(rec.get("title", ""))
            if key and (key in rt or rt in key):
                hits.append(rec)
        # prefer author match
        author = item.get("author", "")
        if author and not author.startswith("《"):
            same = [r for r in hits if author.split("·")[0] in (r.get("writer") or "")]
            if same:
                hits = same
        hits.sort(key=lambda r: (not bool(r.get("translation")), -len(r.get("content") or "")))
        top = hits[:2]
        desc = " | ".join(
            f"{r.get('title')}/{r.get('writer')}({len(r.get('content') or '')}字,译{len(r.get('translation') or '')})"
            for r in top
        )
        flag = "OK " if top and top[0].get("translation") else "MISS"
        print(f"{flag} {item['id']:<18} {title:<24} {desc}")


if __name__ == "__main__":
    main()
