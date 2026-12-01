# -*- coding: utf-8 -*-
"""Prototype a monotonic sentence aligner using character-overlap similarity."""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"

STOP = set("之其而也以于为与所者不乃则焉矣乎哉曰也其此是故且若夫盖惟唯于与则乃即而之其以于为所者不乃则焉矣乎哉")
PUNCT = re.compile(r"[，。！？；：、“”‘’（）《》〈〉·\s]")


def sents(text):
    text = PUNCT.sub("", text or "")
    parts = re.split(r"(?<=[。！？])", text)  # not used after punct removal
    return [p for p in parts if p]


def split_sents(text):
    text = re.sub(r"\s+", "", text or "")
    parts = re.split(r"(?<=[。！？])(?=[^”’」』）)])", text)
    return [p for p in (x.strip() for x in parts) if p]


def keychars(s):
    return {c for c in s if c not in STOP and c not in "，。！？；：、“”‘’（）《》〈〉·"}


def sim(a, b):
    ka, kb = keychars(a), keychars(b)
    if not ka or not kb:
        return 0.0
    jac = len(ka & kb) / len(ka | kb)
    # length ratio penalty
    ratio = min(len(a), len(b)) / max(len(a), len(b))
    return 0.6 * jac + 0.4 * ratio


def align(o, t):
    n, m = len(o), len(t)
    INF = 1e9
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i][j] >= INF:
                continue
            for di, dj in ((1, 1), (2, 1), (1, 2), (3, 1), (1, 3)):
                ni, nj = i + di, j + dj
                if ni > n or nj > m:
                    continue
                oo = "".join(o[i:ni])
                tt = "".join(t[j:nj])
                cost = 1.0 - sim(oo, tt) + 0.08 * (di + dj - 2)
                if dp[ni][nj] > dp[i][j] + cost:
                    dp[ni][nj] = dp[i][j] + cost
                    back[ni][nj] = (i, j)
    # backtrack
    pairs = []
    i, j = n, m
    while i > 0 or j > 0:
        pi, pj = back[i][j]
        pairs.append(("".join(o[pi:i]), "".join(t[pj:j])))
        i, j = pi, pj
    return list(reversed(pairs))


def load():
    recs = []
    for p in sorted(DATA.glob("*.json")):
        with p.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    recs.append(json.loads(line))
    return recs


if __name__ == "__main__":
    recs = load()
    for title in sys.argv[1:]:
        rec = next((r for r in recs if r.get("title") == title), None)
        if not rec:
            print("MISS", title)
            continue
        print("#", title)
        oparas = [p for p in re.split(r"\n+", rec.get("content") or "") if p.strip()]
        tparas = [p for p in re.split(r"\n+", rec.get("translation") or "") if p.strip()]
        for k, op in enumerate(oparas[:3]):
            tp = tparas[k] if k < len(tparas) else ""
            pairs = align(split_sents(op), split_sents(tp))
            print("--- para", k, "orig", len(split_sents(op)), "trans", len(split_sents(tp)), "pairs", len(pairs))
            for a, b in pairs[:10]:
                print("O:", a[:80])
                print("T:", b[:80])
