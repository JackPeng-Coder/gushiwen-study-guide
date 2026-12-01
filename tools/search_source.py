# -*- coding: utf-8 -*-
"""Search the gushiwen dataset by keyword and optional author."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"


def load():
    records = []
    for path in sorted(DATA.glob("*.json")):
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    records.append(json.loads(line))
    return records


def main() -> None:
    records = load()
    for query in sys.argv[1:]:
        author = None
        if "|" in query:
            query, author = query.split("|", 1)
        hits = []
        for rec in records:
            if query in (rec.get("title") or "") and (author is None or author in (rec.get("writer") or "")):
                hits.append(rec)
        hits.sort(key=lambda r: (not bool(r.get("translation")), -len(r.get("content") or "")))
        print("#", query, author, "hits", len(hits))
        for rec in hits[:8]:
            print(
                f"  {rec.get('title')} / {rec.get('writer')} / {rec.get('dynasty')} "
                f"({len(rec.get('content') or '')}字, 译{len(rec.get('translation') or '')})"
            )


if __name__ == "__main__":
    main()
