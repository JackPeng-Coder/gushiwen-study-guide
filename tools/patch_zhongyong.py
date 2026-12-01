# -*- coding: utf-8 -*-
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")
p = Path("data/works/zhongyong.yml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
for x in d["pairs"]:
    x["trans"] = x["trans"].replace("叫做 中 ；", "叫做“中”；").replace("就叫做 和 。", "就叫做“和”。")
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=10000), encoding="utf-8")
print("ok")
