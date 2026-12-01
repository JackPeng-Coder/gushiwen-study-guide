# -*- coding: utf-8 -*-
"""Look up works in the cloned gushiwen dataset."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"

_RECORDS = None


def load():
    global _RECORDS
    if _RECORDS is None:
        _RECORDS = []
        for path in sorted(DATA.glob("*.json")):
            with path.open(encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        _RECORDS.append(json.loads(line))
    return _RECORDS


def find(query: str, author: str | None = None):
    out = []
    for rec in load():
        title = rec.get("title", "")
        writer = rec.get("writer", "")
        if query in title and (author is None or author in writer):
            out.append(rec)
    return out


def show(rec):
    print("=" * 80)
    print("TITLE:", rec.get("title"), "|", rec.get("writer"), "|", rec.get("dynasty"), "| len", len(rec.get("content") or ""))
    print("--- CONTENT ---")
    print(rec.get("content") or "")
    print("--- TRANSLATION ---")
    print(rec.get("translation") or "")
    print("--- REMARK ---")
    print(rec.get("remark") or "")


if __name__ == "__main__":
    q = sys.argv[1]
    author = sys.argv[2] if len(sys.argv) > 2 else None
    hits = find(q, author)
    print("hits", len(hits))
    for rec in hits[: int(sys.argv[3]) if len(sys.argv) > 3 else 3]:
        show(rec)
