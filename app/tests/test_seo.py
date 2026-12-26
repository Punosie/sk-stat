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
    ym = float(np.mean([float(v) for line in gp.fields["data"].split("\n\n")[-1].splitlines() for v in line.split("\t")]))
    assert gp.raw("Variability", "Yield", "GCV (%)") == pytest.approx(np.sqrt(vg) / ym * 100, rel=2e-4)
    assert gp.raw("Variability", "Yield", "GA (5%)") == pytest.approx(2.06 * np.sqrt(vp_) * vg / vp_, rel=2e-4)

    pw = Example("power")
    assert pw.raw("Power by number", "11", "Noncentrality λ") == pytest.approx(11 * 9 ** 2 / 2 / 5.4 ** 2, rel=1e-4)
    assert pw.raw("Power by number", "11", "Error df") == 5 * 10

    sv = Example("survival")
    assert sv.raw("Kaplan-Meier estimate — Maintained", "9", "Survival") == pytest.approx(1 - 1 / 11, abs=5e-5)


# ------------------------------------------------------------------ every indexed page (phases 3 and 4)
from content_compare import COMPARE, USE_CASES
from content_glossary import GLOSSARY
from content_guides import GUIDES


def _sitemap_paths(client):
    xml = client.get("/sitemap.xml").text
    return [p for p in re.findall(r"<loc>https?://[^/]+(/[^<]*)</loc>", xml)]


def test_sitemap_lists_new_pages_and_every_url_is_a_good_page(client):
    paths = _sitemap_paths(client)
    assert len(paths) == len(set(paths))
    need = ["/", "/analyses", "/faq", "/about", "/contact", "/validation", "/cite", "/changelog", "/glossary", "/guides",
            "/disclaimer"]
    need += [f"/guides/{g['slug']}" for g in GUIDES] + [f"/compare/{c['slug']}" for c in COMPARE]
    need += [f"/use-cases/{c['slug']}" for c in USE_CASES] + [f"/analyses/{m}" for m in IDS]
    assert [p for p in need if p not in paths] == []
    for path in paths:
        r = client.get(path)
        assert r.status_code == 200, path
        page = r.text
        if path in ("/disclaimer", "/terms", "/privacy", "/licenses"):
            continue                                       # legal pages are maintained separately
        assert page.count("<h1") == 1, path
        assert len(re.findall(r'<link rel="canonical" href="https?://[^"]+">', page)) == 1, path
        assert len(_title(page)) <= 60, (path, _title(page))
        assert len(_description(page)) <= 155, (path, len(_description(page)))
        assert "Results are provided as is" in page or path == "/", path
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        assert blocks, path
        for b in blocks:
            json.loads(b)                                  # valid JSON


def test_every_seo_page_has_organization_website_and_breadcrumbs(client):
    for path in ("/about", "/guides", f"/guides/{GUIDES[0]['slug']}", f"/compare/{COMPARE[0]['slug']}", "/analyses/rbd", "/glossary"):
        types = {b["@type"] for b in _ld_blocks(client.get(path).text)}
        assert {"Organization", "WebSite", "BreadcrumbList"} <= types, (path, types)


def test_guides_have_dated_structured_data_and_visible_faq(client):
    for g in GUIDES:
        page = client.get(f"/guides/{g['slug']}").text
        types = {b["@type"]: b for b in _ld_blocks(page)}
        art = types.get("Article")
        assert art and art["datePublished"] and art["dateModified"] and "FAQPage" in types, g["slug"]
        assert g["kind"] != "howto" or types["HowTo"]["step"], g["slug"]
        assert 40 <= len(g["intro"].split()) <= 60, (g["slug"], len(g["intro"].split()))
        assert "Worked example" in page or g.get("table"), g["slug"]
        assert "unavailable" not in page, g["slug"]
        visible = _text(page)
        for q in types["FAQPage"]["mainEntity"]:
            assert q["name"] in visible and q["acceptedAnswer"]["text"] in visible


def test_glossary_has_defined_terms_and_anchors(client):
    page = client.get("/glossary").text
    ld = next(b for b in _ld_blocks(page) if b["@type"] == "DefinedTermSet")
    assert len(ld["hasDefinedTerm"]) == len(GLOSSARY)
    for i, *_ in GLOSSARY:
        assert f'id="{i}"' in page
    for term in ("SE(m)", "C.D.", "C.V.", "LSD", "DMRT", "Tukey", "Satterthwaite", "GCV", "GCA"):
        assert term in _text(page)


def test_internal_links_resolve(client):
    paths = set(_sitemap_paths(client))
    anchors = {g[0] for g in GLOSSARY}
    for path in sorted(paths):
        if path in ("/disclaimer", "/terms", "/privacy", "/licenses"):
            continue
        page = client.get(path).text
        for href, frag in set(re.findall(r'href="(/[^"#?]*)(#[^"]*)?"', page)):
            if href.startswith("/static/") or href in ("/", ""):
                continue
            if href.startswith("/.well-known/") or href == "/llms.txt":     # machine files: not in the sitemap
                assert client.get(href).status_code == 200, (path, href)
                continue
            assert href in paths or href in ("/api/template", "/favicon.ico"), (path, href)
            if href == "/glossary" and frag:
                assert frag[1:] in anchors, (path, frag)


def test_llms_files_list_the_new_pages(client):
    for url in ("/llms.txt", "/llms-full.txt"):
        txt = client.get(url).text
        for needle in ("/about", "/validation", "/cite", "/guides/", "/compare/graphpad-prism-alternative", "/use-cases/", "/glossary"):
            assert needle in txt, (url, needle)


def test_footers_link_to_the_trust_pages(client):
    for path in ("/", "/analyses", "/about"):
        page = client.get(path).text
        for href in ("/guides", "/about", "/validation", "/cite"):
            assert f'href="{href}"' in page, (path, href)


def test_comparison_pages_state_independence_and_limits(client):
    for c in COMPARE:
        text = _text(client.get(f"/compare/{c['slug']}").text)
        assert "not affiliated" in text and "does not" in text
        assert not re.search(r"\b(worse|inferior|bad|terrible)\b", text, re.I)


def test_validation_table_rows_name_existing_test_files():
    from pathlib import Path

    from content_pages import VALIDATION
    tests = Path(__file__).parent
    for *_, ref in VALIDATION:
        for part in ref.split(";"):
            fname, _, names = part.partition(":")
            path = tests / fname.strip()
            assert path.exists(), part
            src = path.read_text(encoding="utf-8")
            for name in re.findall(r"test_\w+", names):
                assert f"def {name}" in src, (fname, name)


def test_no_page_links_the_owners_github(client):
    """The site never links the owner's GitHub (third-party attributions on /licenses point elsewhere)."""
    paths = set(_sitemap_paths(client)) | {"/", "/llms.txt", "/llms-full.txt"}
    for path in sorted(paths):
        r = client.get(path)
        assert r.status_code == 200, path
        assert "github.com/punosie" not in r.text.lower(), path


def test_head_matches_get_with_empty_body(client):
    for path in ("/", "/analyses/anova-one-way", "/sitemap.xml", "/robots.txt", "/about"):
        got = client.get(path)
        head = client.head(path)
        assert head.status_code == got.status_code, path
        assert head.content == b"", path
        assert head.headers["content-type"] == got.headers["content-type"], path


def test_sitemap_has_real_lastmod_dates(client):
    xml = client.get("/sitemap.xml").text
    dates = re.findall(r"<lastmod>(\d{4}-\d{2}-\d{2})</lastmod>", xml)
    assert dates and len(dates) == xml.count("<url>")
    assert not any(d.startswith("2018-") for d in dates)


def test_cdn_cache_header_only_on_pages(client):
    for path in ("/", "/analyses", "/sitemap.xml", "/robots.txt", "/llms.txt"):
        assert "s-maxage=86400" in client.get(path).headers["cache-control"], path
    assert "s-maxage" not in client.get("/api/version").headers.get("cache-control", "")
    assert "s-maxage" not in client.get("/analyses/no-such-page").headers.get("cache-control", "")


def test_retired_opstat_comparison_redirects_home(client):
    r = client.get("/compare/opstat-alternative", follow_redirects=False)
    assert r.status_code == 301 and r.headers["location"] == "/"


def test_no_opstat_in_sitemap_llms_or_home(client):
    for url in ("/sitemap.xml", "/llms.txt", "/llms-full.txt"):
        assert "opstat" not in client.get(url).text.lower(), url
    home = client.get("/").text.replace("opstat-", "")          # the opstat-* localStorage keys are internal names
    assert "OPSTAT" not in home.upper()


@pytest.mark.parametrize("mid", ["rbd", "factorial", "mannwhitney", "t2"])
def test_analysis_page_links_to_example_and_wizard(client, mid):
    page = client.get(f"/analyses/{mid}").text
    assert f'href="/#{mid}?example=1"' in page
    assert "Open this example in SK Stat" in page
    assert 'href="/#which-test"' in page and "Not sure which test?" in page


def test_seo_pages_have_theme_toggle_feedback_and_closing_cta(client):
    page = client.get("/analyses/rbd").text
    assert 'id="seoThemeBtn"' in page and 'aria-label="Theme: system"' in page
    assert 'class="fb-btn" href="/contact"' in page
    assert 'class="btn" href="/#rbd">Run ' in page and "Ready to run it on your own data?" in page
    assert 'class="seo-cta-mascot"' in page
    assert page.index('class="seo-cta"') < page.index('class="seo-disclaimer"') < page.index("</article>")
    faq = client.get("/faq").text
    assert 'id="seoThemeBtn"' in faq and 'class="fb-btn" href="/contact"' in faq
    assert 'class="btn" href="/">Open SK Stat</a>' in faq


def test_seo_js_is_served_and_loaded_without_inline_script(client):
    r = client.get("/static/seo/seo.js")
    assert r.status_code == 200 and "javascript" in r.headers["content-type"]
    assert "opstat-theme" in r.text
    page = client.get("/faq").text
    assert '<script src="/static/seo/seo.js?v=' in page and " defer></script>" in page


def test_every_page_type_declares_search_friendly_icons():
    """Google wants a stable icon URL at least 48 px; every page type declares the same set."""
    from fastapi.testclient import TestClient
    from server import app

    c = TestClient(app)
    for path in ("/", "/analyses/rbd", "/faq", "/about", "/no-such-page-for-icons"):
        html = c.get(path, headers={"accept": "text/html"}).text
        assert '<link rel="icon" href="/favicon.ico" sizes="48x48">' in html, path
        assert 'href="/static/icons/icon-192.png" sizes="192x192"' in html, path
        assert 'href="/static/logo.svg" type="image/svg+xml"' in html, path
    assert c.get("/favicon.ico").status_code == 200
    assert c.get("/static/icons/icon-192.png").status_code == 200
    manifest = c.get("/static/site.webmanifest").json()
    assert manifest["theme_color"] == "#0d3b2a" and manifest["background_color"] == "#eef3f0"


def test_home_is_server_rendered(client):
    """The landing page arrives as HTML, so it paints without layout shift and crawlers read it without JavaScript."""
    page = client.get("/").text
    assert '<body class="home">' in page and "{{home}}" not in page
    home = re.search(r'<section id="home"[^>]*>(.*?)</main>', page, re.S).group(1)
    assert "<h1>Agricultural statistics, from field plot to thesis table</h1>" in home
    assert f"All {len(IDS) - 1} analyses" in home          # the data converter is a tool, not an analysis
    for slug in ("experimental-designs", "plant-breeding-and-genetics", "non-parametric-tests"):
        assert f'href="#section/{slug}"' in home
    for mid in ("multichar", "rbd", "split"):
        assert f'href="#{mid}"' in home
    assert re.search(r'id="formCard"[^>]*hidden', page)                  # no "Loading analyses…" card on first paint


def test_module_catalogue_is_cacheable_per_version(client):
    from opstat_engine import __version__
    assert "max-age" in client.get(f"/api/modules?v={__version__}").headers.get("cache-control", "")
    assert "max-age" not in client.get("/api/modules?v=old").headers.get("cache-control", "")


@pytest.mark.parametrize("path", ["/", "/faq", "/analyses", "/analyses/rbd", "/terms", "/about"])
def test_every_page_has_the_grouped_footer(client, path):
    from site_footer import GROUPS
    page = client.get(path).text
    foot = re.search(r'<footer class="site-foot[^"]*">(.*?)</footer>', page, re.S).group(1)
    assert [t for t, _ in GROUPS] == re.findall(r'<p class="sf-h"[^>]*>(.*?)</p>', foot)
    for _, links in GROUPS:
        for href, _label in links:
            assert f'href="{href}"' in foot, (path, href)
    assert "Shubhankar Kaushik &amp; Shashank Kaushik" in foot
    assert "Drafts are kept" not in foot and "data-forget" not in foot


@pytest.mark.parametrize("host", ["sk-stat.vercel.app", "skstat.vercel.app"])
def test_bing_verification_file_answers_on_every_host(client, host):
    r = client.get("/BingSiteAuth.xml", headers={"host": host}, follow_redirects=False)
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/xml")
    assert re.search(r"<user>[0-9A-F]{32}</user>", r.text)
    assert client.get("/faq", headers={"host": "skstat.vercel.app"}, follow_redirects=False).status_code == 301


@pytest.mark.parametrize("path", ["/analyses/rbd", "/faq", "/analyses/section/experimental-designs", "/guides"])
def test_content_pages_have_their_own_share_image(client, path):
    page = client.get(path).text
    img = re.search(r'<meta property="og:image" content="([^"]+)">', page).group(1)
    assert f"/og{path}.png?v=" in img
    assert re.search(r'<meta name="twitter:image" content="[^"]*/og' + re.escape(path), page)
    r = client.get(img.split("sk-stat.vercel.app", 1)[-1])
    assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    assert r.content[:8] == b"\x89PNG\r\n\x1a\n"
    import io

    from PIL import Image
    assert Image.open(io.BytesIO(r.content)).size == (1200, 630)


def test_share_images_exist_only_for_real_pages(client):
    for bad in ("/og/anything-you-like.png", "/og/analyses/nope.png", "/og/faq.jpg", "/og/analyses/rbd"):
        assert client.get(bad).status_code == 404, bad


def test_footer_share_link_opens_whatsapp_with_the_page(client):
    from urllib.parse import unquote
    for path in ("/", "/analyses/rbd", "/terms"):
        page = client.get(path).text
        href = html.unescape(re.search(r'<a class="sf-share" href="([^"]+)"', page).group(1))
        assert href.startswith("https://api.whatsapp.com/send?text=")      # wa.me only redirects (302) here
        assert 'rel="nofollow noopener"' in re.search(r'<a class="sf-share"[^>]*>', page).group(0)
        want = "/analyses/rbd" if path == "/analyses/rbd" else "/"
        assert unquote(href).endswith("sk-stat.vercel.app" + want), unquote(href)


def test_faq_answers_open_with_the_formula():
    from seo_content import FAQ
    qs = {q: a for q, a in FAQ}
    assert len(FAQ) >= 20 and len(qs) == len(FAQ)
    assert "SE(d) = √(2·EMS/r)" in qs["What is the difference between SE(m) and SE(d)?"]
    assert "C.V. (%) = √EMS ÷ grand mean × 100" in qs["How is the coefficient of variation (C.V.) calculated in a field experiment?"]
    assert "k = 2.06" in qs["How are heritability and genetic advance calculated?"]


def test_no_orphan_pages(client):
    """Every sitemap page is linked from at least one other page (the footer, the home page or a hub)."""
    paths = set(_sitemap_paths(client))
    linked = set()
    for path in paths:
        linked |= {h for h in re.findall(r'href="(/[^"#?]*)', client.get(path).text) if h != path}
    linked |= set(re.findall(r'href="(/[^"#?]*)', client.get("/").text))
    assert paths - linked - {"/"} == set()


@pytest.mark.parametrize("path", ["/", "/analyses/rbd", "/faq", "/guides", "/terms"])
def test_fonts_preloaded_to_avoid_layout_shift(client, path):
    page = client.get(path).text
    for font in ("SourceSans3.woff2", "AnekLatin.woff2"):
        assert re.search(rf'<link rel="preload" href="/static/fonts/{font}" as="font" type="font/woff2" crossorigin>', page)
    css = client.get("/static/app.css").text
    assert '"Source Fallback"' in css and "size-adjust" in css


def test_section_pages_are_not_thin(client):
    from seo_pages import group_slug
    for g in {m["group"] for m in catalog()}:
        page = client.get(f"/analyses/section/{group_slug(g)}").text
        article = re.search(r'<article class="legal-doc seo-doc">(.*?)</article>', page, re.S).group(1)
        words = len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", article)))
        assert words >= 250, (g, words)


@pytest.mark.parametrize("slug", ["terms", "privacy", "disclaimer", "licenses"])
def test_legal_pages_have_social_tags(client, slug):
    page = client.get(f"/{slug}").text
    for tag in ("og:title", "og:description", "og:image", "og:url", "twitter:card"):
        assert re.search(rf'<meta (property|name)="{tag}" content="[^"{{}}]+">', page), (slug, tag)
    assert re.search(rf'<meta property="og:url" content="https?://[^"]+/{slug}">', page)


def test_trailing_slash_moves_permanently(client):
    r = client.get("/analyses/", follow_redirects=False)
    assert r.status_code == 308 and r.headers["location"] == "/analyses"
    r = client.get("/faq/?x=1", follow_redirects=False)
    assert r.status_code == 308 and r.headers["location"] == "/faq?x=1"
    assert client.get("/", follow_redirects=False).status_code == 200


def test_brand_link_name_matches_its_text(client):
    page = client.get("/").text
    brand = re.search(r'<a class="brand"[^>]*>', page).group(0)
    assert 'href="/"' in brand and "aria-label" not in brand


@pytest.mark.parametrize("path,bundle", [("/", "app"), ("/analyses/rbd", "page"), ("/faq", "page"), ("/terms", "legal")])
def test_one_stylesheet_per_page(client, path, bundle):
    page = client.get(path).text
    sheets = re.findall(r'<link rel="stylesheet" href="([^"]+)">', page)
    assert len(sheets) == 1 and sheets[0].startswith(f"/assets/{bundle}.css?v="), sheets
    r = client.get(sheets[0])
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/css")
    assert "immutable" in r.headers["cache-control"]
    assert "/*" not in r.text and "\n" not in r.text


def test_css_bundle_keeps_every_rule(client):
    import server
    for name, files in server.CSS_BUNDLES.items():
        src = re.sub(r"/\*.*?\*/", "", "".join((server.ROOT / "static" / f).read_text(encoding="utf-8") for f in files),
                     flags=re.S)
        assert _squash(src) == _squash(server.css_bundle(name)), name
    assert client.get("/assets/nope.css").status_code == 404


def _squash(css):
    return re.sub(r"\s", "", css).replace(";}", "}")


def test_legal_pages_have_their_own_descriptions(client):
    seen = set()
    for slug in ("terms", "privacy", "disclaimer", "licenses"):
        page = client.get(f"/{slug}").text
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]+)">', page).group(1))
        assert 110 <= len(desc) <= 160, (slug, len(desc))           # Ahrefs flags < 110 as "too short"
        assert desc not in seen
        seen.add(desc)
        og = re.search(r'<meta property="og:description" content="([^"]+)">', page).group(1)
        assert html.unescape(og) == desc


def test_no_links_to_known_redirects(client):
    """Ahrefs 'page has links to redirect': link to the final address, not one that answers 3xx."""
    for path in [p for p in _sitemap_paths(client)] + ["/"]:
        page = client.get(path).text
        for bad in ("https://wa.me/", "github.com/encode/"):
            assert bad not in page, (path, bad)


ARTICLE_PAGES = ["/validation", "/cite", "/glossary", "/compare/graphpad-prism-alternative",
                 "/compare/free-spss-alternative", "/guides/rbd-anova-step-by-step"]


@pytest.mark.parametrize("path", ARTICLE_PAGES)
def test_article_pages_have_article_schema_and_dates(client, path):
    """Ahrefs: 'article page missing Article schema' and 'missing machine-readable dates'."""
    page = client.get(path).text
    art = next(b for b in _ld_blocks(page) if b["@type"] == "Article")
    assert art["headline"] and len(art["headline"]) <= 110 and art["author"] and art["publisher"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", art["datePublished"]) and art["dateModified"] >= art["datePublished"]
    assert art["mainEntityOfPage"].endswith(path)
    assert re.search(rf'<time datetime="{art["dateModified"]}">', page)


def test_every_page_has_at_least_two_internal_links_in(client):
    """Ahrefs: 'page has only one dofollow incoming internal link' (footer links aside, count body links)."""
    from collections import Counter

    from site_footer import GROUPS
    footer = {h for _, links in GROUPS for h, _ in links}
    paths = set(_sitemap_paths(client))
    inbound = Counter()
    for path in paths | {"/"}:
        body = re.sub(r'<footer class="site-foot.*?</footer>', "", client.get(path).text, flags=re.S)
        for href in set(re.findall(r'href="(/[^"#?]*)', body)) - {path}:
            inbound[href] += 1
    thin = sorted(p for p in paths - footer - {"/"} if inbound[p] < 2)
    assert not thin, thin
