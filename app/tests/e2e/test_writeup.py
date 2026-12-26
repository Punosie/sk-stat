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


@pytest.mark.parametrize("mid,said", [("dunnett", "Dunnett's two-sided test"), ("contrasts", "The contrast Control vs rest was highly significant"),
                                      ("trend", "cubic equation"), ("ancova", "After adjustment for Plant stand"),
                                      ("repeated", "treatment × time interaction"), ("lattice", "alpha lattice"),
                                      ("ammi", "AMMI stability value"), ("gge", "which-won-where")])
def test_writeup_of_the_newer_analyses(app_page, mid, said):
    _open(app_page, mid)
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    app_page.locator('#out [data-act="writeup"]').click()
    expect(app_page.locator("#writeupText")).to_contain_text(said)
    expect(app_page.locator("#writeup")).to_contain_text("Verify these results")


def test_equation_keeps_its_digits_with_two_decimals(app_page):
    _open(app_page, "trend")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    app_page.locator('#out [data-act=decimals][data-d="2"]').click()
    app_page.locator('#out [data-act="writeup"]').click()
    text = app_page.locator("#writeupText")
    expect(text).to_contain_text("y = 24.3708 + 0.2695x − 0.00125x² + 1.2752e-06x³")
    expect(text).to_contain_text("F(4, 12) = 2655.90")
    expect(app_page.locator("#out table", has_text="Lack of fit F").first).to_contain_text("0.2478")
