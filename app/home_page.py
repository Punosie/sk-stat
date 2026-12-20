"""The landing page on '/', rendered on the server so the first paint is the final layout (no layout shift) and
search engines read the whole page without running JavaScript. app.js keeps this markup and reuses it whenever the
visitor comes back to the home page; it only swaps in the visitor's own drafts."""
from __future__ import annotations

import re
from html import escape

from modules import catalog

TEMPLATE_GROUP = "Data Sheet & Template"
POPULAR = ["multichar", "rbd", "factorial", "split", "oneway", "rsm"]

GROUP_ICON = {
    "Data Sheet & Template": '<rect x="4" y="4" width="16" height="16" rx="1.5"/><path d="M4 9h16M4 14.5h16M10 9v11"/>',
    "Basic Statistics": '<path d="M5 19V9M10 19V5M15 19v-7M20 19v-4"/>',
    "Experimental Designs": '<rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" '
                            'rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" '
                            'height="7" rx="1"/>',
    "Plant Breeding & Genetics": '<path d="M12 21V9M12 13c-3 0-5-2-5-5 3 0 5 2 5 5zM12 11c0-3 2-5 5-5 0 3-2 5-5 5z"/>',
    "Non-parametric Tests": '<path d="M4 18h16M6 15l3-5 3 3 4-7 2 3"/>',
    "Multivariate & Other": '<circle cx="8" cy="9" r="2.5"/><circle cx="16" cy="8" r="2"/><circle cx="12" cy="16" '
                            'r="3"/>',
    "Advanced Analysis & Graphs": '<path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-3"/>',
    "Planning, Simulation & 3D": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9zM12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
}
GROUP_DESC = {
    "Data Sheet & Template": "Bring data in any layout (Prism grouped table, characters side by side) into the standard "
                             "one-row-per-plot sheet that every design reads.",
    "Basic Statistics": "Describe your data and run the everyday tests: t-tests, chi-square, correlation, regression "
                        "and transformations.",
    "Experimental Designs": "ANOVA for field and lab trials — CRD, RBD, Latin square, factorial, split and strip plots, "
                            "pooled and augmented designs.",
    "Plant Breeding & Genetics": "Genetic parameters, correlations and path analysis, line × tester, diallel, stability, "
                                "D² clustering and generation means.",
    "Non-parametric Tests": "Tests that need no normal distribution: Mann-Whitney, Wilcoxon, Kruskal-Wallis and Friedman.",
    "Multivariate & Other": "Partial correlation, principal component analysis and probit analysis for LD50 / LC50.",
    "Advanced Analysis & Graphs": "Prism-style one- and two-way ANOVA with post-hoc tests, column statistics, outliers, "
                                  "dose-response and survival curves.",
    "Planning, Simulation & 3D": "Plan a trial before sowing: response surfaces in 3D, randomized field layouts and the "
                                 "replications you need.",
}

TEMPLATE_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="1.5"/>'
                 '<path d="M4 9h16M10 9v11"/></svg>')
_BODY = "M32 23C45 23 51 32 50 41C49 51 42 56 32 56C22 56 15 51 14 41C13 32 19 23 32 23Z"
_L1 = "M32 24C24 25 15 21 14 12C23 10 31 15 32 24Z"
_L2 = "M32 24C32 15 39 8 49 9C50 19 42 25 32 24Z"
MASCOT_HAPPY = (
    '<svg class="mascot lg" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    f'<g fill="#fdfbe8" stroke="#fdfbe8" stroke-width="7" stroke-linejoin="round"><path d="{_BODY}"/><path d="{_L1}"/>'
    f'<path d="{_L2}"/></g>'
    f'<path d="{_BODY}" fill="#b6f24a" stroke="#14532d" stroke-width="2.600" stroke-linejoin="round"/>'
    f'<g fill="#5bd16a" stroke="#14532d" stroke-width="2.600" stroke-linejoin="round"><path d="{_L1}"/>'
    f'<path d="{_L2}"/></g>'
    '<g fill="#14532d"><circle cx="25" cy="40" r="3.200"/><circle cx="39" cy="40" r="3.200"/></g>'
    '<g fill="#fdfbe8"><circle cx="26" cy="38.800" r="1.100"/><circle cx="40" cy="38.800" r="1.100"/></g>'
    '<path d="M28.500 46.500Q32 50.500 35.500 46.500" fill="none" stroke="#14532d" stroke-width="2.400" '
    'stroke-linecap="round"/>'
    '<g fill="#ff5fa2" opacity=".85"><ellipse cx="20.500" cy="46" rx="3" ry="2.100"/>'
    '<ellipse cx="43.500" cy="46" rx="3" ry="2.100"/></g></svg>')


def esc(s: object) -> str:
    return escape(str(s), quote=True).replace("&#x27;", "&#39;")


def group_slug(g: str) -> str:
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", g.lower().replace("&", "and")))


def _icon(group: str) -> str:
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{GROUP_ICON.get(group, GROUP_ICON["Basic Statistics"])}</svg>'


def module_card(m: dict) -> str:
    desc = m["desc"] if len(m["desc"]) <= 120 else m["desc"][:117] + "…"
    return (f'<a class="mod-card" href="#{esc(m["id"])}"><span class="mod-ic">{_icon(m["group"])}</span>'
            f'<span class="mod-txt"><b>{esc(m["name"])}</b><small>{esc(desc)}</small></span></a>')


def _count(n: int) -> str:
    return f"{n} analysis" if n == 1 else f"{n} analyses"


def home_html() -> str:
    mods = catalog()
    by_id = {m["id"]: m for m in mods}
    groups = list(dict.fromkeys(m["group"] for m in mods))
    popular = "".join(module_card(by_id[i]) for i in POPULAR if i in by_id)
    cats = "".join(
        f'<a class="cat-card" href="#section/{group_slug(g)}"><span class="cat-ic">{_icon(g)}</span>'
        f'<span class="cat-txt"><b>{esc(g)}</b><small>{esc(GROUP_DESC.get(g, ""))}</small>'
        f'<span class="cat-more">{_count(sum(m["group"] == g for m in mods))} →</span></span></a>'
        for g in groups)                     # every section, so the cards add up to the "Browse all" count
    return f"""
    <div class="hero">
      <div class="hero-text">
        <p class="eyebrow">Free · No login · Nothing stored on our servers</p>
        <h1>Statistics for agricultural research</h1>
        <p class="lead">ANOVA, C.D. and thesis-ready tables for every common field design — in seconds.</p>
        <div class="hero-search">
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
          <input id="homeSearch" type="search" placeholder="What do you want to analyse?  e.g. split plot, heritability, t-test"
            aria-label="Search analyses" autocomplete="off">
        </div>
        <div id="homeResults" class="home-results" hidden></div>
        <div class="hero-actions">
          <a class="btn" href="#multichar">Start analysing</a>
          <a class="btn ghost" href="#which-test">Not sure which test?</a>
          <a class="btn ghost" href="#examples">Example gallery</a>
          <button type="button" class="btn ghost" data-home="browse">Browse all {len(mods)} analyses</button>
        </div>
      </div>
      <div class="hero-art" aria-hidden="true"><div class="hero-3d"><canvas id="heroCanvas"></canvas>
        <span class="hero-chip c1"><b>p</b> &lt; 0.0001</span>
        <span class="hero-chip c2"><b>R²</b> 0.97</span>
        <span class="hero-chip c3"><b>C.D.</b> (5%) 1.48</span></div></div>
    </div>
    <section class="home-sec tpl-card">
      <div class="tpl-txt"><h2>One data sheet for the whole thesis</h2>
        <p>Enter data once, one row per plot: factor columns, <b>Replication</b>, then one column per character — the
          indexed layout GraphPad Prism imports. The designs (CRD, RBD, factorial, split, strip, split-split), the quick paste,
          genetic parameters, correlations, path analysis, D², stability and the pooled analysis read it directly, and
          <a href="#thesis">Thesis set</a> runs ANOVA, genetic parameters, correlations and path in one go. Have it as a Prism grouped table instead? Convert it in one step.</p></div>
      <div class="tpl-actions"><a class="btn" href="/api/template" download>{TEMPLATE_ICON}Download Excel template</a>
        <a class="btn ghost" href="#template">See the template</a>
        <a class="btn ghost" href="#convert">Convert my data</a></div>
    </section>
    <section class="home-sec tone-recent"><h2>Continue where you left off <span class="sec-tag">Your drafts</span></h2>
      <div id="homeRecent"><div class="empty-state">{MASCOT_HAPPY}<div><b>Nothing here yet</b>
        <p>Pick an analysis below. Your unfinished drafts wait here, saved only in this browser.</p></div></div></div>
      <p class="drafts-note">Drafts are kept in this browser only. On a shared or lab computer, use
        <button type="button" class="link-btn" data-forget>Forget my data</button> when you finish.</p></section>
    <section class="home-sec tone-popular"><h2>Popular analyses <span class="sec-tag">Most used</span></h2>
      <div class="mod-grid">{popular}</div></section>
    <section class="home-sec tone-all" id="allAnalyses"><h2>All analyses <span class="sec-tag">By section</span></h2>
      <div class="cat-grid">{cats}</div></section>
    <section class="home-sec"><h2>How it works</h2>
      <ol class="how">
        <li><b>Enter your data</b><span>Paste cells from Excel, upload a CSV / Excel file, or drop it on the data box.</span></li>
        <li><b>Analyse</b><span>Pick the design and options; the layout and mistakes are flagged before you run it.</span></li>
        <li><b>Export</b><span>Thesis-ready tables and graphs to Excel, PDF, CSV, SVG or PNG — or copy into Word.</span></li>
      </ol></section>
"""
