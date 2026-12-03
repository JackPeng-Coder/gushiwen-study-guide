# -*- coding: utf-8 -*-
"""Fix the translation alignment in the second half of 氓."""
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

p = Path("data/works/meng.yml")
data = yaml.safe_load(p.read_text(encoding="utf-8"))
pairs = data["pairs"]

# 0-based indices 12..29 correspond to pairs 13..30
new_trans = {
    12: "哎呀，年轻的姑娘们！",
    13: "不要对男子过分迷恋。",
    14: "男子沉溺在爱情里，还可以脱身。",
    15: "女子沉溺在爱情里，就无法脱身了。",
    16: "桑树叶子落下了，枯黄憔悴随风飘落。",
    17: "自从我嫁到你家，多年过着贫苦生活。",
    18: "淇水波涛滚滚，水花打湿了车上的布幔。",
    19: "我做妻子没有差错，是你男子行为不专一。",
    20: "男子没有准则，三心二意、反复无常。",
    21: "多年来做你的妻子，家里的劳苦事没有一样不做。",
    22: "早起晚睡，没有一天不是这样。",
    23: "你的心愿已经满足，就渐渐对我凶暴起来。",
    24: "兄弟不了解我的处境，见了我都哈哈大笑。",
    25: "静下心来想想，只能独自伤心。",
    26: "当年说和你白头偕老，如今到老却让我怨恨。",
    27: "淇水再宽也有岸，沼泽再大也有边。",
    28: "回想少年时的欢乐，说说笑笑多么温和，誓言说得多么诚恳，没想到你会违背誓言。",
    29: "既然违背誓言不念旧情，那就算了吧！",
}
for idx, text in new_trans.items():
    pairs[idx]["trans"] = text

p.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=10000), encoding="utf-8")
print("fixed", len(new_trans), "translations")
