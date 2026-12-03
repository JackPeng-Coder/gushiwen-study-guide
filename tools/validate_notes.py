# -*- coding: utf-8 -*-
"""Audit note coverage and labels after the exam-note pass."""
import collections
import glob
import re
import sys

import yaml

sys.stdout.reconfigure(encoding="utf-8")

CATS = ["通假", "古今异义", "活用", "句式", "典故", "常识", "重点", "默写"]
counts = collections.Counter()
missing = []
short = []
long = []
for path in sorted(glob.glob("data/works/*.yml")):
    data = yaml.safe_load(open(path, encoding="utf-8"))
    notes = []
    for pair in data.get("pairs", []):
        notes.extend(re.findall(r"\[\[(.+?)\]\]", pair.get("orig", "")))
    labels = [n[1 : n.find("】")] if n.startswith("【") and "】" in n else "" for n in notes]
    for label in labels:
        counts[label] += 1
    if len(notes) < 8:
        short.append((path, len(notes)))
    for note in notes:
        if len(note) > 120:
            long.append((path, len(note)))
    for label in labels:
        if label not in CATS:
            missing.append((path, label))
print("label counts:", dict(counts))
print("works with <8 notes:", short)
print("notes >120 chars:", long[:30])
print("invalid labels:", missing[:20])
