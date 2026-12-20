"""Share links, Back/Forward between analyses and result persistence across a reload."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def open_module(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)


def analyse(page):
    page.locator("#runBtn").click()
    expect(page.locator("#out h2")).not_to_be_empty()


def first_table(page):
    return page.locator("#out table").first.inner_text()


def test_share_link_reruns_the_same_analysis(app_page, live_server):
    app_page.evaluate("""() => { window.__copied = null; Object.defineProperty(navigator, 'clipboard',
        { value: { writeText: t => { window.__copied = t; return Promise.resolve(); } }, configurable: true }); }""")
    open_module(app_page, "rbd")
    analyse(app_page)
    table = first_table(app_page)
    app_page.locator('#out [data-act="share"]').click()
    app_page.locator("#shareOk").click()                       # the one-time note: the data travels inside the link
    expect(app_page.locator("#toast")).to_contain_text("Link copied")
    url = app_page.evaluate("window.__copied")
    assert "#rbd?s=" in url and len(url) < 16000

    page2 = app_page.context.new_page()
    errors = []
    page2.on("pageerror", lambda e: errors.append(str(e)))
    page2.goto(url)
    expect(page2.locator("#out h2")).not_to_be_empty()
    assert first_table(page2) == table
    assert "?s=" not in page2.url                      # cleaned from the address bar
    page2.close()
    assert not errors


def test_damaged_share_link_is_a_friendly_toast(app_page, live_server):
    app_page.goto(live_server + "/#rbd?s=zNOT-A-REAL-PAYLOAD")
    expect(app_page.locator("#toast")).to_contain_text("share link")
    expect(app_page.locator("#formCard h2")).to_have_text("RBD (One Factor)")


def test_back_returns_to_previous_analysis(app_page):
    app_page.locator("#navList .nav-item[data-id=rbd]").first.evaluate("e => e.click()")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "rbd")
    app_page.locator("#navList .nav-item[data-id=crd]").first.evaluate("e => e.click()")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "crd")
    app_page.go_back()
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "rbd")
    app_page.go_forward()
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "crd")
    app_page.go_back()
    app_page.go_back()                                  # back to the landing page
    expect(app_page.locator("#home")).to_be_visible()


def test_result_survives_reload_and_forget_clears_it(app_page):
    open_module(app_page, "rbd")
    analyse(app_page)
    table = first_table(app_page)
    app_page.reload()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    assert first_table(app_page) == table
    assert app_page.evaluate("Object.keys(sessionStorage).some(k => k.startsWith('opstat-last:'))")
    app_page.locator("[data-forget] >> visible=true").click()
    app_page.locator("[data-forget] >> visible=true").click()
    assert not app_page.evaluate("Object.keys(sessionStorage).some(k => k.startsWith('opstat-last:'))")


_BOMB_JS = """async () => {
  const raw = new TextEncoder().encode('{"data":"' + 'a'.repeat(5 * 1024 * 1024) + '"}');
  const bytes = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer());
  let bin = ''; bytes.forEach(b => { bin += String.fromCharCode(b); });
  return 'z' + btoa(bin).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
}"""


def test_oversized_and_bomb_share_payloads_show_the_friendly_toast(app_page):
    payload = app_page.evaluate(_BOMB_JS)
    assert len(payload) < 20000                          # small on the wire, 5 MB once inflated
    app_page.evaluate("p => { location.hash = '#rbd?s=' + p; }", payload)
    expect(app_page.locator("#toast")).to_contain_text("share link", timeout=10000)
    expect(app_page.locator("#out")).to_be_hidden()
    app_page.evaluate("() => { location.hash = '#crd'; }")
    app_page.evaluate("p => { location.hash = '#rbd?s=z' + p; }", "A" * 25000)    # longer than any real link
    expect(app_page.locator("#toast")).to_contain_text("share link", timeout=10000)


def test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(app_page):
    open_module(app_page, "rbd")
    mine = "1\t2\t3\n4\t5\t6\n7\t8\t10"
    app_page.locator("#f_data").fill(mine)
    app_page.wait_for_function("() => localStorage.getItem('opstat-draft:rbd') !== null")
    app_page.evaluate("() => { location.hash = '#rbd?example=1'; }")
    expect(app_page.locator("#out h2")).not_to_be_empty()
    assert app_page.locator("#f_data").input_value() != mine
    expect(app_page.locator("#toast")).to_contain_text("Restore my previous inputs")
    assert app_page.evaluate("localStorage.getItem('opstat-draft-backup:rbd')") is not None
    app_page.locator("#toast .toast-btn").click()
    assert app_page.locator("#f_data").input_value() == mine
