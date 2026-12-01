# -*- coding: utf-8 -*-
"""Index the cloned gushiwen dataset for quick title lookup."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"


def main() -> None:
    records = []
    for path in sorted(DATA.glob("*.json")):
        with path.open(encoding="utf-8") as fh:
            data = [json.loads(line) for line in fh if line.strip()]
        if isinstance(data, dict):
            data = data.get("data", [])
        records.extend(data)
    print("records", len(records))
    print("keys", sorted(records[0].keys()))
    print(json.dumps(records[0], ensure_ascii=False, indent=2)[:1200])
    titles = {}
    for rec in records:
        titles.setdefault(rec.get("title", ""), []).append(rec)
    print("unique titles", len(titles))
    for q in ["短歌行", "劝学", "烛之武退秦师", "鸿门宴", "苏武传", "滕王阁序", "逍遥游", "报任安书", "孔雀东南飞", "琵琶行", "赤壁赋", "兰亭集序"]:
        recs = titles.get(q, [])
        print(q, len(recs), [(r.get("writer"), r.get("dynasty"), len(r.get("content") or "")) for r in recs][:5])


if __name__ == "__main__":
    main()
