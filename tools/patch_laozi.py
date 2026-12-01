# -*- coding: utf-8 -*-
"""Patch a few machine-translated Laozi lines."""
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "works"

REPL = {
    "处众人之所恶，故几于道。": "处在众人所厌恶的低洼之处，所以最接近于道。",
    "知人者智，自知者明。胜人者有力，自胜者强。": "了解别人的人有智慧，了解自己的人明智；战胜别人的人有力量，战胜自己的人刚强。",
    "知者不博，博者不知。": "真正有智慧的人不卖弄广博，卖弄广博的人不是真有智慧。",
    "保此道者，不欲盈。": "保持这种道的人，不追求盈满。",
    "夫唯不盈，故能蔽而新成。": "正因为不追求盈满，所以能去旧更新。",
}

for name in ["laozibazhang"]:
    path = WORK / f"{name}.yml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    for pair in data["pairs"]:
        orig = pair["orig"]
        for key, trans in REPL.items():
            if orig.strip() == key:
                pair["trans"] = trans
                print("patched", orig)
    path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=10000),
        encoding="utf-8",
    )
