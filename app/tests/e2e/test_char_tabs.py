"""Multi-character results: one keyboard-accessible tab per character plus All."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def test_character_tabs_filter_sections(app_page):
    app_page.evaluate("() => { location.hash = 'multichar'; }")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "multichar")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    tabs = app_page.locator("#out [role=tab]")
    expect(tabs).to_have_count(3)                                   # All, Grain, Straw
    expect(app_page.locator("#out [role=tablist]")).to_be_visible()
    expect(app_page.locator("#out [role=tabpanel]")).to_be_visible()
    expect(tabs.nth(0)).to_have_attribute("aria-selected", "true")
    all_h3 = app_page.locator("#out .bento > section:visible h3").count()
    tabs.nth(1).click()
    expect(tabs.nth(1)).to_have_attribute("aria-selected", "true")
    heads = app_page.locator("#out .bento > section:visible h3").all_inner_texts()
    assert heads and all(h.startswith("Grain") for h in heads) and len(heads) < all_h3
    tabs.nth(1).focus()
    app_page.keyboard.press("ArrowRight")
    expect(tabs.nth(2)).to_have_attribute("aria-selected", "true")
    heads = app_page.locator("#out .bento > section:visible h3").all_inner_texts()
    assert heads and all(h.startswith("Straw") for h in heads)
    tabs.nth(0).click()
    assert app_page.locator("#out .bento > section:visible h3").count() == all_h3
    # the summary table across characters is on the All tab
    expect(app_page.locator("#out h3", has_text="Summary across characters")).to_be_visible()


def test_copy_all_follows_the_selected_character(app_page):
    app_page.evaluate("""() => {
      window.__clip = {};
      navigator.clipboard.writeText = async t => { window.__clip['text/plain'] = t; };
      navigator.clipboard.write = async items => {
        for (const it of items) for (const type of it.types) window.__clip[type] = await (await it.getType(type)).text();
      };
    }""")
    app_page.evaluate("() => { location.hash = 'multichar'; }")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "multichar")
    app_page.locator("#runBtn").click()
    tabs = app_page.locator("#out [role=tab]")
    expect(tabs).to_have_count(3)                                   # All, Grain, Straw
    copy = app_page.locator("#out [data-act=copy-all]")

    def copied():
        app_page.evaluate("() => { window.__clip = {}; }")
        copy.click()
        app_page.wait_for_function("() => window.__clip['text/plain']")
        return app_page.evaluate("() => window.__clip")

    everything = copied()["text/plain"]
    assert "Grain: ANOVA" in everything and "Straw: ANOVA" in everything

    tabs.nth(1).click()
    expect(copy).to_have_text("Copy Grain")
    clip = copied()
    text, html = clip["text/plain"], clip.get("text/html", "")
    assert "Grain: ANOVA" in text and "Straw:" not in text
    assert "Grain: ANOVA" in html and "Straw:" not in html
    assert "verify before" in text.lower()                         # the notice travels with the copy
    assert "undefined" not in text

    tabs.nth(0).click()
    expect(copy).to_have_text("Copy all")
