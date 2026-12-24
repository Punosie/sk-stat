"""Hover details on every graph type, and p values in place of significance marks."""
import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def open_and_run(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)
    page.locator("#runBtn").click()
    expect(page.locator("#out h2")).not_to_be_empty()


def settle(page):
    """Wait for scrolling to stop: a scroll hides the tooltip, and its event arrives a frame after the scroll itself."""
    page.evaluate("""() => new Promise(done => {
      let y = scrollY, still = 0;
      const step = () => { still = scrollY === y ? still + 1 : 0; y = scrollY; still > 6 ? done() : requestAnimationFrame(step); };
      requestAnimationFrame(step); })""")


def hover(page, locator):
    settle(page)
    locator.scroll_into_view_if_needed()
    settle(page)
    box = locator.bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    tip = page.locator(".chart-tip")
    expect(tip).to_be_visible()
    return tip


def test_p_values_replace_significance_marks(app_page):
    open_and_run(app_page, "rbd")
    anova = app_page.locator("#out .sec").first
    expect(anova.locator("th", has_text="p-value")).to_be_visible()
    expect(anova.locator("td.pval.sig2")).to_have_text("< 0.0001")        # Treatments
    expect(anova.locator("td.pval.ns")).to_have_text("0.7225")           # Replications, four decimals
    expect(app_page.locator("#out .sig-key").first).to_contain_text("p < 0.01: significant at 1%")
    assert app_page.locator("#out td", has_text=re.compile(r"^(\*{1,4}|NS|ns)$")).count() == 0
    open_and_run(app_page, "corr")
    expect(app_page.locator("#out h3", has_text="p values of r")).to_be_visible()


def test_bar_and_point_tooltips(app_page):
    open_and_run(app_page, "oneway")
    graph = app_page.locator("#out .chart.graph").first
    assert graph.locator("title").count() == 0                       # native tooltips replaced by ours
    tip = hover(app_page, graph.locator("g[data-tip] rect").first)
    expect(tip).to_contain_text("Control")
    expect(tip).to_contain_text("Mean: 5.032")
    expect(tip).to_contain_text("n: 10")
    tip = hover(app_page, graph.locator("circle[data-tip]").first)
    expect(tip).to_contain_text("Value 1 of 10: 4.17")
    app_page.mouse.move(2, 2)
    expect(tip).to_be_hidden()                                       # leaving the graph hides it


@pytest.mark.parametrize("mid,selector,text", [
    ("colstats", ".chart.graph >> nth=1 >> g[data-tip] rect", "Median"),         # box plot
    ("rsm", ".chart.rot polygon[data-tip]", "Predicted Corn yield"),           # 3D surface facet
    ("survival", ".chart.graph circle[data-tip]", "Surviving"),                # Kaplan-Meier step
    ("power", ".chart.graph circle[data-tip]", "Power"),                       # power curve point
    ("rbd", ".chart:not(.graph) g[data-tip] rect", "Group: d"),                # letter-grouping chart
    ("layout", ".chart.graph g[data-tip] rect", "Treatment:"),                 # field map plot
])
def test_every_graph_type_has_hover_details(app_page, mid, selector, text):
    open_and_run(app_page, mid)
    target = app_page.locator(f"#out {selector}").last
    tip = hover(app_page, target)
    expect(tip).to_contain_text(text)


def test_tooltip_stays_on_screen(app_page):
    app_page.set_viewport_size({"width": 390, "height": 800})
    open_and_run(app_page, "oneway")
    graph = app_page.locator("#out .chart.graph").first
    last_bar = graph.locator("g[data-tip] rect").last
    tip = hover(app_page, last_bar)
    box = tip.bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= 390


def test_tap_shows_details_on_touch(app_page):
    open_and_run(app_page, "oneway")
    point = app_page.locator("#out .chart.graph circle[data-tip]").first
    point.scroll_into_view_if_needed()
    point.click()                                                    # a tap fires click, not hover
    expect(app_page.locator(".chart-tip")).to_contain_text("Value 1 of 10")


def test_exported_svg_keeps_descriptions(app_page, tmp_path):
    open_and_run(app_page, "oneway")
    with app_page.expect_download() as dl:
        app_page.locator("#out [data-act=svg]").first.click()
    path = tmp_path / dl.value.suggested_filename
    dl.value.save_as(path)
    assert "<title>Control" in path.read_text(encoding="utf-8")      # accessible in the saved file
