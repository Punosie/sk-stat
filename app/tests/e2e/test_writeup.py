"""The Write-up button: draft thesis text appears under the results header and copies as plain text."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def test_writeup_appears_and_copies(app_page):
    app_page.evaluate("""() => { window.__copied = null; Object.defineProperty(navigator, 'clipboard',
        { value: { writeText: t => { window.__copied = t; return Promise.resolve(); } }, configurable: true }); }""")
    app_page.evaluate("id => { location.hash = id; }", "rbd")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "rbd")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    expect(app_page.locator("#writeup")).to_be_hidden()
    app_page.locator('#out [data-act="writeup"]').click()
    box = app_page.locator("#writeup")
    expect(box).to_be_visible()
    expect(box).to_contain_text("Write-up (draft)")
    expect(box).to_contain_text("Draft text")
    expect(box).to_contain_text("Treatments differed highly significantly")
    expect(box).to_contain_text("randomized block design (RBD) with 5 treatments and 3 replications")
    app_page.locator('#writeup [data-act="writeup-copy"]').click()
    expect(app_page.locator("#toast")).to_contain_text("Write-up copied")
    text = app_page.evaluate("window.__copied")
    assert text.startswith("Draft text") and "Gomez, K. A." in text and "F(4, 8) = 43.8155" in text
    app_page.locator('#out [data-act="writeup"]').click()          # a second click hides it again
    expect(box).to_be_hidden()


def _open(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)


def test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers(app_page):
    _open(app_page, "crd")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    _open(app_page, "rbd")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    _open(app_page, "crd")                                       # the CRD result is shown again from the session
    expect(app_page.locator("#out h2")).not_to_be_empty()
    app_page.locator('#out [data-act="writeup"]').click()
    box = app_page.locator("#writeup")
    expect(box).to_contain_text("completely randomized design (CRD)")
    expect(box).not_to_contain_text("randomized block design (RBD)")
    expect(box).to_contain_text("3 treatments")
