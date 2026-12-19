"""Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as markdown.

    python lighthouse_summary.py <dir-with-*.json>  [--out lighthouse.md]

Prints the four category scores per report, the Core Web Vitals lab metrics, and every audit that scored
below 0.9 with its biggest offenders (URLs or elements), so the findings can be acted on.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

METRICS = ["first-contentful-paint", "largest-contentful-paint", "total-blocking-time", "cumulative-layout-shift",
           "speed-index", "server-response-time"]
SKIP_MODES = {"notApplicable", "manual", "informative", "error"}


def offenders(audit: dict, n: int = 3) -> list[str]:
    items = (audit.get("details") or {}).get("items") or []
    out = []
    for it in items[:n]:
        node = it.get("node") if isinstance(it.get("node"), dict) else {}
        source = it.get("source") if isinstance(it.get("source"), dict) else {}
        label = it.get("url") or node.get("selector") or node.get("snippet") or source.get("url")
        if label:
            out.append(str(label)[:110])
    return out


def summarise(path: Path) -> list[str]:
    d = json.loads(path.read_text(encoding="utf-8"))
    lr = d.get("lighthouseResult", d)            # PageSpeed Insights wraps the Lighthouse result
    cats, audits = lr["categories"], lr["audits"]
    scores = " · ".join(f"{c['title']} **{round((c['score'] or 0) * 100)}**" for c in cats.values())
    out = [f"## {path.stem}  ({lr.get('finalDisplayedUrl') or lr.get('finalUrl')})", "", scores, ""]
    out.append("| Metric | Value | Score |\n|---|---|---|")
    for m in METRICS:
        a = audits.get(m)
        if a:
            out.append(f"| {a['title']} | {a.get('displayValue', '')} | {round((a.get('score') or 0) * 100)} |")
    out.append("")
    for cat in cats.values():
        fails = []
        for ref in cat["auditRefs"]:
            a = audits[ref["id"]]
            if a.get("scoreDisplayMode") in SKIP_MODES or a.get("score") is None or a["score"] >= 0.9:
                continue
            fails.append((ref.get("weight", 0), a))
        if fails:
            out.append(f"**{cat['title']}: below 0.9**")
            for _w, a in sorted(fails, key=lambda x: -x[0]):
                dv = f" ({a['displayValue']})" if a.get("displayValue") else ""
                out.append(f"- `{a['id']}` {a['title']}{dv}")
                out += [f"  - {o}" for o in offenders(a)]
            out.append("")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--out")
    a = ap.parse_args()
    lines = ["# Lighthouse summary", ""]
    for f in sorted(Path(a.dir).glob("*.json")):
        try:
            lines += summarise(f)
        except (KeyError, ValueError) as e:
            lines += [f"## {f.stem}", f"could not read: {e}", ""]
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
