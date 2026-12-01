# -*- coding: utf-8 -*-
"""Download the OFL fonts used by the print layout."""
import sys
from pathlib import Path

import requests
import urllib3

sys.stdout.reconfigure(encoding="utf-8")
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
FONT_DIR.mkdir(parents=True, exist_ok=True)

FONTS = {
    "SourceHanSerifCN-Regular.otf": (
        "https://raw.githubusercontent.com/adobe-fonts/source-han-serif/"
        "release/SubsetOTF/CN/SourceHanSerifCN-Regular.otf"
    ),
    "SourceHanSerifCN-Bold.otf": (
        "https://raw.githubusercontent.com/adobe-fonts/source-han-serif/"
        "release/SubsetOTF/CN/SourceHanSerifCN-Bold.otf"
    ),
    "LXGWWenKai-Regular.ttf": (
        "https://github.com/lxgw/LxgwWenKai/releases/download/v1.520/"
        "LXGWWenKai-Regular.ttf"
    ),
}


def fetch(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 1_000_000:
        print("exists:", dest.name, f"{dest.stat().st_size / 1024 / 1024:.1f} MB")
        return
    print("downloading:", dest.name)
    try:
        r = requests.get(url, timeout=300, stream=True)
    except requests.exceptions.SSLError:
        r = requests.get(url, timeout=300, stream=True, verify=False)
    r.raise_for_status()
    tmp = dest.with_suffix(dest.suffix + ".part")
    with tmp.open("wb") as fh:
        for chunk in r.iter_content(chunk_size=1024 * 256):
            if chunk:
                fh.write(chunk)
    if tmp.stat().st_size < 1_000_000:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"download too small: {dest.name}")
    tmp.replace(dest)
    print("wrote:", dest.name, f"{dest.stat().st_size / 1024 / 1024:.1f} MB")


def main() -> None:
    for name, url in FONTS.items():
        fetch(url, FONT_DIR / name)
    print("done. fonts in", FONT_DIR)


if __name__ == "__main__":
    main()
