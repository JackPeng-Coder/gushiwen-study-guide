# -*- coding: utf-8 -*-
import collections
import glob
import re
import sys

import yaml

sys.stdout.reconfigure(encoding="utf-8")

cats = collections.Counter()
examples = {}
for path in glob.glob("data/works/*.yml"):
    data = yaml.safe_load(open(path, encoding="utf-8"))
    for pair in data.get("pairs", []):
        for note in re.findall(r"\[\[(.+?)\]\]", pair.get("orig", "")):
            text = note
            if re.search(r"通[“\"]|同[“\"]|通假|通：|同：", text):
                cat = "通假"
            elif "古今异义" in text:
                cat = "古今异义"
            elif re.search(r"名词作|形容词作|意动|使动|活用|作动词|作状语", text):
                cat = "词类活用"
            elif re.search(r"宾语前置|状语后置|定语后置|被动|判断句|省略句|固定句式|倒装", text):
                cat = "特殊句式"
            elif re.search(r"典故|语出|出自|化用", text):
                cat = "典故"
            elif re.search(r"古代|唐代|宋代|官职|科举|礼制|地名|年号|人名", text):
                cat = "文化常识"
            else:
                cat = "重点词"
            cats[cat] += 1
            examples.setdefault(cat, text)

print(cats)
for cat, text in examples.items():
    print(cat, text[:100])
