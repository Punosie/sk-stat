"""v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-20.md)."""
import pytest
from playwright.sync_api import expect
from test_tables_charts import SCALES, _sheet

pytestmark = pytest.mark.e2e

PHONE = {"width": 375, "height": 760}


def open_module(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)


def test_b1_analysis_opened_from_a_scrolled_home_starts_at_the_form(app_page):
    app_page.set_viewport_size(PHONE)
    card = app_page.locator("#home .mod-card").last
    card.scroll_into_view_if_needed()
    assert app_page.evaluate("scrollY") > 500
    card.click()
    expect(app_page.locator("#formCard h2")).to_be_visible()
    assert app_page.evaluate("scrollY") == 0
    assert app_page.locator("#formCard").bounding_box()["y"] >= 0


def test_u1_menu_button_on_the_phone_home_page(app_page):
    app_page.set_viewport_size(PHONE)
    expect(app_page.locator("body")).to_have_class("home")
    expect(app_page.locator("#menuBtn")).to_be_visible()
    app_page.locator("#menuBtn").click()
    expect(app_page.locator("#nav")).to_be_in_viewport()
    app_page.keyboard.press("Escape")
    app_page.set_viewport_size({"width": 1280, "height": 800})
    expect(app_page.locator("#menuBtn")).to_be_hidden()          # desktop home keeps its single-column layout


def test_u2_analyse_closes_the_example_toast(app_page):
    open_module(app_page, "rbd")
    app_page.locator('#modForm .actions [data-act="example-all"]').click()
    expect(app_page.locator("#toast")).to_contain_text("Example loaded")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    expect(app_page.locator("#toast")).to_be_hidden()


def test_u3_tabs_come_first_and_section_links_follow_the_tab(app_page):
    sheet = _sheet([("Irrigation", ["I1", "I2"]), ("Nitrogen", ["N1", "N2", "N3"])], 3, SCALES)
    open_module(app_page, "split")
    app_page.locator("#f_data").fill(sheet)
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    order = app_page.evaluate("""() => { const t = document.querySelector('#out .char-tabs'), c = document.querySelector('#out .toc');
        return !!(t && c && (t.compareDocumentPosition(c) & Node.DOCUMENT_POSITION_FOLLOWING)); }""")
    assert order, "the character tabs come before the section links"
    links = app_page.locator("#out .toc a")
    total = links.count()
    tabs = app_page.locator("#out .char-tab")
    first = list(SCALES)[0]
    tabs.nth(1).click()
    shown = app_page.locator("#out .toc a:visible").all_inner_texts()
    assert shown and len(shown) < total and all(t.startswith(first) for t in shown)
    tabs.nth(0).click()
    expect(app_page.locator("#out .toc a:visible")).to_have_count(total)


def test_u5_check_on_example_data_is_amber_with_clear_example(app_page):
    open_module(app_page, "split")
    app_page.locator("#f_a").fill(str(int(app_page.locator("#f_a").input_value() or 2) + 2))
    box = app_page.locator("#rowPreview")
    expect(box).to_have_class("row-preview warn soft")
    box.get_by_role("button", name="Clear example").click()
    expect(app_page.locator("#f_data")).to_have_value("")
    # the user's own data that does not fit is still an error
    app_page.locator("#f_data").fill("1 2 3\n4 5 6")
    app_page.locator("#f_a").fill("3")
    app_page.locator("#f_b").fill("3")
    expect(box).to_have_class("row-preview warn")


def test_d1_share_note_shows_once(app_page):
    app_page.evaluate("""() => { Object.defineProperty(navigator, 'clipboard',
        { value: { writeText: () => Promise.resolve() }, configurable: true }); }""")
    open_module(app_page, "rbd")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    app_page.locator('#out [data-act="share"]').click()
    expect(app_page.locator("#shareDlg")).to_be_visible()
    app_page.locator("#shareDlg").get_by_role("button", name="Cancel").click()
    expect(app_page.locator("#shareDlg")).to_be_hidden()
    expect(app_page.locator("#toast")).not_to_contain_text("Link copied")
    app_page.locator('#out [data-act="share"]').click()
    app_page.locator("#shareOk").click()
    expect(app_page.locator("#toast")).to_contain_text("Link copied")
    app_page.locator('#out [data-act="share"]').click()          # second time: no note
    expect(app_page.locator("#toast")).to_contain_text("Link copied")
    expect(app_page.locator("#shareDlg")).to_be_hidden()


def test_d2_drafts_section_only_with_drafts(app_page, live_server):
    section = app_page.locator("#home .tone-recent")
    expect(section).to_be_hidden()
    open_module(app_page, "rbd")
    app_page.locator("#f_data").fill("1 2 3\n4 5 6")
    app_page.wait_for_function("() => Object.keys(localStorage).some(k => k.startsWith('opstat-draft:'))")
    app_page.goto(live_server + "/")
    expect(section).to_be_visible()
    expect(app_page.locator("#homeRecent .mod-card")).to_have_count(1)
