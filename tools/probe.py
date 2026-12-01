# -*- coding: utf-8 -*-
"""Probe candidate source sites and print a short HTML/text summary."""
import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def get(url: str) -> requests.Response:
    r = requests.get(url, headers=HEADERS, timeout=25)
    r.encoding = r.apparent_encoding if r.encoding in (None, "ISO-8859-1") else r.encoding
    return r


def summary(url: str) -> None:
    try:
        r = get(url)
    except Exception as exc:  # noqa: BLE001
        print("ERR", url, type(exc).__name__, exc)
        return
    text = re.sub(r"<script.*?</script>", " ", r.text, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    print("URL", url, "STATUS", r.status_code, "LEN", len(r.text))
    print("TEXT", text[:500])
    print("LINKS", re.findall(r'href="([^"]+)"[^>]*>([^<]{1,40})', r.text)[:15])
    print("-" * 60)


if __name__ == "__main__":
    for u in sys.argv[1:]:
        summary(u)
