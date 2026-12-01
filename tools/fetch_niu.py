# -*- coding: utf-8 -*-
"""Fetch selected NiuTrans Classical-Modern parallel texts from GitHub raw."""
import sys
from pathlib import Path
from urllib.parse import quote

import requests

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_sources" / "niu"
BASE = "https://raw.githubusercontent.com/NiuTrans/Classical-Modern/main/"
HEADERS = {"User-Agent": "Mozilla/5.0"}

paths = [
    "双语数据/论语/先进篇",
    "双语数据/论语/季氏篇",
    "双语数据/孟子/梁惠王章句上/第一节",
    "双语数据/孟子/梁惠王章句上/第二节",
    "双语数据/孟子/梁惠王章句上/第三节",
    "双语数据/孟子/梁惠王章句上/第四节",
    "双语数据/孟子/梁惠王章句上/第五节",
    "双语数据/孟子/梁惠王章句上/第六节",
    "双语数据/孟子/梁惠王章句上/第七节",
    "双语数据/孟子/梁惠王章句上/第八节",
    "双语数据/孟子/公孙丑章句上/第一节",
    "双语数据/孟子/公孙丑章句上/第二节",
    "双语数据/孟子/公孙丑章句上/第三节",
    "双语数据/孟子/公孙丑章句上/第四节",
    "双语数据/孟子/公孙丑章句上/第五节",
    "双语数据/孟子/公孙丑章句上/第六节",
    "双语数据/孟子/公孙丑章句上/第七节",
    "双语数据/孟子/公孙丑章句上/第八节",
    "双语数据/孟子/公孙丑章句上/第九节",
    "双语数据/庄子/内篇/养生主",
    "双语数据/庄子/内篇/逍遥游",
    "双语数据/墨子/14章 兼爱(上)",
    "双语数据/墨子/15章 兼爱(中)",
    "双语数据/墨子/16章 兼爱(下)",
    "双语数据/礼记/礼运",
    "双语数据/礼记/大学",
    "双语数据/礼记/中庸",
    "双语数据/老子/道经/第八章",
    "双语数据/老子/道经/第十二章",
    "双语数据/老子/道经/第十五章",
    "双语数据/老子/道经/第二十二章",
    "双语数据/老子/道经/第二十四章",
    "双语数据/老子/道经/第二十七章",
    "双语数据/老子/道经/第三十三章",
    "双语数据/老子/德经/第八十一章",
    "双语数据/老子/道经/第十一章",
    "双语数据/老子/德经/第六十四章",
    "双语数据/左传/僖公/僖公三十年",
    "双语数据/汉书/传/贾谊传",
    "双语数据/汉书/传/司马迁传",
    "双语数据/汉书/传/李广苏建传",
    "双语数据/史记/七十列传/屈原贾生列传",
    "双语数据/史记/七十列传/李斯列传",
    "双语数据/史记/本纪/项羽本纪",
    "双语数据/荀子/劝学",
]


def main() -> None:
    for path in paths:
        for name in ("source.txt", "target.txt", "bitext.txt"):
            url = BASE + quote(f"{path}/{name}")
            dest = OUT / path.replace("双语数据/", "") / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists() and dest.stat().st_size > 0:
                continue
            try:
                r = requests.get(url, headers=HEADERS, timeout=60, verify=False)
                if r.status_code == 200:
                    dest.write_text(r.content.decode("utf-8", errors="replace"), encoding="utf-8")
                    print("OK", path, name, len(r.content))
                else:
                    print("MISS", r.status_code, path, name)
            except Exception as exc:  # noqa: BLE001
                print("ERR", path, name, type(exc).__name__, exc)


if __name__ == "__main__":
    main()
