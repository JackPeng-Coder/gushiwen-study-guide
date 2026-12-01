# -*- coding: utf-8 -*-
"""Normalize Traditional Chinese characters in work YAML to Simplified."""
import sys
from pathlib import Path

import opencc
import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "works"
CC = opencc.OpenCC("t2s")


def conv(s: str) -> str:
    return CC.convert(s) if isinstance(s, str) else s


def main() -> None:
    total_changes = 0
    for path in sorted(WORK.glob("*.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not data:
            continue
        changed = 0
        for key in ("intro",):
            if data.get(key):
                new = conv(data[key])
                if new != data[key]:
                    data[key] = new
                    changed += 1
        for pair in data.get("pairs", []):
            for key in ("orig", "trans"):
                if pair.get(key):
                    new = conv(pair[key])
                    if new != pair[key]:
                        pair[key] = new
                        changed += 1
        if changed:
            path.write_text(
                yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=10000),
                encoding="utf-8",
            )
            total_changes += changed
            print(f"{path.name}: {changed} field(s)")
    print("total fields changed:", total_changes)


if __name__ == "__main__":
    main()
