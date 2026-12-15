"""Crawlable pages for search engines: one page per analysis (/analyses/<id>), one per section
(/analyses/section/<slug>) and an index (/analyses). The app itself stays on '/', with analyses opened as '/#<id>';
these pages describe each analysis and link into the app."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from modules import catalog
from seo_content import (ALSO_CALLED, FAQ, FAQ_META, INDEX_META, META, SECTION_META, SITE_NAME)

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


def faq_ld(qa: list[tuple[str, str]]) -> dict:
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}


def group_slug(g: str) -> str:
    """Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section/<slug>' match."""
    s = re.sub(r"[^a-z0-9]+", "-", g.lower().replace("&", "and"))
    return s.strip("-")


def _short(text: str, n: int = 155) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0] + "…"


TITLE_SUFFIX = " | SK Stat"
TITLE_MAX = 60


def full_title(title: str) -> str:
    """The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60 characters (search engines
    cut longer titles), and shortened at a word if it is longer than that on its own."""
    title = " ".join(title.split())
    if len(title) + len(TITLE_SUFFIX) <= TITLE_MAX:
        return title + TITLE_SUFFIX
    if len(title) <= TITLE_MAX:
        return title
    return title[: TITLE_MAX - 1].rsplit(" ", 1)[0] + "…"


def ld_script(obj: dict) -> str:
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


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
        return (["/analyses", "/faq"] + [f"/analyses/section/{group_slug(g)}" for g in self.groups]
                + [f"/analyses/{m['id']}" for m in self.mods])

    # ---- page assembly
    def site_ld(self) -> list[dict]:
        """Organization and WebSite structured data, on every page."""
        org = {"@context": "https://schema.org", "@type": "Organization", "@id": self.site + "/#organization",
               "name": SITE_NAME, "url": self.site + "/", "logo": self.site + "/static/icons/icon-512.png",
               "description": "Free, no-login statistics web app for agricultural and life-science research. A personal, "
                              "non-commercial project.",
               "founder": [{"@type": "Person", "name": "Shubhankar Kaushik"}, {"@type": "Person", "name": "Shashank Kaushik"}],
               "sameAs": ["https://github.com/Punosie/sk-stat"],
               "contactPoint": {"@type": "ContactPoint", "email": "shubhankar.kaushik2003@gmail.com",
                                "contactType": "customer support"}}
        site = {"@context": "https://schema.org", "@type": "WebSite", "@id": self.site + "/#website", "name": SITE_NAME,
                "url": self.site + "/", "inLanguage": "en", "publisher": {"@id": self.site + "/#organization"}}
        return [org, site]

    def _page(self, path: str, title: str, description: str, body: str, crumbs: list[tuple[str, str]], current: str,
              extra_ld: list[dict] | None = None) -> str:
        nav = "".join(f'<a href="/analyses/section/{group_slug(g)}"{" aria-current=\"page\"" if g == current else ""}>'
                      f'{escape(g)}</a>' for g in self.groups)
        crumb_html = " <span aria-hidden=\"true\">›</span> ".join(
            f'<a href="{escape(u)}">{escape(t)}</a>' if u else f'<span>{escape(t)}</span>' for t, u in crumbs)
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, **({"item": self.site + u} if u else {})}
            for i, (t, u) in enumerate(crumbs)]}
        scripts = "\n".join(ld_script(x) for x in [ld, *self.site_ld(), *(extra_ld or [])])
        values = {"{{title}}": escape(full_title(title)), "{{description}}": escape(_short(description)),
                  "{{canonical}}": self.site + path, "{{site}}": self.site, "{{v}}": self.version, "{{nav}}": nav,
                  "{{crumbs}}": crumb_html, "{{jsonld}}": scripts}
        page = self.shell
        for k, v in values.items():
            page = page.replace(k, v)
        return page.replace("{{body}}", body)       # last, so that text in the body is never read as a placeholder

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
        return self._page("/analyses", INDEX_META[0], INDEX_META[1],
                          "\n".join(body), [("Home", "/"), ("Analyses", None)], "")

    def section(self, slug: str) -> str | None:
        g = self.by_slug.get(slug)
        if not g:
            return None
        mods = [m for m in self.mods if m["group"] == g]
        body = (f'<h1>{escape(g)}</h1><p class="seo-lead">{escape(GROUP_DESC.get(g, ""))}</p>'
                f'<p><a class="btn" href="/#section/{slug}">Open {escape(g)} in SK Stat →</a></p>'
                f'<div class="seo-grid">{"".join(map(self._card, mods))}</div>')
        title, desc = SECTION_META.get(g, (f"{g}: free online analysis", GROUP_DESC.get(g, g)))
        return self._page(f"/analyses/section/{slug}", title, desc, body,
                          [("Home", "/"), ("Analyses", "/analyses"), (g, None)], g)

    def faq(self) -> str:
        qa = "".join(f'<section class="seo-qa"><h2>{escape(q)}</h2><p>{escape(a)}</p></section>' for q, a in FAQ)
        body = ('<h1>Frequently asked questions</h1><p class="seo-lead">About SK Stat, the free statistics app for '
                f'agricultural research.</p>{qa}<p><a class="btn" href="/">Open SK Stat →</a> '
                '<a href="/analyses">Browse all analyses</a></p>')
        return self._page("/faq", FAQ_META[0], FAQ_META[1], body, [("Home", "/"), ("FAQ", None)], "",
                          extra_ld=[faq_ld(FAQ)])

    def llms(self, full: bool = False) -> str:
        """Markdown guide for AI assistants (the llms.txt convention): what the site is and where everything is."""
        out = [f"# SK Stat\n\n> Free web application for statistical analysis of agricultural research data: "
               "experimental designs (CRD, RBD, Latin square, factorial, split plot, strip plot), ANOVA with SE(m), "
               "SE(d), critical difference (C.D.) and C.V., plant breeding and genetics, non-parametric tests, "
               "multivariate methods and publication graphs. No login, nothing stored. A personal, non-commercial "
               "project by Shubhankar Kaushik and Shashank Kaushik; not intended for professional use.\n",
               f"App: {self.site}/ (each analysis opens at {self.site}/#<id>)\n",
               "## Key pages\n",
               f"- [All analyses]({self.site}/analyses): every analysis with what it needs and what it gives",
               f"- [FAQ]({self.site}/faq): common questions (critical difference in RBD, OPSTAT alternative, ...)",
               f"- [Data template]({self.site}/#template): one row per plot — factor columns, Replication, characters",
               f"- [Disclaimer]({self.site}/disclaimer), [Privacy]({self.site}/privacy), [Terms]({self.site}/terms)\n"]
        for g in self.groups:
            out.append(f"## {g}\n")
            if full:
                out.append(GROUP_DESC.get(g, "") + "\n")
            for m in self.mods:
                if m["group"] != g:
                    continue
                line = f"- [{m['name']}]({self.site}/analyses/{m['id']}): {m['desc']}"
                if full and ALSO_CALLED.get(m["id"]):
                    line += f" Also called: {', '.join(ALSO_CALLED[m['id']])}."
                out.append(line)
            out.append("")
        if full:
            out.append("## FAQ\n")
            out += [f"### {q}\n\n{a}\n" for q, a in FAQ]
        return "\n".join(out) + "\n"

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
                (f'<p class="seo-aka"><b>Also called / searched as:</b> {escape(", ".join(ALSO_CALLED[mid]))}</p>'
                 if mid in ALSO_CALLED else ""),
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
        aka = ALSO_CALLED.get(mid, [])
        title, desc = META.get(mid) or (f"{m['name']}: Free Online Calculator",
                                        f"{m['name']} online, free: {m['desc']}"
                                        + (f" Also: {', '.join(aka[:3])}." if aka else ""))
        return self._page(f"/analyses/{mid}", title, desc,
                          "\n".join(body),
                          [("Home", "/"), ("Analyses", "/analyses"), (g, f"/analyses/section/{group_slug(g)}"),
                           (m["name"], None)], g)
