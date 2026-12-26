"""Crawlable pages for search engines: one page per analysis (/analyses/<id>), one per section
(/analyses/section/<slug>) and an index (/analyses). The app itself stays on '/', with analyses opened as '/#<id>';
these pages describe each analysis and link into the app."""
from __future__ import annotations

import json
import logging
import re
from html import escape
from pathlib import Path

from content_compare import USE_CASES
from content_glossary import GLOSSARY
from content_guides import GUIDES
from modules import catalog
from seo_content import (
    ALSO_CALLED,
    CONTENT_UPDATED_TEXT,
    FAQ,
    FAQ_META,
    GUIDE,
    INDEX_META,
    META,
    SECTION_BODY,
    SECTION_META,
    SITE_NAME,
)
from site_footer import site_footer

log = logging.getLogger("uvicorn.error")

GROUP_DESC = {
    "Data Sheet & Template": "The standard data sheet — one row per plot — and a converter from Prism "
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
        self._examples: dict[str, str] = {}
        self.og: dict[str, tuple[str, str]] = {}   # path -> (title, kicker) for the share image (og_image.py)
        # the data-sheet converter is a tool, not an analysis
        self.n_analyses = len([m for m in self.mods if m["group"] != "Data Sheet & Template"])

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
               "contactPoint": {"@type": "ContactPoint", "email": "shubhankar.kaushik2003@gmail.com",
                                "contactType": "customer support"}}
        site = {"@context": "https://schema.org", "@type": "WebSite", "@id": self.site + "/#website", "name": SITE_NAME,
                "url": self.site + "/", "inLanguage": "en", "publisher": {"@id": self.site + "/#organization"}}
        return [org, site]

    def _cta(self, mid: str | None = None) -> str:
        """Closing sticker card with the mascot: opens the analysis when there is one, otherwise the app."""
        if mid and mid in self.by_id:
            href, label = f"/#{escape(mid)}", f"Run {escape(self.by_id[mid]['name'])} now"
        else:
            href, label = "/", "Open SK Stat"
        mascot = ('<svg class="seo-cta-mascot" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
                  '<defs><g id="ctaM" stroke-linejoin="round"><path d="M32 23C45 23 51 32 50 41C49 51 42 56 32 56C22 56 15 51 14 41C13 32 19 23 32 23Z"/>'
                  '<path d="M32 24C24 25 15 21 14 12C23 10 31 15 32 24ZM32 24C32 15 39 8 49 9C50 19 42 25 32 24Z"/></g></defs>'
                  '<use href="#ctaM" x="2" y="2.5" fill="#0a2e17" stroke="#0a2e17" stroke-width="7"/>'
                  '<use href="#ctaM" fill="#fdfbe8" stroke="#fdfbe8" stroke-width="7"/>'
                  '<path d="M32 23C45 23 51 32 50 41C49 51 42 56 32 56C22 56 15 51 14 41C13 32 19 23 32 23Z" fill="#b6f24a" stroke="#14532d" stroke-width="2.6" stroke-linejoin="round"/>'
                  '<g fill="#5bd16a" stroke="#14532d" stroke-width="2.6" stroke-linejoin="round"><path d="M32 24C24 25 15 21 14 12C23 10 31 15 32 24Z"/>'
                  '<path d="M32 24C32 15 39 8 49 9C50 19 42 25 32 24Z"/></g>'
                  '<g fill="#14532d"><circle cx="25" cy="40" r="3.2"/><circle cx="39" cy="40" r="3.2"/></g>'
                  '<g fill="#fdfbe8"><circle cx="26" cy="38.8" r="1.1"/><circle cx="40" cy="38.8" r="1.1"/></g>'
                  '<path d="M28.5 46.5Q32 50.5 35.5 46.5" fill="none" stroke="#14532d" stroke-width="2.4" stroke-linecap="round"/>'
                  '<g fill="#ff5fa2" opacity=".85"><ellipse cx="20.5" cy="46" rx="3" ry="2.1"/><ellipse cx="43.5" cy="46" rx="3" ry="2.1"/></g>'
                  '<path d="M53 20l1.3 3.2 3.2 1.3-3.2 1.3L53 29l-1.3-3.2-3.2-1.3 3.2-1.3z" fill="#b6f24a" stroke="#14532d" stroke-width="1"/>'
                  '</svg>')
        return (f'<aside class="seo-cta" aria-label="Try SK Stat">{mascot}'
                '<p>Ready to run it on your own data? Free, no login, nothing stored on our servers.</p>'
                f'<a class="btn" href="{href}">{label}</a></aside>')

    def _page(self, path: str, title: str, description: str, body: str, crumbs: list[tuple[str, str]], current: str,
              extra_ld: list[dict] | None = None, cta_mid: str | None = None) -> str:
        nav = "".join(f'<a href="/analyses/section/{group_slug(g)}"{" aria-current=\"page\"" if g == current else ""}>'
                      f'{escape(g)}</a>' for g in self.groups)
        crumb_html = " <span aria-hidden=\"true\">›</span> ".join(
            f'<a href="{escape(u)}">{escape(t)}</a>' if u else f'<span>{escape(t)}</span>' for t, u in crumbs)
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, **({"item": self.site + u} if u else {})}
            for i, (t, u) in enumerate(crumbs)]}
        scripts = "\n".join(ld_script(x) for x in [ld, *self.site_ld(), *(extra_ld or [])])
        kicker = crumbs[-2][0] if len(crumbs) >= 3 else crumbs[-1][0]
        self.og[path] = (title, "SK Stat" if kicker == "Home" else kicker)
        values = {"{{title}}": escape(full_title(title)), "{{og_image}}": f"{self.site}/og{path}.png?v={self.version}",
                  "{{og_alt}}": escape(title), "{{description}}": escape(_short(description)),
                  "{{canonical}}": self.site + path, "{{site}}": self.site, "{{v}}": self.version, "{{nav}}": nav,
                  "{{footer}}": site_footer(self.version, "legal-foot", self.site + path),
                  "{{crumbs}}": crumb_html, "{{jsonld}}": scripts, "{{cta}}": self._cta(cta_mid)}
        page = self.shell
        for k, v in values.items():
            page = page.replace(k, v)
        return page.replace("{{body}}", body)       # last, so that text in the body is never read as a placeholder

    def _card(self, m: dict) -> str:
        return (f'<a class="seo-card" href="/analyses/{escape(m["id"])}"><b>{escape(m["name"])}</b>'
                f'<small>{escape(_short(m["desc"], 140))}</small></a>')

    def index(self) -> str:
        body = ['<h1>All analyses</h1>',
                f'<p class="seo-lead">{self.n_analyses} free statistical analyses for agricultural research, grouped by '
                'section. Each opens in SK Stat in your browser — no login, nothing stored on our servers.</p>']
        for g in self.groups:
            mods = [m for m in self.mods if m["group"] == g]
            body.append(f'<h2><a href="/analyses/section/{group_slug(g)}">{escape(g)}</a></h2>'
                        f'<p>{escape(GROUP_DESC.get(g, ""))}</p><div class="seo-grid">{"".join(map(self._card, mods))}</div>')
        body.append('<h2>Who SK Stat is for</h2><div class="seo-grid">' + "".join(
            f'<a class="seo-card" href="/use-cases/{escape(c["slug"])}"><b>{escape(c["h1"])}</b>'
            f'<small>{escape(_short(c["intro"], 140))}</small></a>' for c in USE_CASES) + "</div>")
        return self._page("/analyses", INDEX_META[0], INDEX_META[1],
                          "\n".join(body), [("Home", "/"), ("Analyses", None)], "")

    def section(self, slug: str) -> str | None:
        g = self.by_slug.get(slug)
        if not g:
            return None
        mods = [m for m in self.mods if m["group"] == g]
        body = (f'<h1>{escape(g)}</h1><p class="seo-lead">{escape(GROUP_DESC.get(g, ""))}</p>'
                f'<p><a class="btn" href="/#section/{slug}">Open {escape(g)} in SK Stat →</a></p>'
                f'<div class="seo-grid">{"".join(map(self._card, mods))}</div>' + SECTION_BODY.get(g, ""))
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

    def llms(self, full: bool = False, extra: list[str] | None = None) -> str:
        """Markdown guide for AI assistants (the llms.txt convention): what the site is and where everything is."""
        out = ["# SK Stat\n\n> Free web application for statistical analysis of agricultural research data: "
               "experimental designs (CRD, RBD, Latin square, factorial, split plot, strip plot), ANOVA with SE(m), "
               "SE(d), critical difference (C.D.) and C.V., plant breeding and genetics, non-parametric tests, "
               "multivariate methods and publication graphs. No login, nothing stored on our servers. A personal, non-commercial "
               "project by Shubhankar Kaushik and Shashank Kaushik; not intended for professional use.\n",
               f"App: {self.site}/ (each analysis opens at {self.site}/#<id>)\n",
               "## Key pages\n",
               f"- [All analyses]({self.site}/analyses): every analysis with what it needs and what it gives",
               f"- [FAQ]({self.site}/faq): common questions (critical difference in RBD, split plot, ...)",
               f"- [Data template]({self.site}/#template): one row per plot — factor columns, Replication, characters",
               f"- [Disclaimer]({self.site}/disclaimer), [Privacy]({self.site}/privacy), [Terms]({self.site}/terms)\n"]
        if extra:
            out += extra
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

    @staticmethod
    def _qa(guide: dict | None) -> list[tuple[str, str]]:
        if not guide:
            return []
        qa = guide.get("qa") or []
        return list(qa() if callable(qa) else qa)

    def _example(self, mid: str, guide: dict) -> str:
        """The worked example, computed by the engine on first use and kept."""
        if mid not in self._examples:
            try:
                self._examples[mid] = guide["example"]()
            except Exception:                                   # a broken example must not take the page down
                log.exception("worked example for %s failed", mid)
                self._examples[mid] = ""
        return self._examples[mid]

    def _guide_html(self, mid: str, m: dict, guide: dict, rows: list[str]) -> str:
        out = ['<h2>How to do it in SK Stat</h2><ol>' + "".join(f"<li>{x}</li>" for x in guide["steps"]) + "</ol>"]
        if m.get("help"):
            out.append(f'<h3>How to arrange your data</h3><p>{escape(m["help"])}</p>')
        out.append("<h2>Formulas</h2>" + "".join(
            f'<p class="seo-formula"><b>{cap}.</b> {fml}</p>' for cap, fml in guide["formulas"]))
        ex = self._example(mid, guide)
        if ex:
            out.append(f"<h2>Worked example</h2>{ex}")
        out.append("<h2>How to interpret the result</h2>" + "".join(f"<p>{x}</p>" for x in guide["interpret"]))
        out.append("<h2>Assumptions</h2><ul>" + "".join(f"<li>{x}</li>" for x in guide["assumptions"]) + "</ul>")
        if guide.get("excel"):
            out.append(f'<h2>In Excel</h2><p>{guide["excel"]}</p>')
        out.append(f'<h2>What you enter</h2><dl class="seo-fields">{"".join(rows)}</dl>')
        return "".join(out)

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
        guide = GUIDE.get(mid)
        lead = escape(guide["intro"]) if guide else escape(m["desc"])
        body = ['<p class="seo-which"><a href="/#which-test">Not sure which test?</a></p>',
                f'<p class="seo-kicker">{escape(g)}</p><h1>{escape(m["name"])}</h1>',
                f'<p class="seo-lead seo-answer">{lead}</p>',
                (f'<p class="seo-aka"><b>Also called / searched as:</b> {escape(", ".join(ALSO_CALLED[mid]))}</p>'
                 if mid in ALSO_CALLED else ""),
                f'<p><a class="btn" href="/#{escape(mid)}">Open {escape(m["name"])} in SK Stat →</a> '
                f'<span class="seo-free">Free · no login · nothing stored on our servers</span></p>']
        if any(f.get("default") for f in m["fields"]) and m["group"] != "Data Sheet & Template":
            body.append(f'<p><a class="btn ghost seo-example" href="/#{escape(mid)}?example=1">'
                        'Open this example in SK Stat →</a> <span class="seo-free">Runs the built-in example '
                        'so you can see the result</span></p>')
        if guide:
            body.append(self._guide_html(mid, m, guide, rows))
        else:
            if m.get("help"):
                body.append(f'<h2>How to arrange your data</h2><p>{escape(m["help"])}</p>')
            body.append(f'<h2>What you enter</h2><dl class="seo-fields">{"".join(rows)}</dl>')
        if m.get("long") or m.get("raw"):
            body.append('<p>This analysis also reads the <a href="/#template">standard data sheet</a> — one row per '
                        'plot with factor columns, Replication and one column per character.</p>')
        if m.get("long") or m.get("blocks") or mid in ("augmented", "lattice"):
            body.append('<h2>Several characters in one go</h2><p>' + (
                f"Add one observation column per character after {'Block and Entry' if mid == 'augmented' else 'Genotype'}, "
                "with a heading row naming them."
                if mid in ("augmented", "lattice") else
                "Paste one table per character, each under a line with its name (for example <i>Plant height</i>), "
                "with a blank line between the tables, or upload the file with them laid out the same way. The "
                "results have one tab per character, each exactly what that character gives on its own. Do not put "
                "characters side by side in one table.") + '</p>')
        body.append('<h2>What you get</h2><p>Thesis-ready tables (with p values, and for designs SE(m), SE(d), C.D. at 5% '
                    'and 1% and C.V.), graphs, and export to Excel, CSV, PDF, SVG or PNG — or copy any table into Word. '
                    'Results are checked against R, statsmodels, SciPy and published examples '
                    '(<a href="/validation">how results are checked</a>).</p>')
        qa = self._qa(guide)
        if qa:
            body.append('<h2>Frequently asked questions</h2>' + "".join(
                f'<section class="seo-qa"><h3>{escape(q)}</h3><p>{escape(a)}</p></section>' for q, a in qa))
        if related:
            body.append(f'<h2>Related analyses</h2><div class="seo-grid">{"".join(map(self._card, related[:9]))}</div>')
        guides = [x for x in GUIDES if mid in x["analyses"]]
        terms = [t for t in GLOSSARY if mid in t[3]]
        if guides or terms:
            body.append("<h2>Guides and terms</h2><ul>" + "".join(
                f'<li>Guide: <a href="/guides/{x["slug"]}">{escape(x["h1"])}</a></li>' for x in guides)
                + "".join(f'<li>Term: <a href="/glossary#{i}">{escape(t)}</a></li>' for i, t, _, _ in terms) + "</ul>")
        if guide:
            body.append(f'<p class="seo-meta">Last updated {CONTENT_UPDATED_TEXT}. Worked-example numbers are produced by the '
                        'SK Stat engine from the built-in sample, not typed by hand.</p>')
        aka = ALSO_CALLED.get(mid, [])
        title, desc = META.get(mid) or (f"{m['name']}: Free Online Calculator",
                                        f"{m['name']} online, free: {m['desc']}"
                                        + (f" Also: {', '.join(aka[:3])}." if aka else ""))
        return self._page(f"/analyses/{mid}", title, desc,
                          "\n".join(body),
                          [("Home", "/"), ("Analyses", "/analyses"), (g, f"/analyses/section/{group_slug(g)}"),
                           (m["name"], None)], g, extra_ld=[faq_ld(qa)] if qa else None, cta_mid=mid)
