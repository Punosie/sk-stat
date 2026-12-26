"""Where the page lands after Analyse, the first help line, and the size of the info buttons (v0.6.1)."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


@pytest.mark.parametrize("size", [(390, 844), (1366, 768)])
def test_results_title_lands_below_the_top_bar(app_page, size):
    app_page.set_viewport_size({"width": size[0], "height": size[1]})
    app_page.evaluate("location.hash = 'splitsplit'")
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    app_page.wait_for_function(
        """() => { const y = scrollY; return new Promise(r => setTimeout(() => r(y > 0 && y === scrollY), 150)); }""")
    title, bar = app_page.evaluate("""() => [document.querySelector('#out h2').getBoundingClientRect().top,
        document.querySelector('.topbar').getBoundingClientRect().bottom]""")
    assert bar <= title < size[1] / 2


def test_first_help_line_is_a_whole_sentence_everywhere(app_page):
    bad = app_page.evaluate("""async () => {
        const mods = (await (await fetch('/api/modules')).json());
        const list = Array.isArray(mods) ? mods : mods.modules;
        return list.filter(m => m.help).map(m => [m.id, firstSentence(m.help)])
          .filter(([, s]) => !/\\.$/.test(s) || s.split('(').length !== s.split(')').length || /e\\.g\\.$/.test(s));
    }""")
    assert not bad


def test_info_buttons_are_large_enough_to_click(app_page):
    app_page.evaluate("location.hash = 'rbd'")
    btn = app_page.locator("#formCard .info-btn").first
    expect(btn).to_be_visible()
    size = btn.evaluate("b => b.getBoundingClientRect().width - 2 * parseFloat(getComputedStyle(b, '::after').top)")
    assert size >= 24
