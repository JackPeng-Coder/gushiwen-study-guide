# -*- coding: utf-8 -*-
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")
p = Path("data/works/qihenggong.yml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
pairs = d["pairs"]
pairs[2]["trans"] = "我没有听说过。"
pairs[3]["trans"] = "（宣王说：）如果一定要说，那就说说王道吧？"
pairs[25]["trans"] = pairs[25]["trans"].replace(" 孟子说： 没关系。", "")
pairs[26]["trans"] = "孟子说：没关系。" + pairs[26]["trans"]
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=10000), encoding="utf-8")
print("patched")
