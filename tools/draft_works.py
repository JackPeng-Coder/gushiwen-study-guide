# -*- coding: utf-8 -*-
"""Create draft work YAML files from the gushiwen dataset.

This is a scaffolding step: it aligns original lines/sentences with the
reference translation and attaches the most useful dictionary notes.  The
drafts are then edited by hand (or by a reviewer) before the final build.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_sources" / "gushiwen-data" / "guwen"
OUT = ROOT / "data" / "works"

# id: (title, author)
SOURCES = {
    "guiyuantianju": ("归园田居·其一", "陶渊明"),
    "mengyoutianmu": ("梦游天姥吟留别 / 梦游天姥山别东鲁诸公", "李白"),
    "denggao": ("登高", "杜甫"),
    "pipaxing": ("琵琶行 / 琵琶引", "白居易"),
    "niannujiao_chibi": ("念奴娇·赤壁怀古", "苏轼"),
    "yongyule_jingkou": ("永遇乐·京口北固亭怀古", "辛弃疾"),
    "shengshengman": ("声声慢·寻寻觅觅", "李清照"),
    "shishuo": ("师说", "韩愈"),
    "chibifu": ("前赤壁赋", "苏轼"),
    "dengtaishanji": ("登泰山记", "姚鼐"),
    "jingnv": ("静女", "佚名"),
    "shejiangcaifurong": ("涉江采芙蓉", "佚名"),
    "yumeiren": ("虞美人·春花秋月何时了", "李煜"),
    "queqiaoxian": ("鹊桥仙·纤云弄巧", "秦观"),
    "paodingjieniu": ("庖丁解牛", "庄周"),
    "zhuzhiwu": ("烛之武退秦师", "左丘明"),
    "hongmenyan": ("鸿门宴", "司马迁"),
    "jianzhukeshu": ("谏逐客书", "李斯"),
    "jiantai": ("谏太宗十思疏", "魏征"),
    "epanggong": ("阿房宫赋", "杜牧"),
    "liuguolun": ("六国论", "苏洵"),
    "dengyueyanglou": ("登岳阳楼", "杜甫"),
    "guizhixiang": ("桂枝香·金陵怀古", "王安石"),
    "niannujiao_dongting": ("念奴娇·过洞庭", "张孝祥"),
    "lunyushier": ("论语十二章", "佚名"),
    "wuyi": ("秦风·无衣", "佚名"),
    "chunjianghuayueye": ("春江花月夜", "张若虚"),
    "jiangjinjiu": ("将进酒", "李白"),
    "jiangchengzi": ("江城子·乙卯正月二十日夜记梦", "苏轼"),
    "quyuanliezhuan": ("屈原列传", "司马迁"),
    "suwuzhuan": ("苏武传(节选)", "班固"),
    "guoqinlun": ("过秦论", "贾谊"),
    "lingquanzhuanxu": ("五代史伶官传序", "欧阳修"),
    "yangexing": ("燕歌行", "高适"),
    "liping": ("李凭箜篌引", "李贺"),
    "jinse": ("锦瑟", "李商隐"),
    "shufen": ("书愤五首·其一", "陆游"),
    "meng": ("氓", "佚名"),
    "lisao": ("离骚", "屈原"),
    "kongque": ("孔雀东南飞 / 古诗为焦仲卿妻作", "佚名"),
    "shudaonan": ("蜀道难", "李白"),
    "shuxiang": ("蜀相", "杜甫"),
    "wanghaichao": ("望海潮·东南形胜", "柳永"),
    "yangzhouman": ("扬州慢·淮左名都", "姜夔"),
    "chenqingbiao": ("陈情表", "西晋·李密"),
    "xiangjixuan": ("项脊轩志", "归有光"),
    "lanting": ("兰亭集序 / 兰亭序", "王羲之"),
    "guiqulaici": ("归去来兮辞·并序", "陶渊明"),
    "zhongshu": ("种树郭橐驼传", "柳宗元"),
    "shizhongshan": ("石钟山记", "苏轼"),
    "nixinglunan": ("拟行路难·其四", "鲍照"),
    "kezhi": ("客至", "杜甫"),
    "dengkuaige": ("登快阁", "黄庭坚"),
    "linan": ("临安春雨初霁", "陆游"),
    "baorenanshu": ("报任少卿书 / 报任安书", "司马迁"),
    "xiaoyaoyou": ("逍遥游(节选)", "庄周"),
    "tengwangge": ("滕王阁序", "王勃"),
    "huanggang": ("黄冈竹楼记", "王禹偁"),
    "shangshumi": ("上枢密韩太尉书", "苏辙"),
    "shanjuqiuming": ("山居秋暝", "王维"),
    "pusaman_wen": ("菩萨蛮·小山重叠金明灭", "温庭筠"),
    "sumuzhe": ("苏幕遮·燎沉香", "周邦彦"),
    "chaotianzi": ("朝天子·咏喇叭", "王磐"),
}

BAD_NOTES = re.compile(r"^(译文|[（(]?[一二三四五六七八九十]+[）)]?[、.．]?\s*$)")


def load_records():
    records = []
    for path in sorted(DATA.glob("*.json")):
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    records.append(json.loads(line))
    return records


def find(records, title, author):
    for rec in records:
        if rec.get("title") == title and (author in (rec.get("writer") or "")):
            return rec
    return None


def clean_orig(text: str) -> str:
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    # remove editorial variants, e.g. （一作：xxx） / (一作：xxx)
    text = re.sub(r"[（(][^（）()]{0,30}一作[^（）()]{0,40}[）)]", "", text)
    # remove broken or editorial parentheticals often left by the source
    text = re.sub(r"[（(]\s*[^（）()]{0,20}(通|同)[：:][^（）()]{0,20}[）)]", "", text)
    text = text.replace("（pù）", "").replace("(pù)", "")
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"^[0-9]+[.、．]", "", text)
    return text.strip()


def clean_trans(text: str) -> str:
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    text = re.sub(r"^译文\s*", "", text.strip())
    text = re.sub(r"[（(]\s*[^（）()]{0,20}[）)]", "", text)  # light cleanup only
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_sents(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []
    # split after sentence-final punctuation, keeping closing quotes with the sentence
    parts = re.split(r"(?<=[。！？])(?=[^”’」』）)])", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        # split very long sentences at semicolons, but keep them as separate pairs
        if len(p) > 80:
            subs = re.split(r"(?<=[；])", p)
            out.extend(s.strip() for s in subs if s.strip())
        else:
            out.append(p)
    return out


def split_poem(text: str, genre: str, author: str = "") -> list[str]:
    text = text.replace("\u3000", " ").strip()
    lines = [x.strip() for x in text.split("\n") if x.strip()]
    out = []
    for line in lines:
        line = clean_orig(line)
        if not line or re.fullmatch(r"[上中下]篇", line):
            continue
        out.append(line)
    # 词、曲、《诗经》按句号切分，一句之内保留逗号，避免把意群拆得过碎
    if genre in ("词", "曲") or "诗经" in author:
        clauses = []
        for line in out:
            parts = re.split(r"(?<=[。！？])", line)
            clauses.extend(p.strip() for p in parts if p.strip())
        return clauses
    # 少数排印成一长行的诗，按句号切开，避免一行过长
    result = []
    for line in out:
        if len(line) > 40:
            parts = re.split(r"(?<=[。！？])", line)
            result.extend(p.strip() for p in parts if p.strip())
        else:
            result.append(line)
    return result


def _partition(items: list[str], k: int) -> list[str]:
    """Partition a list into k contiguous groups with roughly equal lengths."""
    if k <= 0:
        return []
    if k >= len(items):
        return items[:]
    total = sum(len(x) for x in items) or len(items)
    boundaries = [0]
    cum = 0
    j = 0
    for i in range(1, k):
        target = total * i / k
        while j < len(items) - 1 and cum < target:
            cum += len(items[j])
            j += 1
        # leave at least one item for each remaining group
        j = min(j, len(items) - (k - i))
        j = max(j, boundaries[-1] + 1)
        boundaries.append(j)
    boundaries.append(len(items))
    return ["".join(items[boundaries[i] : boundaries[i + 1]]) for i in range(k)]


def align(orig_sents: list[str], trans_sents: list[str]) -> list[tuple[str, str]]:
    if not orig_sents:
        return []
    if not trans_sents:
        return [(o, "") for o in orig_sents]
    n, m = len(orig_sents), len(trans_sents)
    if n == m:
        return list(zip(orig_sents, trans_sents))
    if n > m:
        groups = _partition(orig_sents, m)
        return list(zip(groups, trans_sents))
    groups = _partition(trans_sents, n)
    return list(zip(orig_sents, groups))


def parse_notes(remark: str, orig_text: str) -> list[tuple[str, str]]:
    notes = []
    seen = set()
    for raw in (remark or "").split("\n"):
        line = raw.strip()
        if not line or BAD_NOTES.match(line):
            continue
        line = re.sub(r"^[0-9]+[.、．]\s*", "", line)
        if "：" in line:
            term, expl = line.split("：", 1)
        elif ":" in line:
            term, expl = line.split(":", 1)
        else:
            continue
        term = term.strip()
        expl = expl.strip()
        # strip parenthetical pronunciation from the lookup term
        lookup = re.sub(r"[（(].*?[）)]", "", term).strip()
        if not lookup or len(lookup) > 18 or lookup in seen:
            continue
        if lookup not in orig_text or not expl:
            continue
        seen.add(lookup)
        notes.append((lookup, f"{term}：{expl}"))
        if len(notes) >= 18:
            break
    return notes


def make_pair_list(rec, genre: str):
    content = clean_orig(rec.get("content") or "")
    translation = clean_trans(rec.get("translation") or "")
    if genre in ("诗", "词", "曲"):
        author = rec.get("writer") or ""
        olines = split_poem(rec.get("content") or "", genre, author)
        clause_mode = genre in ("词", "曲") or "诗经" in author
        if clause_mode:
            tsents = split_sents(translation)
            return align(olines, tsents)
        tlines = [x.strip() for x in (rec.get("translation") or "").split("\n") if x.strip()]
        if len(olines) != len(tlines):
            osents = split_sents(content)
            tsents = split_sents(translation)
            return align(osents, tsents)
        return list(zip(olines, tlines))
    # prose: split each paragraph, then align paragraph by paragraph
    oparas = [p.strip() for p in re.split(r"\n+", rec.get("content") or "") if p.strip()]
    tparas = [p.strip() for p in re.split(r"\n+", rec.get("translation") or "") if p.strip()]
    pairs = []
    for idx, op in enumerate(oparas):
        op = clean_orig(op)
        tp = clean_trans(tparas[idx]) if idx < len(tparas) else ""
        osents = split_sents(op)
        tsents = split_sents(tp)
        pairs.extend(align(osents, tsents))
    return pairs


def attach_notes(pairs, notes):
    if not notes:
        return pairs
    out = []
    used = set()
    for o, t in pairs:
        marked = o
        for term, note in notes:
            if term in used:
                continue
            if term in marked:
                marked = marked.replace(term, f"{term}[[{note}]]", 1)
                used.add(term)
        out.append((marked, t))
    # attach leftover notes to the first pair
    leftover = [(term, note) for term, note in notes if term not in used]
    if leftover and out:
        o, t = out[0]
        suffix = "".join(f"[[{note}]]" for _, note in leftover)
        out[0] = (o + suffix, t)
    return out


def first_para(text: str, limit: int = 150) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    para = re.split(r"\n\s*\n", text)[0]
    para = re.sub(r"\s+", "", para)
    if len(para) > limit:
        cut = max(para.rfind("。", 0, limit), para.rfind("！", 0, limit), para.rfind("？", 0, limit))
        para = para[: cut + 1] if cut > 40 else para[:limit] + "……"
    return para


def quote_yaml(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def main() -> None:
    records = load_records()
    OUT.mkdir(parents=True, exist_ok=True)
    for work_id, (title, author) in SOURCES.items():
        dest = OUT / f"{work_id}.yml"
        if dest.exists():
            print("SKIP existing", work_id)
            continue
        rec = find(records, title, author)
        if not rec:
            print("MISS", work_id, title, author)
            continue
        genre = ""
        # read genre from catalog
        catalog = yaml.safe_load((ROOT / "data" / "catalog.yml").read_text(encoding="utf-8"))
        meta = next((x for x in catalog if x["id"] == work_id), {})
        genre = meta.get("genre", "文")
        pairs = make_pair_list(rec, genre)
        notes = parse_notes(rec.get("remark") or "", clean_orig(rec.get("content") or ""))
        pairs = attach_notes(pairs, notes)
        data = {
            "intro": first_para(rec.get("shangxi") or "", 150),
            "pairs": [{"orig": o, "trans": t} for o, t in pairs if o],
        }
        dest.write_text(
            "intro: " + quote_yaml(data["intro"]) + "\n"
            + "pairs:\n"
            + "".join(
                f"  - orig: {quote_yaml(p['orig'])}\n    trans: {quote_yaml(p['trans'])}\n"
                for p in data["pairs"]
            ),
            encoding="utf-8",
        )
        print("OK", work_id, "pairs", len(data["pairs"]), "notes", len(notes))


if __name__ == "__main__":
    main()
