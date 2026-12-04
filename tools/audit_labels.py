# -*- coding: utf-8 -*-
import glob
import re
import sys

import yaml

sys.stdout.reconfigure(encoding="utf-8")
for path in sorted(glob.glob("data/works/*.yml")):
    data = yaml.safe_load(open(path, encoding="utf-8"))
    name = path.split("\\")[-1]
    for pair in data.get("pairs", []):
        for note in re.findall(r"\[\[(.+?)\]\]", pair["orig"]):
            if note.startswith("【句式】") and any(k in note for k in ("反问", "互文", "连词", "取消句子")):
                print("SENT", name, note[:100])
            if note.startswith("【通假】") and "一说" in note:
                print("TONG", name, note[:100])
