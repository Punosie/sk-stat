"""Search-engine pages: titles and descriptions fit search results, META ids exist, every page is well formed."""
import html
import json
import re

import pytest

from modules import catalog
from seo_content import META, SECTION_META


def _title(page):
    return html.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1))


def _description(page):
    return html.unescape(re.search(r'<meta name="description" content="(.*?)">', page, re.S).group(1))


IDS = [m["id"] for m in catalog()]


def test_meta_ids_exist_in_catalog():
    assert set(META) <= set(IDS), sorted(set(META) - set(IDS))


def test_keyword_file_pages_have_meta():
    needed = ("mannwhitney transform gcorr lxt power rbd crd split strip splitsplit factorial genparam path diallel "
              "stability oneway twoway survival probit doseresp kruskal").split()
    assert [i for i in needed if i not in META] == []


def test_section_meta_covers_every_group():
    assert {m["group"] for m in catalog()} <= set(SECTION_META)


@pytest.mark.parametrize("mid", IDS)
def test_analysis_page_title_and_description_lengths(client, mid):
    page = client.get(f"/analyses/{mid}").text
    assert len(_title(page)) <= 60, _title(page)
    assert 50 <= len(_description(page)) <= 155, _description(page)


def test_index_faq_and_section_titles(client):
    paths = ["/analyses", "/faq"] + [f"/analyses/section/{s}" for s in
                                     ("experimental-designs", "plant-breeding-and-genetics", "basic-statistics")]
    for path in paths:
        page = client.get(path).text
        assert len(_title(page)) <= 60, (path, _title(page))
        assert len(_description(page)) <= 155, path


def test_meta_titles_are_distinct():
    titles = [t for t, _ in META.values()]
    assert len(titles) == len(set(titles))


def test_home_head(client):
    page = client.get("/").text
    assert len(_title(page)) <= 60 and len(_description(page)) <= 155
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    types = {json.loads(b)["@type"] for b in blocks}
    assert {"WebApplication", "WebSite", "Organization"} <= types


def test_every_seo_page_carries_the_disclaimer_line(client):
    for path in ("/analyses", "/faq", "/analyses/rbd"):
        page = client.get(path).text
        assert "Results are provided as is" in page and 'href="/disclaimer"' in page


# ------------------------------------------------------------------ long-form analysis pages (phase 2)
import numpy as np
from scipy import stats

from seo_content import GUIDE
from seo_examples import Example


def _text(page):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)))


def _ld_blocks(page):
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]


def test_guide_ids_exist_and_cover_priority_pages():
    assert set(GUIDE) <= set(IDS)
    priority = ("mannwhitney transform gcorr lxt power rbd crd split splitsplit genparam probit oneway twoway kruskal "
                "survival").split()
    assert [i for i in priority if i not in GUIDE] == []


@pytest.mark.parametrize("mid", list(GUIDE))
def test_guide_page_structure(client, mid):
    g = GUIDE[mid]
    assert 40 <= len(g["intro"].split()) <= 60, len(g["intro"].split())
    page = client.get(f"/analyses/{mid}").text
    for heading in ("Formulas", "How to do it in SK Stat", "Worked example", "How to interpret the result", "Assumptions",
                    "Frequently asked questions"):
        assert f"<h2>{heading}</h2>" in page, heading
    assert page.count("<h1>") == 1
    faq = [b for b in _ld_blocks(page) if b["@type"] == "FAQPage"]
    assert len(faq) == 1 and 3 <= len(faq[0]["mainEntity"]) <= 5
    visible = _text(page)
    for q in faq[0]["mainEntity"]:                      # structured data only for content the visitor can see
        assert html.unescape(q["acceptedAnswer"]["text"]) in visible
        assert q["name"] in visible
    assert not re.search(r"\bnan\b", visible, re.I) and "<td>None</td>" not in page


def test_examples_match_independent_calculations():
    mw = Example("mannwhitney")
    x = [float(r.split("\t")[0]) for r in mw.fields["data"].splitlines()]
    y = [float(r.split("\t")[1]) for r in mw.fields["data"].splitlines()]
    ref = stats.mannwhitneyu(x, y, method="exact")
    assert mw.raw("Result", "", "U₁") == ref.statistic == 25
    assert mw.raw("Result", "", "p (exact)") == pytest.approx(ref.pvalue, abs=5e-4)

    kw = Example("kruskal")
    groups = [[float(v) for v in col] for col in zip(*[r.split("\t") for r in kw.fields["data"].splitlines()])]
    h = stats.kruskal(*groups)
    assert kw.raw("Result", "", "H (corrected)") == pytest.approx(h.statistic, abs=5e-4)
    assert kw.raw("Result", "", "p-value") == pytest.approx(h.pvalue, abs=5e-5)

    rbd = Example("rbd")
    ems, dfe = rbd.raw("ANOVA", "Error", "MSS"), rbd.raw("ANOVA", "Error", "df")
    assert rbd.raw("SE and C.D.", "Treatments", "C.D. (5%)") == pytest.approx(
        stats.t.ppf(0.975, dfe) * np.sqrt(2 * ems / 3), rel=2e-4)
    assert rbd.raw("SE and C.D.", "Treatments", "SE(m) ±") == pytest.approx(np.sqrt(ems / 3), rel=2e-4)

    tr = Example("transform", data="0\t5\n10\t25\n50\t75\n90\t100", kind="arcsine")
    out = np.array(tr.sec("Transformed data")["rows"], float)
    assert out == pytest.approx(np.degrees(np.arcsin(np.sqrt(np.array([[0, 5], [10, 25], [50, 75], [90, 100]]) / 100))),
                                abs=5e-5)

    gp = Example("genparam")
    mg, me = gp.raw("ANOVA", "Yield", "Genotypes"), gp.raw("ANOVA", "Yield", "Error")
    vg, vp_ = (mg - me) / 3, (mg - me) / 3 + me
    assert gp.raw("Variability", "Yield", "GCV (%)") == pytest.approx(np.sqrt(vg) / 30.15 * 100, rel=2e-4)
    assert gp.raw("Variability", "Yield", "GA (5%)") == pytest.approx(2.06 * np.sqrt(vp_) * vg / vp_, rel=2e-4)

    pw = Example("power")
    assert pw.raw("Power by number", "11", "Noncentrality λ") == pytest.approx(11 * 9 ** 2 / 2 / 5.4 ** 2, rel=1e-4)
    assert pw.raw("Power by number", "11", "Error df") == 5 * 10

    sv = Example("survival")
    assert sv.raw("Kaplan-Meier estimate — Maintained", "9", "Survival") == pytest.approx(1 - 1 / 11, abs=5e-5)
