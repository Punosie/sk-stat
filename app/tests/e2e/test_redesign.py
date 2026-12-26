"""The redesigned flow: field plan, start page, menu, steps and the order of the results."""
from playwright.sync_api import expect


def open_module(page, base, mid):
    page.goto(f"{base}/#{mid}")
    page.wait_for_selector("#runBtn")


def run(page):
    page.locator("#runBtn").click()
    page.wait_for_selector("#out .bento")


def test_field_plan_links_plots_to_means(app_page):
    row = app_page.locator('.plan-means button[data-t="T5"]')
    row.click()
    expect(app_page.locator("#plan .plot.lit")).to_have_count(3)
    expect(row).to_have_attribute("aria-pressed", "true")
    expect(app_page.locator("#planSay")).to_contain_text("T5: plots 26.5, 25.7, 27.2. Mean 26.47, group c.")
    row.click()
    app_page.mouse.move(2, 2)
    app_page.locator("h1").click()
    expect(app_page.locator("#plan .plot.lit")).to_have_count(0)


def test_analyse_my_data_offers_three_ways_and_an_example(app_page):
    app_page.get_by_role("link", name="Analyse my data").click()
    expect(app_page.locator(".start-opts a")).to_have_count(4)
    app_page.get_by_role("link", name="I know my design").click()
    expect(app_page.locator(".sec-page-title")).to_have_text("Experimental Designs")


def test_analyses_link_goes_to_the_full_list(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    app_page.locator(".site-links a", has_text="Analyses").click()
    expect(app_page.locator("#allAnalyses h2")).to_be_in_viewport()


def test_menu_opens_where_you_are_and_can_be_closed(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    expect(app_page.locator(".nav-item.active")).to_be_visible()
    app_page.locator(".nav-group.current > button").click()
    expect(app_page.locator(".nav-item.active")).to_be_hidden()
    open_module(app_page, live_server, "t2")
    expect(app_page.locator(".nav-item.active")).to_be_visible()


def test_steps_lead_to_the_results(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    results = app_page.locator('[data-step="results"]')
    expect(results).to_be_disabled()
    run(app_page)
    expect(results).to_be_enabled()
    results.click()
    expect(app_page.locator("#out")).to_be_focused()


def test_answer_then_disclaimer_then_tables_in_reading_order(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    run(app_page)
    order = app_page.evaluate("[...document.querySelectorAll('#out .summary-card, #out .res-notice, #out .res-actions, #out .bento')].map(e => e.className.split(' ')[0])")
    assert order == ["summary-card", "res-notice", "res-actions", "bento"]
    expect(app_page.locator(".res-notice")).to_contain_text("verify before use")
    figs = app_page.locator(".key-figs").inner_text()
    assert "1.478" in figs and "2.9525%" in figs and "0.4532" in figs
    heads = app_page.locator("#out .bento h3").all_inner_texts()
    assert heads[0] == "ANOVA" and heads.index("SE and C.D.") < heads.index("Assumption checks")
    # each tile still points at its own section of the result, and copies keep the engine's order
    assert app_page.evaluate("state.lastResult.sections.every((s, i) => s.type !== 'table' || $('#sec' + i + ' h3').textContent === s.heading)")
    text = app_page.evaluate("new Promise(r => { copyText = t => r(t); copyAll(exportResult()); })")
    assert text.index("Assumption checks") < text.index("SE and C.D.") and "verify before use" in text


def test_print_shows_the_disclaimer_and_no_controls(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    run(app_page)
    app_page.emulate_media(media="print")
    expect(app_page.locator(".ph-notice")).to_be_visible()
    for sel in (".topbar", "#formCard", ".res-actions", ".site-foot"):
        expect(app_page.locator(sel).first).to_be_hidden()


def test_printing_at_once_never_catches_a_half_grown_graph(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    run(app_page)
    app_page.evaluate("beforePrint()")
    app_page.emulate_media(media="print")
    # drawn height equals the height in the graph's own coordinates: no animation is scaling the bars
    ratio = app_page.evaluate("""() => { const b = $('#out .chart .gbar'), s = b.ownerSVGElement;
        return b.getBoundingClientRect().height / (b.getBBox().height * s.getBoundingClientRect().height / s.viewBox.baseVal.height); }""")
    assert abs(ratio - 1) < 0.02


def test_the_analyses_address_works_on_load_and_twice(app_page, live_server):
    app_page.goto(live_server + "/#all")
    app_page.reload()
    expect(app_page.locator("#allAnalyses h2")).to_be_in_viewport()
    app_page.evaluate("window.scrollTo(0, 0)")
    app_page.locator(".site-links a", has_text="Analyses").click()
    expect(app_page.locator("#allAnalyses h2")).to_be_in_viewport()


def test_a_closed_section_stays_closed_when_another_opens(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    app_page.locator(".nav-group.current > button").click()
    app_page.locator(".nav-group[data-group='Basic Statistics'] > button").click()
    expect(app_page.locator(".nav-group.current .nav-item").first).to_be_hidden()
