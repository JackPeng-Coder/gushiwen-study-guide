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


def clause_count(text: str) -> int:
    text = re.sub(r"\[\[.+?\]\]", "", text)
    return len([s for s in re.split(r"(?<=[，。！？；])", text) if s.strip()])


def merge_poem_couplets(work: dict) -> None:
    """For 诗, merge adjacent one-clause lines into couplets."""
    if work.get("genre") != "诗":
        return
    pairs = work.get("pairs") or []
    merged: list[dict] = []
    i = 0
    while i < len(pairs):
        a = pairs[i]
        b = pairs[i + 1] if i + 1 < len(pairs) else None
        if b is not None and clause_count(a.get("orig", "")) == 1 and clause_count(b.get("orig", "")) == 1:
            combined = a.get("orig", "") + b.get("orig", "")
            visible = len(re.sub(r"\[\[.+?\]\]", "", combined))
            if visible <= 40:
                merged.append(
                    {
                        "orig": combined,
                        "trans": a.get("trans", "") + b.get("trans", ""),
                    }
                )
                i += 2
                continue
        merged.append(a)
        i += 1
    work["pairs"] = merged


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
            current["key"] = current.get("key") or pair.get("key", False)
        else:
            if current is not None:
                merged.append(current)
            current = {
                "orig_html": pair.get("orig_html", ""),
                "trans": pair.get("trans", ""),
                "side_notes": list(pair.get("side_notes") or []),
                "len": visible,
                "key": pair.get("key", False),
            }
    if current is not None:
        merged.append(current)
    work["pairs"] = merged


NOTE_PATTERNS = [
    ("通假", r"通[“\"]|同[“\"]|通假|通：|同："),
    ("古今异义", r"古今异义"),
    ("活用", r"名词作|形容词作|意动|使动|活用|作动词|作状语"),
    ("句式", r"宾语前置|状语后置|定语后置|被动|判断句|省略句|固定句式|倒装"),
    ("典故", r"典故|语出|出自|化用"),
    ("常识", r"古代|唐代|宋代|官职|科举|礼制|地名|年号|人名"),
    ("默写", r"默写|易错|不要写作|读作"),
]


def label_note(text: str) -> str:
    text = text.strip()
    if text.startswith("【"):
        return text
    for label, pattern in NOTE_PATTERNS:
        if re.search(pattern, text):
            return f"【{label}】{text}"
    return f"【重点】{text}"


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
            note_text = label_note(match.group(1))
            tag = ""
            body = note_text
            m = re.match(r"^【(.+?)】(.*)$", note_text)
            if m:
                tag, body = m.group(1), m.group(2)
            notes.append({"n": counter, "tag": tag, "text": body})
            pos = match.end()
        parts.append(html.escape(text[pos:]))
        pair["orig_html"] = "".join(parts)
        pair["side_notes"] = notes
        pair["key"] = any(note["tag"] == "默写" for note in notes)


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
            total_pairs += len(work["pairs"])
            merge_poem_couplets(work)
            prepare_work(work)
            merge_prose(work)
        parts[-1]["works"].append(work)
    for part in parts:
        part["recap"] = []
        for work in part["works"]:
            work["recap_notes"] = [
                note
                for pair in work.get("pairs") or []
                for note in pair.get("side_notes") or []
                if note.get("tag") == "默写"
            ]
            for note in work["recap_notes"]:
                part["recap"].append((work["title"], note["text"]))
    missing = [w["id"] for p in parts for w in p["works"] if not w["has_content"]]
    # Split the 72-piece checklist into page-sized chunks so each page carries
    # its own table header (Paged.js does not repeat <thead> on split tables).
    checklist_chunks = []
    for start, end in ((0, 2), (2, 5), (5, len(parts))):
        chunk = []
        for part in parts[start:end]:
            reqs = [
                w
                for w in part["works"]
                if w["required"] and w["id"] not in ("daxue", "laozisizhang")
            ]
            if reqs:
                chunk.append({"label": part["label"], "works": reqs})
        if chunk:
            checklist_chunks.append(chunk)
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
        checklist_chunks=checklist_chunks,
        css=(ROOT / "static" / "book.css").read_text(encoding="utf-8"),
    )
    out_html = DIST / args.out
    out_html.write_text(html_text, encoding="utf-8")
    print("wrote", out_html)


if __name__ == "__main__":
    main()
