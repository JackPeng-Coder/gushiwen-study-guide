# -*- coding: utf-8 -*-
"""Global punctuation/character cleanup for work YAML."""
import re
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "works"

PUNCT = "。！？；：，、"


def clean(text: str) -> str:
    if not isinstance(text, str):
        return text
    text = text.replace("衹", "只").replace("彊", "强")
    text = re.sub(r"([%s])\s+" % PUNCT, r"\1", text)
    text = re.sub(r"\s+([%s])" % PUNCT, r"\1", text)
    # half-width sentence punctuation between Chinese characters
    text = re.sub(r"(?<=[\u4e00-\u9fff”’])\!(?=[\u4e00-\u9fff“”‘’])", "！", text)
    text = re.sub(r"(?<=[\u4e00-\u9fff”’])\?(?=[\u4e00-\u9fff“”‘’])", "？", text)
    text = re.sub(r"(?<=[\u4e00-\u9fff”’])\;(?=[\u4e00-\u9fff“”‘’])", "；", text)
    return text


def main() -> None:
    changed = 0
    for path in sorted(WORK.glob("*.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        dirty = False
        for pair in data.get("pairs", []):
            for key in ("orig", "trans"):
                if pair.get(key):
                    new = clean(pair[key])
                    if new != pair[key]:
                        pair[key] = new
                        dirty = True
        if data.get("intro"):
            new = clean(data["intro"])
            if new != data["intro"]:
                data["intro"] = new
                dirty = True
        if dirty:
            path.write_text(
                yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=10000),
                encoding="utf-8",
            )
            changed += 1
            print("cleaned", path.name)
    print("changed", changed)


if __name__ == "__main__":
    main()
