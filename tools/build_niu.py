# -*- coding: utf-8 -*-
"""Build aligned YAML drafts from the NiuTrans Classical-Modern corpus."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
NIU = ROOT / "_sources" / "niu"
OUT = ROOT / "data" / "works"

# id: list of (relative path, start marker or None, end marker or None)
WORKS: dict[str, list[tuple[str, str | None, str | None]]] = {
    "zilu": [("论语/先进篇", "子路、曾", "吾与点也")],
    "jishi": [("论语/季氏篇", "季氏将伐颛臾", "萧墙之内也")],
    "qihenggong": [("孟子/梁惠王章句上/第七节", None, None)],
    "renji": [("孟子/公孙丑章句上/第六节", None, None)],
    "mengziyize": [("孟子/公孙丑章句上/第二节", "敢问夫子恶乎长", "则不能也")],
    "paodingjieniu": [("庄子/内篇/养生主", "庖丁为文惠君解牛", "得养生焉")],
    "wushizhihu": [("庄子/内篇/逍遥游", "惠子谓庄子曰", "则夫子犹有蓬之心也夫")],
    "jianai": [("墨子/15章 兼爱(中)", "子墨子言曰： 仁人之所以为事者", "是以仁者誉之")],
    "liyun": [("礼记/礼运", "大道之行也", "是谓大同")],
    "daxue": [("礼记/大学", "大学之道", "未之有也")],
    "daxue_bu": [("礼记/大学", "古之欲明明德于天下者", "壹是皆以修身为本")],
    "zhongyong": [
        ("礼记/中庸", "喜怒哀乐之未发", "万物育焉"),
        ("礼记/中庸", "博学之", "己千之"),
    ],
    "laozisizhang": [
        ("老子/道经/第十一章", None, None),
        ("老子/道经/第二十四章", None, None),
        ("老子/道经/第三十三章", None, None),
        ("老子/德经/第六十四章", None, None),
    ],
    "laozibazhang": [
        ("老子/道经/第八章", None, None),
        ("老子/道经/第十二章", None, None),
        ("老子/道经/第十五章", None, None),
        ("老子/道经/第二十二章", None, None),
        ("老子/道经/第二十四章", None, None),
        ("老子/道经/第二十七章", None, None),
        ("老子/道经/第三十三章", None, None),
        ("老子/德经/第八十一章", None, None),
    ],
    "suwuzhuan": [("汉书/传/李广苏建传", "武字子卿", "须发尽白")],
    "baorenanshu": [("汉书/传/司马迁传", "古者富贵而名摩灭", "难为俗人言也")],
    "quyuanliezhuan": [("史记/七十列传/屈原贾生列传", "屈原者，名平", "虽与日月争光可也")],
    "jianzhukeshu": [("史记/七十列传/李斯列传", "臣闻吏议逐客", "赍盗粮")],
    "zhuzhiwu": [("左传/僖公/僖公三十年", "晋侯、秦伯围郑", "亦去之")],
}


def parse_bitext(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    pairs = []
    for block in re.split(r"\n\s*\n", text):
        o = t = None
        for line in block.splitlines():
            if line.startswith("古文："):
                o = line[3:].strip()
            elif line.startswith("现代文："):
                t = line[4:].strip()
        if o and t:
            pairs.append((o, t))
    return pairs


def find_index(pairs, marker: str, start: int = 0) -> int:
    for i in range(start, len(pairs)):
        if marker in pairs[i][0]:
            return i
    return -1


def slice_pairs(pairs, start_marker, end_marker):
    lo = 0
    hi = len(pairs)
    if start_marker:
        idx = find_index(pairs, start_marker)
        if idx < 0:
            print("  WARN start not found:", start_marker)
        else:
            lo = idx
    if end_marker:
        idx = find_index(pairs, end_marker, lo)
        if idx < 0:
            print("  WARN end not found:", end_marker)
        else:
            hi = idx + 1
    return pairs[lo:hi]


def yaml_quote(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def main() -> None:
    for work_id, specs in WORKS.items():
        dest = OUT / f"{work_id}.yml"
        if dest.exists():
            print("SKIP", work_id)
            continue
        all_pairs = []
        for rel, start, end in specs:
            path = NIU / rel / "bitext.txt"
            if not path.exists():
                print("MISS FILE", work_id, path)
                continue
            pairs = parse_bitext(path)
            sliced = slice_pairs(pairs, start, end)
            print("  ", rel, "pairs", len(pairs), "sliced", len(sliced))
            all_pairs.extend(sliced)
        if not all_pairs:
            print("MISS", work_id)
            continue
        lines = ["intro: \"\"", "pairs:"]
        for o, t in all_pairs:
            lines.append(f"  - orig: {yaml_quote(o)}")
            lines.append(f"    trans: {yaml_quote(t)}")
        dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("OK", work_id, len(all_pairs))


if __name__ == "__main__":
    main()
