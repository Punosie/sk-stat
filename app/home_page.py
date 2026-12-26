"""The landing page on '/', rendered on the server so the first paint is the final layout (no layout shift) and
search engines read the whole page without running JavaScript. app.js keeps this markup and reuses it whenever the
visitor comes back to the home page; it only swaps in the visitor's own drafts."""
from __future__ import annotations

import re
from html import escape

from content_pages import VALIDATION
from modules import BY_ID, catalog
from opstat_engine import writeup

TEMPLATE_GROUP = "Data Sheet & Template"

# "What do you have?": the four ways in, each with the analyses people reach for first
WAYS = [
    ("A field or lab trial", ["rbd", "crd", "factorial", "split", "multichar"]),
    ("Groups to compare", ["t2", "tpaired", "oneway", "kruskal", "chisq"]),
    ("Breeding material", ["genparam", "gcorr", "path", "lxt", "stability"]),
    ("A trial still to plan", ["layout", "power", "rsm", "trend"]),
]
# rows of the /validation table shown as proof on the home page (matched by the start of the "Analysis" text)
PROOF = ["Split plot ANOVA", "One-way ANOVA with Tukey", "Kruskal-Wallis", "Line x tester with parents", "Four-parameter logistic"]
# where each treatment sits in the drawn field: an illustration, the example itself has no field map
FIELD = [[2, 0, 3, 1, 4], [4, 3, 0, 2, 1], [1, 2, 4, 3, 0]]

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


def _shade(v: float, lo: float, hi: float) -> tuple[str, str]:
    """Plot colour for a value (pale straw to deep green, as in a yield map) and the text colour that reads on it."""
    stops = [(246, 236, 190), (166, 205, 130), (62, 150, 92), (14, 84, 52)]
    t = (v - lo) / (hi - lo or 1) * (len(stops) - 1)
    k = min(int(t), len(stops) - 2)
    rgb = [x + (y - x) * (t - k) for x, y in zip(stops[k], stops[k + 1])]
    if _lum(rgb) >= .25:                        # dark text reads on the pale half
        return _hex(rgb), "#13251d"
    while 1.05 / (_lum(rgb) + .05) < 4.6:        # the middle greens go a shade darker, so white text reads on them
        rgb = [c * .97 for c in rgb]
    return _hex(rgb), "#ffffff"


def _hex(rgb: list[float]) -> str:
    return "#" + "".join(f"{round(c):02x}" for c in rgb)


def _lum(rgb: list[float]) -> float:
    """Relative luminance (WCAG)."""
    return sum(w * (c / 255 / 12.92 if c / 255 <= .03928 else ((c / 255 + .055) / 1.055) ** 2.4)
               for w, c in zip((.2126, .7152, .0722), rgb))


def example() -> dict:
    """The built-in RBD example, run through the engine: every number on the home page comes from here."""
    fields = {f["name"]: f.get("default") or "" for f in BY_ID["rbd"]["fields"]}
    out = BY_ID["rbd"]["run"](fields).to_dict()
    tables = {s["heading"]: s for s in out["sections"] if s["type"] == "table"}
    groups = next(s for h, s in tables.items() if h.startswith("Mean comparison"))
    se = dict(zip(tables["SE and C.D."]["columns"], tables["SE and C.D."]["rows"][0]))
    general = dict(zip(tables["General"]["columns"], tables["General"]["rows"][0]))
    plots = [[float(x) for x in line.split()] for line in str(fields["data"]).strip().splitlines()]
    return {"anova": tables["ANOVA"], "means": groups["rows"], "plots": plots, "sem": se["SE(m) \u00b1"], "sed": se["SE(d)"],
            "cd": se["C.D. (5%)"], "cv": general["C.V. (%)"], "writeup": writeup.build(out)["blocks"][0]["paragraphs"]}


def _plan(ex: dict) -> str:
    plots, means = ex["plots"], ex["means"]
    flat = [v for row in plots for v in row]
    lo, hi = min(flat), max(flat)
    blocks = ""
    for b, order in enumerate(FIELD):
        cells = ""
        for j, t in enumerate(order):
            bg, fg = _shade(plots[t][b], lo, hi)
            cells += (f'<span class="plot" data-t="T{t + 1}" style="--k:{b * 5 + j};background:{bg};color:{fg}"><b>T{t + 1}</b>'
                      f'<small>{plots[t][b]:.1f}</small></span>')
        blocks += f'<div class="plan-block"><span><i>Block </i>{b + 1}</span>{cells}</div>'
    rows = ""
    for name, mean, letter in means:
        vals = plots[int(name[1:]) - 1]
        say = (f"{name}: plots {', '.join(f'{v:.1f}' for v in vals)}. Mean {mean:.2f}, group {letter}.")
        rows += (f'<li><button type="button" data-t="{name}" data-say="{esc(say)}" aria-pressed="false"><b>{name}</b>'
                 f'<span class="bar" style="width:{mean / means[0][1] * 100:.1f}%;background:{_shade(mean, lo, hi)[0]}"></span>'
                 f'<span class="num">{mean:.2f}</span><span class="let">{letter}</span></button></li>')
    top = means[0]
    alone = sum(top[2] == m[2] for m in means) == 1
    say = (f"{top[0]} has the highest mean{', above all the others' if alone else ''}. C.D. (5%) is {ex['cd']:.2f}: "
           "means that share a letter do not differ.")
    return f"""<div class="plan" id="plan">
        <div class="plan-field" aria-hidden="true">{blocks}</div>
        <ul class="plan-means" aria-label="Treatment means with letter groups">{rows}</ul>
        <p class="plan-say" id="planSay" data-say="{esc(say)}" aria-live="polite">{esc(say)}</p>
        <p class="plan-note">Example data; plot positions are drawn for illustration. <a href="#rbd?example=1">Open this example</a></p>
      </div>"""


def _bars(ex: dict) -> str:
    means, sem = ex["means"], ex["sem"]
    w, h, left, base, top = 520, 250, 34, 214, 22
    hi = 35
    y = lambda v: base - (base - top) * v / hi                       # noqa: E731
    out = "".join(f'<line x1="{left}" x2="{w}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="var(--line)"/>'
                  f'<text x="{left - 8}" y="{y(v) + 5:.1f}" text-anchor="end" font-size="14">{v}</text>' for v in (0, 10, 20, 30))
    slot = (w - left) / len(means)
    for i, (name, mean, letter) in enumerate(means):
        cx = left + slot * (i + .5)
        out += (f'<rect x="{cx - 26:.1f}" y="{y(mean):.1f}" width="52" height="{base - y(mean):.1f}" fill="var(--chart-bar)"/>'
                f'<path d="M{cx:.1f} {y(mean + sem):.1f}V{y(mean - sem):.1f}M{cx - 6:.1f} {y(mean + sem):.1f}h12M{cx - 6:.1f} {y(mean - sem):.1f}h12" '
                'stroke="var(--ink)" stroke-width="1.6" fill="none"/>'
                f'<text x="{cx:.1f}" y="{y(mean + sem) - 8:.1f}" text-anchor="middle" font-size="16" font-weight="700">{letter}</text>'
                f'<text x="{cx:.1f}" y="{base + 20}" text-anchor="middle" font-size="15">{name}</text>')
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Column chart of the five treatment means with standard errors and letter groups">'
            f'{out}<line x1="{left}" x2="{w}" y1="{base}" y2="{base}" stroke="var(--ink)" stroke-width="1.4"/></svg>')


def _thesis(ex: dict) -> str:
    a = ex["anova"]
    head = "".join(f'<th scope="col">{esc(c)}</th>' for c in a["columns"])
    rows = "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in r) + "</tr>" for r in a["rows"])
    means = "".join(f"<tr><td>{n}</td><td>{m:.2f}</td><td>{g}</td></tr>" for n, m, g in ex["means"])
    text = "".join(f"<p>{esc(p)}</p>" for p in ex["writeup"])
    return f"""<div class="thesis">
        <div><h3>Analysis of variance</h3>
          <div class="t-scroll scrollx"><table class="ruled"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>
          <h3>Treatment means</h3>
          <div class="t-scroll scrollx"><table class="ruled"><thead><tr><th scope="col">Treatment</th><th scope="col">Mean</th><th scope="col">Group</th></tr></thead>
            <tbody>{means}</tbody><tfoot><tr><td>SE(m) ±</td><td>{ex['sem']:.2f}</td><td></td></tr><tr><td>C.D. (5%)</td><td>{ex['cd']:.2f}</td><td></td></tr>
            <tr><td>C.V. (%)</td><td>{ex['cv']:.2f}</td><td></td></tr></tfoot></table></div></div>
        <div><h3>Graph with standard errors</h3>{_bars(ex)}
          <h3 style="margin-top:26px">Draft results paragraph</h3>{text}
          <a class="btn ghost" href="#rbd?example=1">Open this example</a></div>
      </div>"""


def _proof() -> str:
    rows = []
    for start in PROOF:
        v = next(v for v in VALIDATION if v[1].startswith(start))
        rows.append(f"<tr><td>{esc(v[1].split(' (R:')[0].split(' with parents')[0])}</td><td>{esc(v[2])}</td><td>{esc(v[3])}</td></tr>")
    return "".join(rows)


def home_html() -> str:
    mods = catalog()
    by_id = {m["id"]: m for m in mods}
    analyses = [m for m in mods if m["group"] != TEMPLATE_GROUP]      # the data converter is a tool, not an analysis
    n = len(analyses)
    ex = example()
    ways = "".join(
        f'<div class="way"><h3>{esc(title)}</h3><ul>' + "".join(
            f'<li><a href="#{i}"><b>{esc(by_id[i]["name"])}</b><span>{esc(by_id[i]["purpose"])}</span></a></li>' for i in ids)
        + "</ul></div>" for title, ids in WAYS)
    groups = list(dict.fromkeys(m["group"] for m in analyses))
    index = "".join(
        f'<section><h3><a href="#section/{group_slug(g)}">{esc(g)}</a></h3><ul>'
        + "".join(f'<li><a href="#{esc(m["id"])}">{esc(m["name"])}</a></li>' for m in analyses if m["group"] == g)
        + "</ul></section>" for g in groups)
    return f"""
    <div class="hero">
      <div class="hero-text">
        <h1>Agricultural statistics, from field plot to thesis table</h1>
        <p class="lead">Paste your data and get the ANOVA, C.D., C.V., letter groups and graphs, ready for Word or Excel.</p>
        <div class="hero-search">
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
          <input id="homeSearch" type="search" placeholder="Search {n} analyses, e.g. split plot, heritability"
            aria-label="Search analyses" autocomplete="off">
        </div>
        <div id="homeResults" class="home-results" hidden></div>
        <div class="hero-actions">
          <a class="btn lg" href="#start">Analyse my data</a>
          <a class="btn lg ghost" href="#which-test">Help me choose a test</a>
        </div>
        <p class="hero-free">Free, no login, nothing stored on our servers.</p>
      </div>
      {_plan(ex)}
    </div>
    <section class="home-sec tone-recent"><h2>Continue where you left off</h2>
      <div id="homeRecent"><div class="empty-state">{MASCOT_HAPPY}<div><b>Nothing here yet</b>
        <p>Your unfinished work waits here, saved only in this browser.</p></div></div></div>
      <p class="drafts-note">Drafts are kept in this browser only. On a shared or lab computer, use
        <button type="button" class="link-btn" data-forget>Forget my data</button> when you finish.</p></section>
    <section class="home-sec"><h2>What do you have?</h2>
      <p class="hs-lead">Start from your material. If two analyses look alike, the <a href="#which-test">test chooser</a> asks a few
        questions and picks one.</p>
      <div class="ways">{ways}</div></section>
    <section class="home-sec"><h2>What you get back</h2>
      <p class="hs-lead">This is the RBD example, exactly as SK Stat computes it. Copy any table into Word, or download the whole
        result as Word, Excel, CSV or PDF.</p>
      {_thesis(ex)}</section>
    <section class="home-sec proof">
      <div><h2>Checked against R and published examples</h2>
        <p>Results are tested against R, SciPy, statsmodels and published worked examples, and the tests run again on every
          change. The full list, with the data behind each check, is public.</p>
        <p>Testing lowers the chance of an error; it is not a guarantee. Check important results before you publish them.</p>
        <p><a href="/validation">See how results are checked</a></p><p><a href="/cite">How to cite SK Stat</a></p></div>
      <div class="t-scroll scrollx"><table class="ruled"><thead><tr><th scope="col">Analysis</th><th scope="col">Checked against</th><th scope="col">Data</th></tr></thead>
        <tbody>{_proof()}</tbody></table></div></section>
    <section class="home-sec"><h2 class="sr-only">Who it is for</h2><div class="who">
      <div><h3>For students</h3><p>Every analysis opens with a worked example, says in plain words what was significant, and design
        analyses can draft the results paragraph for you to check and edit.</p><p><a href="/use-cases/students-thesis">Using SK Stat for a thesis</a></p></div>
      <div><h3>For researchers</h3><p>Pooled trials, split plots with their own error terms, line × tester, AMMI and GGE. Graphs download as
        SVG or PNG for a paper.</p><p><a href="/use-cases/agronomy-field-trials">Field trials</a>, <a href="/use-cases/plant-breeding">plant breeding</a></p></div>
      <div><h3>For teachers and institutes</h3><p>Nothing to install and no accounts to create, so a class can start at once. A share link
        reopens the same data and analysis on another computer.</p><p><a href="#examples">Worked examples</a>, <a href="/guides">guides</a>, <a href="/glossary">glossary</a></p></div>
    </div></section>
    <section class="home-sec" id="allAnalyses"><h2>All {n} analyses</h2>
      <p class="hs-lead">Grouped as they are in the menu.</p>
      <div class="index">{index}</div></section>
    <section class="home-sec sheet">
      <div><h2>One data sheet for the whole thesis</h2>
        <p>Enter one row per plot, with a column for each character, and use the same sheet for every design.
          <a href="#thesis">Thesis set</a> runs the ANOVA, genetic parameters, correlations and path from it.</p></div>
      <div class="tpl-actions"><a class="btn ghost" href="/api/template" download>{TEMPLATE_ICON}Download Excel template</a>
        <a class="btn ghost" href="#convert">Convert my data</a></div>
    </section>
"""
