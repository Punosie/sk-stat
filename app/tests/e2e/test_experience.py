"""v0.7.0: example label, summary card, preview, decimals, Word export, and shorter results on a phone."""
import re
import zipfile

import pytest
from playwright.sync_api import expect

PHONE, LAPTOP = {"width": 390, "height": 844}, {"width": 1366, "height": 768}


def open_module(page, base, mid):
    page.goto(f"{base}/#{mid}")
    page.wait_for_selector("#runBtn")


def analyse(page):
    page.locator("#runBtn").click()
    page.wait_for_selector("#out .bento")


@pytest.mark.parametrize("size", [PHONE, LAPTOP], ids=["phone", "laptop"])
def test_example_is_labelled_until_own_data_arrives(app_page, live_server, size):
    app_page.set_viewport_size(size)
    open_module(app_page, live_server, "rbd")
    expect(app_page.locator("#exampleNote")).to_be_visible()
    analyse(app_page)
    expect(app_page.locator("#out .example-tag")).to_be_visible()
    app_page.locator('[data-act="own-data"]').click()
    expect(app_page.locator("#f_data")).to_have_value("")
    expect(app_page.locator("#f_data")).to_be_focused()
    expect(app_page.locator("#exampleNote")).to_be_hidden()
    app_page.locator("#f_data").fill("10\t12\t11\n21\t20\t22\n32\t31\t30")
    analyse(app_page)
    expect(app_page.locator("#out.stale")).to_have_count(0)
    expect(app_page.locator("#out .example-tag")).to_have_count(0)
    expect(app_page.locator(".summary-card")).to_contain_text("significant at 1%")
    assert app_page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_decimals_change_tables_summary_and_exports_not_p(app_page, live_server, tmp_path):
    app_page.set_viewport_size(LAPTOP)
    open_module(app_page, live_server, "rbd")
    analyse(app_page)
    anova = app_page.locator("#out .sec", has=app_page.locator("h3", has_text=re.compile("^ANOVA$"))).locator("tbody tr").nth(1)
    expect(anova).to_contain_text("107.9907")
    app_page.locator('#out [data-act="decimals"][data-d="2"]').click()
    expect(anova).to_contain_text("107.99")
    expect(anova).not_to_contain_text("107.9907")
    expect(anova).to_contain_text("< 0.0001")
    charts = app_page.locator("#out .chart svg").count()
    assert charts > 0
    card = app_page.locator(".summary-card").inner_text()
    assert not re.search(r"\d\.\d{3,}", re.sub(r"\(p [=<] [\d.]+\)", "", card)), card
    with app_page.expect_download() as d:
        app_page.locator('#out [data-act="docx"]').click()
    path = tmp_path / "r.docx"
    d.value.save_as(path)
    xml = zipfile.ZipFile(path).read("word/document.xml").decode()
    assert "107.99<" in xml and "107.9907" not in xml and "(example data)" in xml
    app_page.locator('#out [data-act="writeup"]').click()
    text = app_page.locator("#writeupText").inner_text().split("Statistical analysis")[0]
    assert not re.search(r"(?<!p [=<] )(?<![\d.])\d+\.\d{3,}", text), text
    app_page.reload()                                    # the choice is remembered
    app_page.wait_for_selector("#out .bento")
    expect(app_page.locator('#out [data-d="2"]')).to_have_attribute("aria-pressed", "true")


def test_rounding_works_on_the_digits(app_page):
    got = app_page.evaluate("""[['1.005',2,0],['1.235',2,1],['1.2350',2,0],['-1.2345',3,0],['0.0012',2,0],['99.995',2,0],['25',2,0],['25.3',3,0],['-0.004',2,0]]
        .map(([t,d,w]) => roundText(t,d,!!w))""")
    assert got == ["1.01", "1.23", "1.24", "-1.235", "0.0012", "100.00", "25.00", "25.300", "-0.004"]


def test_preview_outlines_the_problem_cell(app_page, live_server):
    app_page.set_viewport_size(LAPTOP)
    open_module(app_page, live_server, "rbd")
    app_page.locator("#f_data").fill("\n".join(["10\t12\t11"] * 7 + ["10\tx1\t11"]))
    bad = app_page.locator("#f_data_pv .pv-bad")
    expect(bad).to_be_visible()
    expect(bad).to_have_text("x1")
    app_page.locator("#f_data").fill("10\t12\t11\n21\t\t22\n32\t31\t30")
    expect(bad).to_have_count(0)
    app_page.locator("#f_data_pv").evaluate("e => { e.open = true; }")
    expect(app_page.locator("#f_data_pv .pv-blank")).to_have_count(1)


def test_preview_finds_the_cell_after_several_blank_lines(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    app_page.locator("#f_data").fill("1\t2\n3\t4\n\n\n5\t6\n7\tx")
    expect(app_page.locator("#f_data_st")).to_contain_text("Cell B6")
    expect(app_page.locator("#f_data_pv .pv-bad")).to_have_text("x")


def test_leaving_for_a_menu_page_right_after_typing_is_quiet(app_page, live_server):
    open_module(app_page, live_server, "rbd")
    app_page.locator("#f_data").fill("1\t2\n3\t4")
    app_page.evaluate("location.hash = '#template'")
    app_page.wait_for_timeout(500)                       # the preview timer has fired; app_page fails on any error


def test_p_value_matrices_and_transformed_data_are_never_shortened(app_page, live_server):
    for mid, heading in (("corr", "p values of"), ("transform", "Transformed data")):
        open_module(app_page, live_server, mid)
        analyse(app_page)
        sec = app_page.locator("#out .sec", has=app_page.locator("h3", has_text=heading)).first.locator("tbody")
        before = sec.inner_text()
        app_page.locator('#out [data-act="decimals"][data-d="2"]').click()
        assert sec.inner_text() == before
        app_page.locator('#out [data-act="decimals"][data-d="4"]').click()


def test_script_has_no_regex_lookbehind(app_page, live_server):
    js = app_page.request.get(f"{live_server}/static/app.js").text()
    assert "(?<!" not in js and "(?<=" not in js         # Safari before 16.4 would not load the page at all


def test_phone_sticky_analyse_menu_and_folded_tables(app_page, live_server):
    app_page.set_viewport_size(PHONE)
    open_module(app_page, live_server, "splitsplit")
    app_page.evaluate("document.getAnimations().forEach(a => a.finish())")      # measured at rest, not while it slides in
    box = app_page.locator("#runBtn").bounding_box()
    assert box["y"] + box["height"] <= PHONE["height"]
    analyse(app_page)
    folded = app_page.locator("#out .sec.folds:not(.unfolded)")
    assert folded.count() > 0
    first = folded.first
    sid = first.get_attribute("id")
    expect(first.locator(".tbl")).to_be_hidden()
    first.locator(".fold-btn").click()
    expect(app_page.locator(f"#{sid} .tbl")).to_be_visible()
    expect(app_page.locator('#out [data-act="csv"]')).to_be_hidden()
    app_page.locator('#out [data-act="more"]').click()
    expect(app_page.locator('#out [data-act="csv"]')).to_be_visible()
    app_page.emulate_media(media="print")
    assert app_page.locator("#out .sec.folds .tbl").evaluate_all("els => els.every(e => e.offsetHeight > 0)")
    app_page.emulate_media(media="screen")
    assert app_page.locator("#out").evaluate("e => e.offsetHeight") < 7000        # was over 11,000 px


def test_phone_characters_fold_under_all_and_open_in_their_tab(app_page, live_server):
    app_page.set_viewport_size(PHONE)
    open_module(app_page, live_server, "thesis")
    analyse(app_page)
    sec = app_page.locator("#out .sec.folds-char:not(.folds)").first
    sid = sec.get_attribute("id")
    expect(sec.locator(".tbl")).to_be_hidden()
    app_page.locator(f"#ctab{int(sec.get_attribute('data-tab')) + 1}").click()
    expect(app_page.locator(f"#{sid} .tbl")).to_be_visible()


def test_search_for_a_missing_method_offers_a_request(app_page):
    app_page.locator("#homeSearch").fill("manova")
    expect(app_page.locator("#homeResults a[href='#rbd']")).to_have_count(0)
    app_page.locator("#homeResults [data-request]").click()
    expect(app_page.locator("#fbMessage")).to_have_value("Please add: manova")
    app_page.keyboard.press("Escape")
    app_page.locator("#homeSearch").fill("corelation")
    expect(app_page.locator("#homeResults a").first).to_be_visible()
