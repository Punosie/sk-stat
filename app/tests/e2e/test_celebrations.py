"""v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def analyse(page, mid="rbd"):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)
    page.locator("#runBtn").click()
    expect(page.locator("#out h2")).not_to_be_empty()


def test_404_page_has_the_mascot_and_a_way_home(page, live_server):
    resp = page.goto(live_server + "/no-such-page")
    assert resp.status == 404
    expect(page.locator("svg.mascot")).to_be_visible()
    expect(page.get_by_role("link", name="Back to SK Stat")).to_have_attribute("href", "/")
    expect(page.get_by_role("link", name="Which test should I use?")).to_be_visible()


def test_api_404_stays_json(live_server):
    import urllib.error
    import urllib.request
    req = urllib.request.Request(live_server + "/api/nothing", headers={"Accept": "text/html"})
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(req)
    assert e.value.code == 404
    assert "application/json" in e.value.headers["content-type"]


def test_first_export_shows_thesis_ready_once(app_page):
    analyse(app_page)
    with app_page.expect_download():
        app_page.locator('#out [data-act="csv"]').click()
    expect(app_page.locator("#toast")).to_contain_text("Thesis-ready")
    assert app_page.evaluate("localStorage.getItem('opstat-celebrated')") == "true"
    with app_page.expect_download():
        app_page.locator('#out [data-act="csv"]').click()
    expect(app_page.locator("#toast")).to_contain_text("CSV downloaded")
    expect(app_page.locator("#toast")).not_to_contain_text("Thesis-ready")


def test_forget_my_data_resets_the_celebration(app_page):
    app_page.evaluate("localStorage.setItem('opstat-celebrated', 'true')")
    app_page.evaluate("() => { location.hash = 'rbd'; }")      # the home drafts section (and its link) shows only with drafts
    app_page.locator("[data-forget] >> visible=true").click()
    app_page.locator("[data-forget] >> visible=true").click()
    expect(app_page.locator("#toast")).to_contain_text("forgotten")
    assert app_page.evaluate("localStorage.getItem('opstat-celebrated')") is None
