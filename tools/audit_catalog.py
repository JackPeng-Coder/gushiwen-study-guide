# -*- coding: utf-8 -*-
"""Audit the catalog against the textbook list and the 72 required pieces."""
import re
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
CATALOG = yaml.safe_load((ROOT / "data" / "catalog.yml").read_text(encoding="utf-8"))

TEXTBOOK = {
    "必修上册": [
        "芣苢", "插秧歌", "短歌行", "归园田居（其一）", "梦游天姥吟留别", "登高",
        "琵琶行并序", "念奴娇·赤壁怀古", "永遇乐·京口北固亭怀古", "声声慢（寻寻觅觅）",
        "劝学", "师说", "赤壁赋", "登泰山记", "静女", "涉江采芙蓉",
        "虞美人（春花秋月何时了）", "鹊桥仙（纤云弄巧）",
    ],
    "必修下册": [
        "子路、曾皙、冉有、公西华侍坐", "齐桓晋文之事", "庖丁解牛", "烛之武退秦师",
        "鸿门宴", "窦娥冤（节选）", "谏逐客书", "与妻书", "促织", "谏太宗十思疏",
        "答司马谏议书", "阿房宫赋", "六国论", "登岳阳楼", "桂枝香·金陵怀古",
        "念奴娇·过洞庭", "游园（【皂罗袍】）",
    ],
    "选择性必修上册": [
        "《论语》十二章", "大学之道", "人皆有不忍人之心", "《老子》四章",
        "五石之瓠", "兼爱", "无衣", "春江花月夜", "将进酒",
        "江城子·乙卯正月二十日夜记梦",
    ],
    "选择性必修中册": [
        "屈原列传", "苏武传", "过秦论", "五代史伶官传序", "燕歌行并序",
        "李凭箜篌引", "锦瑟", "书愤",
    ],
    "选择性必修下册": [
        "氓", "离骚（节选）", "孔雀东南飞并序", "蜀道难", "蜀相", "望海潮（东南形胜）",
        "扬州慢（淮左名都）", "陈情表", "项脊轩志", "兰亭集序", "归去来兮辞并序",
        "种树郭橐驼传", "石钟山记", "拟行路难（其四）", "客至", "登快阁",
        "临安春雨初霁",
    ],
}

REQUIRED_72 = {
    "文言文32": [
        "《论语》十二章", "劝学", "屈原列传", "谏太宗十思疏", "师说", "阿房宫赋",
        "六国论", "答司马谏议书", "赤壁赋", "项脊轩志",
        "子路、曾皙、冉有、公西华侍坐", "报任安书", "过秦论", "礼运", "陈情表",
        "归去来兮辞", "种树郭橐驼传", "五代史伶官传序", "石钟山记", "登泰山记",
        "《老子》八章", "季氏将伐颛臾", "大学", "中庸", "《孟子》一则", "逍遥游",
        "谏逐客书", "兰亭集序", "滕王阁序", "黄冈竹楼记", "上枢密韩太尉书",
        "古代文论选段",
    ],
    "诗词曲40": [
        "静女", "无衣", "离骚", "涉江采芙蓉", "短歌行", "归园田居（其一）",
        "拟行路难（其四）", "春江花月夜", "山居秋暝", "蜀道难", "梦游天姥吟留别",
        "将进酒", "燕歌行", "蜀相", "客至", "登高", "登岳阳楼", "琵琶行",
        "李凭箜篌引", "菩萨蛮（小山重叠金明灭）", "锦瑟", "虞美人",
        "望海潮（东南形胜）", "桂枝香·金陵怀古", "江城子·乙卯正月二十日夜记梦",
        "念奴娇·赤壁怀古", "登快阁", "鹊桥仙（纤云弄巧）", "苏幕遮（燎沉香）",
        "声声慢（寻寻觅觅）", "书愤", "临安春雨初霁", "念奴娇·过洞庭",
        "永遇乐·京口北固亭怀古", "菩萨蛮·书江西造口壁", "青玉案·元夕",
        "贺新郎（国脉微如缕）", "扬州慢（淮左名都）", "长亭送别（【正宫】【端正好】）",
        "朝天子·咏喇叭",
    ],
}


def norm(s: str) -> str:
    s = re.sub(r"[《》（）()·、，,。！？；：\s“”‘’\[\]【】]", "", s)
    s = s.replace("并序", "").replace("节选", "")
    s = s.replace("其一", "").replace("其四", "")
    return s


def find(title: str):
    target = norm(title)
    hits = []
    for item in CATALOG:
        c = norm(item["title"])
        if target in c or c in target:
            hits.append(item)
    return hits


def main() -> None:
    print("catalog:", len(CATALOG))
    total = 0
    for volume, titles in TEXTBOOK.items():
        print(f"\n## {volume} ({len(titles)})")
        total += len(titles)
        for title in titles:
            hits = find(title)
            if not hits:
                print("  MISSING", title)
            else:
                print("  OK", title, "->", hits[0]["id"])

    print("\n## 72 required")
    for group, titles in REQUIRED_72.items():
        print(f"### {group} ({len(titles)})")
        for title in titles:
            hits = find(title)
            if not hits:
                print("  MISSING", title)
            else:
                print("  OK", title, "->", hits[0]["id"])

    print("\ntextbook total:", total)
    print("required total:", sum(len(v) for v in REQUIRED_72.values()))
    print("catalog total:", len(CATALOG))
    print("extra catalog entries:", [x["title"] for x in CATALOG if not any(norm(x["title"]) in norm(t) or norm(t) in norm(x["title"]) for v in TEXTBOOK.values() for t in v) and not any(norm(x["title"]) in norm(t) or norm(t) in norm(x["title"]) for v in REQUIRED_72.values() for t in v)])


if __name__ == "__main__":
    main()
