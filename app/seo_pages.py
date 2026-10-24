"""Crawlable pages for search engines: one page per analysis (/analyses/<id>), one per section
(/analyses/section/<slug>) and an index (/analyses). The app itself stays on '/', with analyses opened as '/#<id>';
these pages describe each analysis and link into the app."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from modules import catalog

GROUP_DESC = {
    "Data Sheet & Template": "The standard data sheet — one row per plot — and a converter from OPSTAT grids, Prism "
                             "grouped tables and other layouts.",
    "Basic Statistics": "Describe your data and run the everyday tests: t-tests, chi-square, correlation, regression "
                        "and transformations.",
    "Experimental Designs": "ANOVA for field and lab trials — CRD, RBD, Latin square, factorial, split and strip plots, "
                            "pooled and augmented designs — with SE(m), SE(d), C.D. and C.V.",
    "Plant Breeding & Genetics": "Genetic parameters, correlations and path analysis, line × tester, diallel, stability, "
                                 "D² clustering and generation means.",
    "Non-parametric Tests": "Tests that need no normal distribution: Mann-Whitney, Wilcoxon, Kruskal-Wallis and Friedman.",
    "Multivariate & Other": "Partial correlation, principal component analysis and probit analysis for LD50 / LC50.",
    "Advanced Analysis & Graphs": "Prism-style one- and two-way ANOVA with post-hoc tests, column statistics, outliers, "
                                  "dose-response and survival curves.",
    "Planning, Simulation & 3D": "Plan a trial before sowing: response surfaces in 3D, randomized field layouts and the "
                                 "replications you need.",
}


def group_slug(g: str) -> str:
    """Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section/<slug>' match."""
    s = re.sub(r"[^a-z0-9]+", "-", g.lower().replace("&", "and"))
    return s.strip("-")


def _short(text: str, n: int = 155) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0] + "…"


class Pages:
    def __init__(self, root: Path, site: str, version: str):
        self.shell = (root / "static" / "seo" / "page.html").read_text(encoding="utf-8")
        self.site, self.version = site, version
        self.mods = catalog()
        self.by_id = {m["id"]: m for m in self.mods}
        self.groups = list(dict.fromkeys(m["group"] for m in self.mods))
        self.by_slug = {group_slug(g): g for g in self.groups}

    # ---- URLs, for the sitemap
    def urls(self) -> list[str]:
        return (["/analyses"] + [f"/analyses/section/{group_slug(g)}" for g in self.groups]
                + [f"/analyses/{m['id']}" for m in self.mods])

    # ---- page assembly
    def _page(self, path: str, title: str, description: str, body: str, crumbs: list[tuple[str, str]], current: str) -> str:
        nav = "".join(f'<a href="/analyses/section/{group_slug(g)}"{" aria-current=\"page\"" if g == current else ""}>'
                      f'{escape(g)}</a>' for g in self.groups)
        crumb_html = " <span aria-hidden=\"true\">›</span> ".join(
            f'<a href="{escape(u)}">{escape(t)}</a>' if u else f'<span>{escape(t)}</span>' for t, u in crumbs)
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, **({"item": self.site + u} if u else {})}
            for i, (t, u) in enumerate(crumbs)]}
        values = {"{{title}}": escape(title), "{{description}}": escape(_short(description)), "{{canonical}}": self.site + path,
                  "{{site}}": self.site, "{{v}}": self.version, "{{nav}}": nav, "{{crumbs}}": crumb_html, "{{body}}": body,
                  "{{jsonld}}": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}
        page = self.shell
        for k, v in values.items():
            page = page.replace(k, v)
        return page

    def _card(self, m: dict) -> str:
        return (f'<a class="seo-card" href="/analyses/{escape(m["id"])}"><b>{escape(m["name"])}</b>'
                f'<small>{escape(_short(m["desc"], 140))}</small></a>')

    def index(self) -> str:
        body = ['<h1>All analyses</h1>',
                f'<p class="seo-lead">{len(self.mods)} free statistical analyses for agricultural research, grouped by '
                'section. Each opens in SK Stat in your browser — no login, nothing stored.</p>']
        for g in self.groups:
            mods = [m for m in self.mods if m["group"] == g]
            body.append(f'<h2><a href="/analyses/section/{group_slug(g)}">{escape(g)}</a></h2>'
                        f'<p>{escape(GROUP_DESC.get(g, ""))}</p><div class="seo-grid">{"".join(map(self._card, mods))}</div>')
        return self._page("/analyses", "All analyses — free agricultural statistics online",
                          "Every analysis in SK Stat: experimental designs (CRD, RBD, factorial, split plot), breeding and "
                          "genetics, non-parametric tests, multivariate methods and graphs.",
                          "\n".join(body), [("Home", "/"), ("Analyses", None)], "")

    def section(self, slug: str) -> str | None:
        g = self.by_slug.get(slug)
        if not g:
            return None
        mods = [m for m in self.mods if m["group"] == g]
        body = (f'<h1>{escape(g)}</h1><p class="seo-lead">{escape(GROUP_DESC.get(g, ""))}</p>'
                f'<p><a class="btn" href="/#section/{slug}">Open {escape(g)} in SK Stat →</a></p>'
                f'<div class="seo-grid">{"".join(map(self._card, mods))}</div>')
        return self._page(f"/analyses/section/{slug}", f"{g} — free online analysis", GROUP_DESC.get(g, g), body,
                          [("Home", "/"), ("Analyses", "/analyses"), (g, None)], g)

    def analysis(self, mid: str) -> str | None:
        m = self.by_id.get(mid)
        if not m:
            return None
        g = m["group"]
        rows = []
        for f in m["fields"]:
            if f["name"] == "data" and m.get("help"):
                continue                # explained under "How to arrange your data"
            choices = ""
            if f.get("type") == "select":
                oi = f.get("option_info") or {}
                choices = "<ul>" + "".join(
                    f'<li><b>{escape(lab)}</b>{" — " + escape(oi[val]["desc"]) if val in oi and oi[val].get("desc") else ""}</li>'
                    for val, lab in f["options"]) + "</ul>"
            rows.append(f'<dt>{escape(f["label"])}</dt><dd>{escape(f.get("info") or "")}{choices}</dd>')
        related = [x for x in self.mods if x["group"] == g and x["id"] != mid]
        body = [f'<p class="seo-kicker">{escape(g)}</p><h1>{escape(m["name"])}</h1>',
                f'<p class="seo-lead">{escape(m["desc"])}</p>',
                f'<p><a class="btn" href="/#{escape(mid)}">Open {escape(m["name"])} in SK Stat →</a> '
                f'<span class="seo-free">Free · no login · nothing stored</span></p>']
        if m.get("help"):
            body.append(f'<h2>How to arrange your data</h2><p>{escape(m["help"])}</p>')
        body.append(f'<h2>What you enter</h2><dl class="seo-fields">{"".join(rows)}</dl>')
        if m.get("long") or m.get("raw"):
            body.append('<p>This analysis also reads the <a href="/#template">standard data sheet</a> — one row per '
                        'plot with factor columns, Replication and one column per character.</p>')
        body.append('<h2>What you get</h2><p>Thesis-ready tables (with p values, and for designs SE(m), SE(d), C.D. at 5% '
                    'and 1% and C.V.), graphs, and export to Excel, CSV, PDF, SVG or PNG — or copy any table into Word. '
                    'Results are checked against R, statsmodels, SciPy and published examples.</p>')
        if related:
            body.append(f'<h2>Related analyses</h2><div class="seo-grid">{"".join(map(self._card, related[:9]))}</div>')
        return self._page(f"/analyses/{mid}", f"{m['name']} — free online calculator",
                          f"{m['name']} online, free: {m['desc']}", "\n".join(body),
                          [("Home", "/"), ("Analyses", "/analyses"), (g, f"/analyses/section/{group_slug(g)}"),
                           (m["name"], None)], g)
