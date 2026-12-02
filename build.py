# -*- coding: utf-8 -*-
"""Build the print-ready PDF from catalog + work YAML files."""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
WORK_DIR = DATA / "works"
TEMPLATES = ROOT / "templates"
DIST = ROOT / "dist"

VOLUME_ORDER = ["必修上册", "必修下册", "选择性必修上册", "选择性必修中册", "选择性必修下册", "课标补充"]
VOLUME_LABEL = {
    "必修上册": "第一编　必修上册",
    "必修下册": "第二编　必修下册",
    "选择性必修上册": "第三编　选择性必修上册",
    "选择性必修中册": "第四编　选择性必修中册",
    "选择性必修下册": "第五编　选择性必修下册",
    "课标补充": "第六编　新课标补充篇目",
}


def split_notes(text: str) -> tuple[str, list[str]]:
    """Turn [[note]] markers into a clean original string plus note texts."""
    notes: list[str] = []

    def repl(match: re.Match[str]) -> str:
        notes.append(match.group(1).strip())
        return ""

    clean = re.sub(r"\[\[(.+?)\]\]", repl, text)
    return clean, notes


def render_orig(text: str) -> str:
    """Render original text, converting [[note]] to Paged.js footnote spans."""
    parts: list[str] = []
    pos = 0
    for match in re.finditer(r"\[\[(.+?)\]\]", text):
        parts.append(html.escape(text[pos : match.start()]))
        note = html.escape(match.group(1).strip())
        parts.append(f'<span class="footnote">{note}</span>')
        pos = match.end()
    parts.append(html.escape(text[pos:]))
    return "".join(parts)


def merge_prose(work: dict, target: int = 30) -> None:
    """Merge sentence pairs into full-width lines for prose works."""
    if work.get("genre") not in ("文", "赋"):
        return
    merged: list[dict] = []
    current: dict | None = None
    for pair in work.get("pairs") or []:
        visible = len(re.sub(r"<[^>]+>", "", pair.get("orig_html", "")))
        if current is not None and current["len"] + visible <= target:
            current["orig_html"] += pair.get("orig_html", "")
            current["trans"] += pair.get("trans", "")
            current["side_notes"].extend(pair.get("side_notes") or [])
            current["len"] += visible
        else:
            if current is not None:
                merged.append(current)
            current = {
                "orig_html": pair.get("orig_html", ""),
                "trans": pair.get("trans", ""),
                "side_notes": list(pair.get("side_notes") or []),
                "len": visible,
            }
    if current is not None:
        merged.append(current)
    work["pairs"] = merged


def prepare_work(work: dict) -> None:
    """Convert [[note]] markers into superscript refs + side-note lists."""
    counter = 0
    for pair in work.get("pairs") or []:
        text = pair.get("orig", "")
        parts: list[str] = []
        notes: list[dict] = []
        pos = 0
        for match in re.finditer(r"\[\[(.+?)\]\]", text):
            parts.append(html.escape(text[pos : match.start()]))
            counter += 1
            parts.append(f'<sup class="note-ref">{counter}</sup>')
            notes.append({"n": counter, "text": match.group(1).strip()})
            pos = match.end()
        parts.append(html.escape(text[pos:]))
        pair["orig_html"] = "".join(parts)
        pair["side_notes"] = notes


def load_catalog() -> list[dict]:
    raw = yaml.safe_load((DATA / "catalog.yml").read_text(encoding="utf-8"))
    return raw


def load_work(work_id: str) -> dict | None:
    path = WORK_DIR / f"{work_id}.yml"
    if not path.exists():
        return None
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_model() -> tuple[list[dict], list[dict]]:
    catalog = load_catalog()
    parts: list[dict] = []
    current = None
    for item in catalog:
        if not parts or parts[-1]["name"] != item["volume"]:
            parts.append(
                {
                    "name": item["volume"],
                    "label": VOLUME_LABEL[item["volume"]],
                    "id": f"part-{len(parts) + 1}",
                    "works": [],
                }
            )
            current = parts[-1]
        work = dict(item)
        extra = load_work(item["id"]) or {}
        work.update(extra)
        work["has_content"] = bool(work.get("pairs"))
        work["required"] = bool(work.get("required"))
        work["anchor"] = f"w-{item['id']}"
        current["works"].append(work)
    return catalog, parts


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="comma-separated work ids for a sample build")
    parser.add_argument("--out", default="book.html")
    args = parser.parse_args()

    DIST.mkdir(exist_ok=True)
    catalog = load_catalog()
    if args.only:
        keep = {x.strip() for x in args.only.split(",") if x.strip()}
        catalog = [x for x in catalog if x["id"] in keep]
    parts = []
    total_pairs = 0
    for item in catalog:
        if not parts or parts[-1]["name"] != item["volume"]:
            parts.append(
                {
                    "name": item["volume"],
                    "label": VOLUME_LABEL[item["volume"]],
                    "id": f"part-{len(parts) + 1}",
                    "works": [],
                }
            )
        work = dict(item)
        extra = load_work(item["id"]) or {}
        work.update(extra)
        work["has_content"] = bool(work.get("pairs"))
        work["required"] = bool(work.get("required"))
        work["anchor"] = f"w-{item['id']}"
        if work.get("pairs"):
            prepare_work(work)
            total_pairs += len(work["pairs"])
            merge_prose(work)
        parts[-1]["works"].append(work)
    missing = [w["id"] for p in parts for w in p["works"] if not w["has_content"]]
    print(f"works: {len(catalog)}, with content: {len(catalog) - len(missing)}, sentence pairs: {total_pairs}")
    if missing:
        print("missing content:", ", ".join(missing))

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["render_orig"] = render_orig
    template = env.get_template("book.html.j2")
    html_text = template.render(
        parts=parts,
        catalog=catalog,
        total_works=len(catalog),
        total_pairs=total_pairs,
        missing=missing,
        css=(ROOT / "static" / "book.css").read_text(encoding="utf-8"),
    )
    out_html = DIST / args.out
    out_html.write_text(html_text, encoding="utf-8")
    print("wrote", out_html)


if __name__ == "__main__":
    main()
