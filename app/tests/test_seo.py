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
