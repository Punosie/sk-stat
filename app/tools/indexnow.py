"""Tell IndexNow search engines (Bing — and through it ChatGPT search, Copilot, DuckDuckGo, Yahoo — plus Yandex,
Seznam, Naver) that the site's pages changed, so they re-crawl them quickly.

    python tools/indexnow.py                     # every URL in the live sitemap
    python tools/indexnow.py /analyses/rbd /faq  # only these paths

The key is public by design: the site serves it at /<key>.txt to prove ownership."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

SITE = os.environ.get("SITE_URL", "https://sk-stat.vercel.app").rstrip("/")
KEY_DIR = Path(__file__).resolve().parent.parent / "static" / "verify"


def main(paths: list[str]) -> int:
    keys = [p.stem for p in KEY_DIR.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem)]
    if not keys:
        print("No IndexNow key file in static/verify/.")
        return 1
    key = keys[0]
    if paths:
        urls = [SITE + (p if p.startswith("/") else "/" + p) for p in paths]
    else:
        with urllib.request.urlopen(f"{SITE}/sitemap.xml", timeout=20) as r:
            urls = re.findall(r"<loc>([^<]+)</loc>", r.read().decode("utf-8"))
    body = json.dumps({"host": SITE.split("://", 1)[1], "key": key, "keyLocation": f"{SITE}/{key}.txt",
                       "urlList": urls}).encode("utf-8")
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: {r.status} — submitted {len(urls)} URLs")
            return 0
    except urllib.error.HTTPError as e:
        # 202 = accepted, key being checked; 403 = key file not reachable yet; 422 = URLs not on this host
        print(f"IndexNow: HTTP {e.code} {e.read().decode('utf-8', 'replace')[:200]}")
        return 0 if e.code == 202 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
