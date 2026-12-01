# -*- coding: utf-8 -*-
"""Clean nested/broken [[...]] note markers in work YAML files."""
import re
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "works"


def strip_nested(note: str) -> str:
    # Remove complete nested notes (including their content), then stray markers.
    prev = None
    while prev != note:
        prev = note
        note = re.sub(r"\[\[[^\[\]]*\]\]", "", note)
    return note.replace("[[", "").replace("]]", "").strip()


def clean_notes(text: str) -> str:
    out = []
    i = 0
    while i < len(text):
        if text.startswith("[[", i):
            depth = 1
            j = i + 2
            while j < len(text) and depth:
                if text.startswith("[[", j):
                    depth += 1
                    j += 2
                elif text.startswith("]]", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            if depth:
                out.append(strip_nested(text[i:]))
                break
            note = strip_nested(text[i + 2 : j - 2])
            out.append(f"[[{note}]]")
            i = j
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def main() -> None:
    changed = 0
    for path in sorted(WORK.glob("*.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not data or "pairs" not in data:
            continue
        dirty = False
        for pair in data["pairs"]:
            orig = pair.get("orig", "")
            new = clean_notes(orig)
            if new != orig:
                pair["orig"] = new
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
