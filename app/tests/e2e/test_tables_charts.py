"""v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a value axis, SE(m) bars and letter badges."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def texts(loc):
    return loc.evaluate_all("els => els.map(e => e.textContent.trim())")


def open_and_run(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)
    page.locator("#runBtn").click()
    expect(page.locator("#out h2")).not_to_be_empty()


def test_decimal_points_line_up_in_a_column(app_page):
    open_and_run(app_page, "rbd")
    anova = app_page.locator("#out .sec").first
    # the SS column mixes 4.9293 and 107.9907: the fraction parts all start at the same x
    xs = anova.locator("tbody tr td:nth-child(3) .nf").evaluate_all("els => els.map(e => Math.round(e.getBoundingClientRect().left * 10) / 10)")
    assert len(xs) >= 3 and len(set(xs)) == 1, xs
    # nothing is added to the digits: the cell text is exactly what the engine reported
    texts = anova.locator("tbody tr td:nth-child(3)").all_inner_texts()
    assert all(t.strip() == t and " " not in t for t in texts), texts
    assert "4.9293" in texts and "107.9907" in texts
    # "< 0.0001" and other text are left alone
    expect(anova.locator("td.pval.sig2")).to_have_text("< 0.0001")


def test_copied_tsv_is_unpadded(app_page):
    # capture what the Copy button hands to the clipboard (plain text and the HTML flavour)
    app_page.evaluate("""() => {
      window.__clip = {};
      navigator.clipboard.writeText = async t => { window.__clip.text = t; };
      navigator.clipboard.write = async items => {
        for (const it of items) for (const type of it.types) window.__clip[type] = await (await it.getType(type)).text();
      };
    }""")
    open_and_run(app_page, "rbd")
    app_page.locator("#out [data-act=copy]").first.click()
    app_page.wait_for_function("() => window.__clip && window.__clip['text/plain']")
    clip = app_page.evaluate("() => window.__clip")
    text = clip["text/plain"]
    rows = [r.split("\t") for r in text.splitlines()]
    assert rows[0][:3] == ["Source of variation", "df", "SS"]
    assert any(r[2] == "107.9907" for r in rows), rows
    assert not any(ch in text for ch in ("\u2007", "\u00a0")) and "  " not in text
    assert "nf" not in clip.get("text/html", "") and "\u2007" not in clip.get("text/html", "")


def test_table_header_sticks_below_the_top_bar(app_page):
    app_page.set_viewport_size({"width": 1366, "height": 700})
    app_page.evaluate("id => { location.hash = id; }", "rbd")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "rbd")
    rows = "\n".join(f"G{t}\t{20 + t * 0.4:.1f}\t{21 + (t % 5) * 0.3:.1f}\t{19.5 + (t % 7) * 0.2:.1f}" for t in range(1, 31))
    app_page.locator("#f_data").fill(rows)
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    app_page.locator("#out [data-act=expand]").first.click()
    sec = app_page.locator("#out .sec.expanded").first
    top = app_page.evaluate("el => el.getBoundingClientRect().top + scrollY", sec.element_handle())
    app_page.evaluate("y => window.scrollTo(0, y + 260)", top)
    app_page.wait_for_timeout(200)
    th_top = app_page.evaluate("() => document.querySelector('.sec.expanded thead th').getBoundingClientRect().top")
    bar = app_page.evaluate("() => document.querySelector('.topbar').getBoundingClientRect().bottom")
    assert abs(th_top - bar) <= 1.5, (th_top, bar)


def test_rbd_chart_has_axis_ticks_error_bars_and_badges(app_page):
    open_and_run(app_page, "rbd")
    svg = app_page.locator("#out .chart:not(.graph) svg").last
    expect(svg).to_be_visible()
    ticks = texts(svg.locator("text[text-anchor=end]"))
    assert {"0", "10", "20", "30", "40"} <= set(ticks), ticks                # 1/2/5 x 10^k steps
    assert svg.locator("g[data-tip] line").count() >= 5 * 3                 # a stem and two caps for every bar
    assert sorted(texts(svg.locator("g[data-tip] text"))) == ["a", "b", "c", "c", "d"]           # letter badges
    expect(svg.locator("text", has_text="Error bars: ± SE(m)")).to_be_visible()
    assert "SE(m): 0.4532" in svg.locator("g[data-tip]").first.get_attribute("data-tip").replace("± ", "")


def test_interaction_chart_groups_bars_with_a_legend(app_page):
    open_and_run(app_page, "factorial")
    svg = app_page.locator("#out .chart:not(.graph) svg").last
    labels = texts(svg.locator("text"))
    assert "Variety:" in labels and "Nitrogen1" in labels and "Nitrogen2" in labels      # legend, group labels
    assert svg.locator("g[data-tip] rect.gbar").count() == 6


def test_chart_export_includes_axis_error_bars_and_legend(app_page, tmp_path):
    open_and_run(app_page, "factorial")
    with app_page.expect_download() as dl:
        app_page.locator("#out .sec").last.locator("[data-act=svg]").click()
    path = tmp_path / dl.value.suggested_filename
    dl.value.save_as(path)
    text = path.read_text(encoding="utf-8")
    assert "Variety:" in text and "Error bars: ± SE(m)" in text and ">40<" in text and "SK Stat" in text


def test_error_bar_option_is_visible_and_changes_the_graph(app_page):
    app_page.evaluate("id => { location.hash = id; }", "oneway")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "oneway")
    sel = app_page.locator("#formCard").get_by_text("Error bars on the graph")
    expect(sel.first).to_be_visible()
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out .chart.graph").first).to_be_visible()
    expect(app_page.locator("#out .chart.graph svg text", has_text="SD").first).to_be_visible()
