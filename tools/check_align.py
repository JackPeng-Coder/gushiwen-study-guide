# -*- coding: utf-8 -*-
"""Report paragraph-level sentence-count mismatches in the dataset drafts."""
import json
import re
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"


def load():
    recs = []
    for p in sorted(DATA.glob("*.json")):
        with p.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    recs.append(json.loads(line))
    return recs


def sents(text):
    text = re.sub(r"\s+", "", text or "")
    parts = re.split(r"(?<=[。！？])(?=[^”’」』）)])", text)
    return [x for x in (p.strip() for p in parts) if x]


def main():
    recs = load()
    catalog = yaml.safe_load((ROOT / "data" / "catalog.yml").read_text(encoding="utf-8"))
    for item in catalog:
        if item["genre"] in ("诗", "词", "曲"):
            continue
        rec = next(
            (
                r
                for r in recs
                if r.get("title") == item["title"]
                or item["title"] in (r.get("title") or "")
            ),
            None,
        )
        if not rec:
            continue
        oparas = [p for p in re.split(r"\n+", rec.get("content") or "") if p.strip()]
        tparas = [p for p in re.split(r"\n+", rec.get("translation") or "") if p.strip()]
        bad = []
        for i, op in enumerate(oparas):
            tp = tparas[i] if i < len(tparas) else ""
            a, b = len(sents(op)), len(sents(tp))
            if a != b:
                bad.append((i, a, b))
        if bad:
            print(f"{item['id']:<18} paragraphs {len(oparas):>2}  mismatches {bad}")


if __name__ == "__main__":
    main()
