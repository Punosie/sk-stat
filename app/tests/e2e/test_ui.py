"""End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e"""
import re

import pytest
from e2e_helpers import assert_no_overflow
from modules import MODULES
from playwright.sync_api import expect
from server import TEMPLATE_RULES

pytestmark = pytest.mark.e2e
IDS = [m["id"] for m in MODULES]
HEAVY = ["splitsplit", "lxt", "factorial", "diallel", "genparam", "pooled", "crd", "multichar", "twoway",
         "oneway", "survival", "doseresp", "d2", "rsm", "layout", "power", "pca"]
VIEWPORTS = {"phone": (360, 740), "tablet": (768, 1024), "laptop": (1280, 800), "wide": (1920, 1080)}


def open_module(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)


def analyse(page):
    page.locator("#runBtn").click()
    expect(page.locator("#out")).to_be_visible()
    expect(page.locator("#out h2")).not_to_be_empty()


# ------------------------------------------------------------------ navigation & modules
def test_menu_lists_every_module(app_page):
    # the converter sits with the data template, pinned at the bottom of the menu
    expect(app_page.locator("#navList .nav-item")).to_have_count(len(MODULES) - 1)
    expect(app_page.locator(".nav-foot .nav-item")).to_have_text(["Data template", "Convert data to template"])
    expect(app_page).to_have_title(re.compile("SK Stat"))


@pytest.mark.parametrize("mid", IDS)
def test_every_module_runs_its_example(app_page, mid):
    open_module(app_page, mid)
    analyse(app_page)
    expect(app_page.locator("#err .alert")).to_have_count(0)
    assert app_page.locator("#out table").count() >= 1
    assert_no_overflow(app_page, mid)


def test_search_filters_and_slash_focuses(app_page):
    app_page.keyboard.press("/")
    expect(app_page.locator("#homeSearch")).to_be_focused()      # the home page has its own search and no side menu
    open_module(app_page, "rbd")
    app_page.locator("#formCard h2").click()
    app_page.keyboard.press("/")
    expect(app_page.locator("#search")).to_be_focused()
    app_page.keyboard.type("split")
    names = app_page.locator(".nav-item").all_inner_texts()
    assert names[:2] == ["Split Plot Design", "Split-Split Plot Design"]   # search also matches descriptions
    app_page.keyboard.press("Enter")
    expect(app_page.locator("#formCard h2")).to_contain_text("Split")
    app_page.locator("#search").fill("zzzz")
    expect(app_page.locator("#navEmpty")).to_be_visible()


def test_groups_start_collapsed_and_remember_expansion(app_page):
    open_module(app_page, "crd")                                          # the home page has no side menu
    groups = app_page.locator(".nav-group")
    expect(app_page.locator(".nav-group.current")).to_have_count(1)        # the open analysis's group is marked and open
    expect(app_page.locator(".nav-group.current")).not_to_have_class(re.compile("collapsed"))
    expect(app_page.locator(".nav-group.collapsed")).to_have_count(groups.count() - 1)      # all others start collapsed
    grp = groups.first
    grp.locator("> button").click()
    expect(grp).not_to_have_class(re.compile("collapsed"))
    expect(grp.locator(".nav-item").first).to_be_visible()
    app_page.reload()
    expect(app_page.locator(".nav-group").first).not_to_have_class(re.compile("collapsed"))
    expect(app_page.locator(".nav-group").nth(1)).to_have_class(re.compile("collapsed"))


def test_group_names_are_left_aligned(app_page):
    open_module(app_page, "crd")
    lefts = app_page.evaluate("""() => [...document.querySelectorAll('.nav-group .gname')].map(e => {
        const r = document.createRange(); r.selectNodeContents(e); return Math.round(r.getClientRects()[0].left); })""")
    assert max(lefts) - min(lefts) <= 1, lefts                             # every group name starts at the same x


# ------------------------------------------------------------------ data entry feedback
def test_live_status_and_clear_error_message(app_page):
    open_module(app_page, "rbd")
    expect(app_page.locator("#f_data_st")).to_contain_text("5 rows × 3 columns of values")
    # a heading row and a label column are fine; text among the numbers is not
    app_page.locator("#f_data").fill("Trt\tR1\tR2\nA\t25\t26\nB\t27\t29\nC\t20\t22")
    expect(app_page.locator("#f_data_st")).not_to_have_class(re.compile("bad"))
    expect(app_page.locator("#f_data_st")).to_contain_text("headings / labels")
    app_page.locator("#f_data").fill("25\t26\t27\n28\tabc\t29\n20\t21\t22")
    expect(app_page.locator("#f_data_st")).to_have_class(re.compile("bad"))
    expect(app_page.locator("#f_data_st")).to_contain_text("Cell B2")
    app_page.locator("#runBtn").click()
    alert = app_page.locator("#err .alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("Couldn't analyse this data")
    expect(alert).to_contain_text("Cell B2 contains 'abc', which is not a number")
    expect(alert.locator("a[href='#template']")).to_be_visible()
    expect(app_page.locator("#out")).to_be_hidden()


def test_headings_are_used_as_names(app_page):
    open_module(app_page, "rbd")
    app_page.locator("#f_names").fill("")
    app_page.locator("#f_data").fill("Treatment\tR1\tR2\tR3\nControl\t25\t26\t24\nUrea\t28\t27\t29\nDAP\t22\t23\t21")
    analyse(app_page)
    expect(app_page.locator("#out")).to_contain_text("Urea")


def test_example_and_clear_reset_every_field(app_page):
    open_module(app_page, "multichar")
    app_page.locator('.tool[data-act="clear-all"]').click()
    for f in ("#f_data", "#f_t", "#f_r", "#f_k"):
        expect(app_page.locator(f)).to_have_value("")
    app_page.locator('.tool[data-act="example-all"]').click()
    expect(app_page.locator("#f_t")).to_have_value("5")
    expect(app_page.locator("#f_k")).to_have_value("2")
    expect(app_page.locator("#f_data")).not_to_have_value("")


def test_every_field_has_an_explanation(app_page):
    open_module(app_page, "split")
    buttons = app_page.locator("#formCard .info-btn")
    expect(buttons).to_have_count(len(next(m for m in MODULES if m["id"] == "split")["fields"]))
    app_page.locator('.info-btn[data-target="a"]').click()
    panel = app_page.locator("#f_a_info")
    expect(panel).to_be_visible()
    expect(panel).to_contain_text("main-plot factor")
    app_page.keyboard.press("Escape")
    expect(panel).to_be_hidden()


def test_template_page_in_the_menu(app_page):
    open_module(app_page, "rbd")
    app_page.locator(".nav-foot a[href='#template']").click()
    expect(app_page.locator(".tpl-page h2")).to_have_text("The standard data sheet")
    expect(app_page.locator(".nav-foot a[href='#template']")).to_have_class(re.compile("active"))
    expect(app_page.locator(".tpl-page a[href='/api/template?blank=1']")).to_be_visible()
    expect(app_page.locator(".tpl-rules li")).to_have_count(len(TEMPLATE_RULES))


def test_ctrl_enter_runs(app_page):
    open_module(app_page, "t1")
    app_page.locator("#f_mu").click()
    app_page.keyboard.press("Control+Enter")
    expect(app_page.locator("#out h2")).to_contain_text("One-sample t-test")


def test_draft_is_restored_and_resettable(app_page):
    open_module(app_page, "t1")
    app_page.locator("#f_mu").fill("7")
    app_page.wait_for_timeout(450)
    app_page.reload()
    open_module(app_page, "t1")
    expect(app_page.locator("#f_mu")).to_have_value("7")
    expect(app_page.locator(".draft-pill")).to_be_visible()
    app_page.locator(".draft-pill button").click()
    expect(app_page.locator("#f_mu")).to_have_value("5")


# ------------------------------------------------------------------ upload
CSV_RBD = "Treatment,Rep1,Rep2,Rep3\nControl,25.1,26.0,24.8\nUrea,28.4,27.9,29.1\nDAP,22.0,23.5,21.8\nNPK,30.2,31.0,29.6\n"


def test_upload_csv_detects_heading_and_labels(app_page, tmp_path):
    f = tmp_path / "trial.csv"
    f.write_text(CSV_RBD, encoding="utf-8")
    open_module(app_page, "rbd")
    app_page.locator("#fileInput").set_input_files(str(f))
    dlg = app_page.locator("#uploadDlg")
    expect(dlg).to_be_visible()
    expect(app_page.locator("#upHeader")).to_be_checked()
    expect(app_page.locator("#upCol")).to_be_checked()
    expect(app_page.locator("#upNames")).to_have_value("col")
    expect(app_page.locator("#uploadPreview tr.cut")).to_have_count(1)
    # left-out cells are still shown (shaded), not hidden
    expect(app_page.locator("#uploadPreview tr.cut td").first).to_be_visible()
    expect(app_page.locator("#uploadPreview tr.cut td").first).to_have_text("Treatment")
    expect(app_page.locator("#uploadPreview td.cut").nth(1)).to_have_text("Control")
    app_page.locator("#uploadOk").click()
    expect(dlg).to_be_hidden()
    expect(app_page.locator("#f_data")).to_have_value("25.1\t26.0\t24.8\n28.4\t27.9\t29.1\n22.0\t23.5\t21.8\n30.2\t31.0\t29.6")
    expect(app_page.locator("#f_names")).to_have_value("Control, Urea, DAP, NPK")
    expect(app_page.locator("#f_data_st")).to_contain_text("4 rows × 3 columns of values")
    analyse(app_page)
    expect(app_page.locator("#out")).to_contain_text("Urea")


def test_upload_xlsx_with_sheet_choice(app_page, tmp_path):
    from openpyxl import Workbook
    wb = Workbook()
    wb.active.title = "Notes"
    wb.active.append(["Field trial 2025"])
    ws = wb.create_sheet("Yield")
    ws.append(["Variety", "R1", "R2", "R3"])
    for name, *vals in [["V1", 40, 42, 41], ["V2", 45, 44, 46], ["V3", 38, 39, 37.5]]:
        ws.append([name, *vals])
    path = tmp_path / "trial.xlsx"
    wb.save(path)
    open_module(app_page, "rbd")
    app_page.locator("#fileInput").set_input_files(str(path))
    expect(app_page.locator("#upSheet")).to_be_visible()
    app_page.locator("#upSheet").select_option("Yield")
    expect(app_page.locator("#uploadInfo")).to_contain_text("Yield")
    expect(app_page.locator("#upHeader")).to_be_checked()
    app_page.locator("#uploadOk").click()
    expect(app_page.locator("#f_data")).to_have_value("40\t42\t41\n45\t44\t46\n38\t39\t37.5")
    analyse(app_page)


def test_upload_keeps_labels_where_rows_are_matched_by_name(app_page, tmp_path):
    f = tmp_path / "coded.csv"
    codes = [f"V{a}S{b}N{c}" for a in (1, 2) for b in (1, 2) for c in (1, 2)]
    f.write_text("Treatments,R1,R2,R3\n" + "\n".join(f"{t},{40 + 3 * i + i % 3},{42 + 2 * i},{41 + 3 * i - i % 2}"
                                                    for i, t in reversed(list(enumerate(codes)))), encoding="utf-8")
    open_module(app_page, "splitsplit")
    app_page.locator("#fileInput").set_input_files(str(f))
    expect(app_page.locator("#upCol")).to_have_count(0)
    app_page.locator("#uploadOk").click()
    expect(app_page.locator("#f_data")).to_have_value(re.compile("^Treatments\tR1"))
    analyse(app_page)
    expect(app_page.locator("#out h3", has_text="Two-way means V x S")).to_be_visible()   # letters of the codes


def test_upload_keeps_blank_rows_between_blocks(app_page, tmp_path):
    f = tmp_path / "envs.csv"
    f.write_text("1,2,3\n4,5,6\n\n7,8,9\n1,3,5\n", encoding="utf-8")
    open_module(app_page, "pooled")
    app_page.locator("#fileInput").set_input_files(str(f))
    expect(app_page.locator("#uploadPreview tr.blank")).to_have_count(1)
    app_page.locator("#uploadOk").click()
    expect(app_page.locator("#f_data")).to_have_value("1\t2\t3\n4\t5\t6\n\n7\t8\t9\n1\t3\t5")
    expect(app_page.locator("#f_data_st")).to_contain_text("2 blocks")


def test_drag_and_drop_file(app_page):
    open_module(app_page, "t1")
    app_page.evaluate("""() => {
      const dt = new DataTransfer();
      dt.items.add(new File(['5.0\\n5.5\\n6.1\\n4.9\\n'], 'obs.txt', { type: 'text/plain' }));
      const zone = document.querySelector('.drop');
      zone.dispatchEvent(new DragEvent('dragenter', { dataTransfer: dt, bubbles: true }));
      zone.dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true }));
    }""")
    expect(app_page.locator("#uploadDlg")).to_be_visible()
    app_page.locator("#uploadOk").click()
    expect(app_page.locator("#f_data")).to_have_value("5.0\n5.5\n6.1\n4.9")


def test_unsupported_file_shows_friendly_error(app_page, tmp_path):
    f = tmp_path / "old.xls"
    f.write_bytes(b"\xd0\xcf\x11\xe0 not really excel")
    open_module(app_page, "rbd")
    app_page.locator("#fileInput").set_input_files(str(f))
    expect(app_page.locator("#err .alert")).to_contain_text("Save As")
    expect(app_page.locator("#uploadDlg")).to_be_hidden()


# ------------------------------------------------------------------ results & exports
def test_mean_comparison_chart_and_significance_styling(app_page):
    open_module(app_page, "rbd")
    analyse(app_page)
    chart = app_page.locator("#out .chart").first
    expect(chart).to_be_visible()
    expect(chart.locator('rect[rx="4"]')).to_have_count(5)              # one bar per treatment
    assert app_page.locator("#out td.grp").count() == 5
    assert app_page.locator("#out td.sig2, #out td.sig1, #out td.ns").count() >= 2
    btn = app_page.locator("[data-act=toggle-chart]").first
    btn.click()
    expect(chart).to_be_hidden()
    expect(btn).to_have_text("Show chart")


def test_excel_and_csv_export(app_page, tmp_path):
    from openpyxl import load_workbook
    open_module(app_page, "rbd")
    analyse(app_page)
    with app_page.expect_download() as dl:
        app_page.locator("[data-act=xlsx]").click()
    assert dl.value.suggested_filename == "rbd_Randomized_Block_Design_RBD.xlsx"
    path = tmp_path / dl.value.suggested_filename
    dl.value.save_as(path)
    ws = load_workbook(path).active
    assert ws["A2"].value == "Randomized Block Design (RBD) (example data)"           # A1 is the brand line
    assert any(c.value == "ANOVA" for c in ws["A"])
    with app_page.expect_download() as dl:
        app_page.locator("[data-act=csv]").click()
    text = open(dl.value.path(), encoding="utf-8-sig").read()
    assert text.startswith("Randomized Block Design (RBD)") and "Source of variation" in text


def test_table_of_contents_for_long_results(app_page):
    open_module(app_page, "splitsplit")
    analyse(app_page)
    expect(app_page.locator("#out")).to_contain_text("Management within each Nitrogen x Variety")
    toc = app_page.locator("#out .toc a")
    assert toc.count() > 4
    toc.nth(2).click()
    expect(app_page.locator("#out .sec").nth(2)).to_be_in_viewport()
    # jumping must not leave the analysis: the address keeps the analysis id and the results stay on screen
    assert app_page.evaluate("location.hash") == "#splitsplit"
    expect(app_page.locator("body")).not_to_have_class(re.compile(r"\bhome\b"))
    last = toc.nth(toc.count() - 1)
    last.click()
    expect(app_page.locator("#out " + last.get_attribute("href"))).to_be_in_viewport()
    assert app_page.evaluate("location.hash") == "#splitsplit"


# ------------------------------------------------------------------ theme, contrast, layout
def _bg(page):
    return page.evaluate("getComputedStyle(document.body).backgroundColor")


def test_theme_cycles_and_persists(app_page):
    btn = app_page.locator("#themeBtn")
    expect(btn).to_have_attribute("data-mode", "system")
    btn.click()
    expect(app_page.locator("html")).to_have_attribute("data-theme", "light")
    light = _bg(app_page)
    btn.click()
    expect(app_page.locator("html")).to_have_attribute("data-theme", "dark")
    dark = _bg(app_page)
    assert light != dark
    app_page.reload()
    expect(app_page.locator("html")).to_have_attribute("data-theme", "dark")
    btn = app_page.locator("#themeBtn")
    btn.click()
    expect(app_page.locator("html")).not_to_have_attribute("data-theme", re.compile("."))


CONTRAST_JS = """() => {
  const css = getComputedStyle(document.documentElement);
  const hex = n => css.getPropertyValue(n).trim();
  const lum = h => { const c = h.replace('#', '').match(/../g).map(x => parseInt(x, 16) / 255)
      .map(v => v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; };
  const ratio = (a, b) => { const [x, y] = [lum(hex(a)), lum(hex(b))].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  return {
    ink_bg: ratio('--ink', '--bg'), ink_surface: ratio('--ink', '--surface'), muted_surface: ratio('--muted', '--surface'),
    muted_bg: ratio('--muted', '--bg'), primary_btn: ratio('--primary-ink', '--primary'), primary_surface: ratio('--primary', '--surface'),
    primary_bg: ratio('--primary', '--bg'), primary_soft: ratio('--primary', '--primary-soft'), primary_hover: ratio('--primary-ink', '--primary-hover'),
    ink_mark: ratio('--ink', '--mark-soft'), mark_ink: ratio('--mark-ink', '--mark-soft'), muted_band: ratio('--muted', '--surface-3'),
    top_bar: ratio('--on-canopy', '--canopy'), top_bar_link: ratio('--on-canopy-2', '--canopy-2'),
    danger_soft: ratio('--danger', '--danger-soft'), sig_surface: ratio('--sig', '--surface'), sig_cell: ratio('--sig', '--sig-bg'),
    controls: ['--border-strong', '--focus'].flatMap(n => [ratio(n, '--surface'), ratio(n, '--bg')]),
    series: ['--s1', '--s2', '--s3', '--s4', '--s5', '--s6'].map(n => ratio(n, '--surface')),
  };
}"""


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_theme_colours_meet_wcag_contrast(app_page, theme):
    app_page.evaluate("t => { document.documentElement.dataset.theme = t; }", theme)
    r = app_page.evaluate(CONTRAST_JS)
    assert r["ink_bg"] >= 7 and r["ink_surface"] >= 7, r                     # body text: AAA
    assert min(r.pop("series")) >= 3, "graph series colours need 3:1 against the background (WCAG non-text)"
    assert min(r.pop("controls")) >= 3, "control borders and the focus ring need 3:1"
    low = {k: round(v, 2) for k, v in r.items() if v < 4.5}
    assert not low, f"{theme}: pairs below WCAG AA 4.5:1 — {low}"


@pytest.mark.parametrize("vp", list(VIEWPORTS))
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_nothing_overflows_the_screen(app_page, vp, theme):
    w, h = VIEWPORTS[vp]
    app_page.set_viewport_size({"width": w, "height": h})
    app_page.evaluate("t => { document.documentElement.dataset.theme = t; }", theme)
    assert_no_overflow(app_page, f"{vp} start")
    for mid in HEAVY:
        open_module(app_page, mid)
        assert_no_overflow(app_page, f"{vp}/{theme} form {mid}")
        analyse(app_page)
        assert_no_overflow(app_page, f"{vp}/{theme} results {mid}")


def test_upload_dialog_fits_on_phone(app_page, tmp_path):
    app_page.set_viewport_size({"width": 360, "height": 740})
    f = tmp_path / "wide.csv"
    f.write_text("\n".join(",".join(f"{i * j}.25" for j in range(1, 30)) for i in range(1, 25)), encoding="utf-8")
    open_module(app_page, "rbd")
    app_page.locator("#fileInput").set_input_files(str(f))
    expect(app_page.locator("#uploadDlg")).to_be_visible()
    box = app_page.locator("#uploadDlg").bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= 360
    expect(app_page.locator("#uploadOk")).to_be_in_viewport()


def test_mobile_menu_drawer(app_page):
    app_page.set_viewport_size({"width": 375, "height": 760})
    nav = app_page.locator("#nav")
    expect(app_page.locator("#menuBtn")).to_be_visible()
    expect(nav).not_to_be_in_viewport()
    app_page.locator("#menuBtn").click()
    expect(nav).to_be_in_viewport()
    expect(app_page.locator("#menuBtn")).to_have_attribute("aria-expanded", "true")
    app_page.locator(".nav-group[data-group='Experimental Designs'] > button").click()
    app_page.get_by_role("button", name="Latin Square Design", exact=True).click()
    expect(app_page.locator("#formCard h2")).to_contain_text("Latin Square")
    expect(app_page.locator("#scrim")).to_be_hidden()
    app_page.locator("#menuBtn").click()
    app_page.keyboard.press("Escape")
    expect(app_page.locator("#scrim")).to_be_hidden()


def test_help_dialog(app_page):
    app_page.locator("#helpBtn").click()
    expect(app_page.locator("#helpDlg")).to_be_visible()
    app_page.locator("#helpDlg .dlg-foot .btn").click()
    expect(app_page.locator("#helpDlg")).to_be_hidden()


# ------------------------------------------------------------------ graphs & quick-paste raw sheets
def test_graphs_render_with_data_points_and_export(app_page, tmp_path):
    open_module(app_page, "oneway")
    analyse(app_page)
    graph = app_page.locator("#out .chart.graph").first
    expect(graph.locator("svg")).to_be_visible()
    expect(graph.locator("circle")).to_have_count(30)                      # every PlantGrowth value is drawn
    expect(app_page.locator("#out")).to_contain_text("Tukey")
    with app_page.expect_download() as dl:
        app_page.locator("#out [data-act=svg]").first.click()
    svg = tmp_path / dl.value.suggested_filename
    dl.value.save_as(svg)
    text = svg.read_text(encoding="utf-8")
    assert text.startswith("<svg") and "var(--" not in text               # colours are embedded, file is portable
    with app_page.expect_download() as dl:
        app_page.locator("#out [data-act=png]").first.click()
    png = tmp_path / dl.value.suggested_filename
    dl.value.save_as(png)
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize("mid,selector,count", [("twoway", "rect", None), ("survival", "path", 2),
                                                ("doseresp", "path", 1), ("colstats", "rect", None)])
def test_each_graph_type_draws(app_page, mid, selector, count):
    open_module(app_page, mid)
    analyse(app_page)
    shapes = app_page.locator(f"#out .chart.graph svg {selector}")
    if count is None:
        assert shapes.count() > 3
    else:
        expect(shapes).to_have_count(count)
    assert_no_overflow(app_page, mid)


def test_theme_change_recolours_graphs(app_page):
    open_module(app_page, "oneway")
    analyse(app_page)
    fill = lambda: app_page.locator("#out .chart.graph svg circle").first.get_attribute("fill")
    app_page.locator("#themeBtn").click()          # light
    light = fill()
    app_page.locator("#themeBtn").click()          # dark
    assert fill() != light


def test_multichar_identifies_raw_sheet(app_page, tmp_path):
    f = tmp_path / "field.csv"
    f.write_text("Treatment,Rep,Plant height,Yield\n"
                 + "\n".join(f"T{t},{r},{50 + 3 * t + r * 0.7 + ((t * 7 + r * 3) % 5) * 0.4:.1f},{20 + t * 1.5 - r * 0.2 + ((t + 2 * r) % 3) * 0.15:.2f}"
                             for r in range(1, 4) for t in range(1, 5)), encoding="utf-8")
    open_module(app_page, "multichar")
    app_page.locator("#fileInput").set_input_files(str(f))
    # headings are kept for this module, so the dialog says so instead of offering to leave them out
    expect(app_page.locator("#uploadOpts .up-note")).to_contain_text("Headings and label columns are kept")
    expect(app_page.locator("#upHeader")).to_have_count(0)
    expect(app_page.locator("#upCol")).to_have_count(0)
    app_page.locator("#uploadOk").click()
    expect(app_page.locator("#f_data_st")).not_to_have_class(re.compile("bad"))
    app_page.locator("#f_t").fill("4")
    app_page.locator("#f_r").fill("3")
    app_page.locator("#f_k").fill("2")
    analyse(app_page)
    out = app_page.locator("#out")
    expect(out).to_contain_text("Identified layout: one row per plot")
    expect(out).to_contain_text("Plant height: treatment mean, SD and SE")
    expect(out).to_contain_text("Summary across characters")             # pairwise t tests are opt-in (Holm)


# ------------------------------------------------------------------ 3D views and planning simulations
def _first_polygon(page):
    return page.locator("#out .chart.rot svg polygon").first.get_attribute("points")


def test_response_surface_3d_rotates_and_switches_to_contour(app_page):
    open_module(app_page, "rsm")
    analyse(app_page)
    fig = app_page.locator("#out .chart.rot").first
    expect(fig.locator("svg polygon")).to_have_count(30 * 30)          # 31 x 31 grid -> 900 facets
    start = _first_polygon(app_page)
    fig.scroll_into_view_if_needed()
    box = fig.bounding_box()
    app_page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    app_page.mouse.down()
    app_page.mouse.move(box["x"] + box["width"] / 2 + 90, box["y"] + box["height"] / 2 + 20, steps=6)
    app_page.mouse.up()
    first = fig.locator("svg polygon").first
    expect(first).not_to_have_attribute("points", start)              # drag rotated the view (next frame)
    dragged = first.get_attribute("points")
    fig.focus()
    app_page.keyboard.press("ArrowRight")
    expect(fig.locator("svg polygon").first).not_to_have_attribute("points", dragged)   # keys rotate too
    app_page.locator("#out [data-act=reset3d]").first.click()
    expect(fig.locator("svg polygon").first).to_have_attribute("points", start)         # reset restores
    app_page.locator("#out [data-act=contour]").first.click()
    expect(fig.locator("svg polygon")).to_have_count(0)
    assert fig.locator("svg path").count() >= 3                       # iso-lines
    expect(app_page.locator("#out [data-act=contour]").first).to_have_text("3D view")
    expect(app_page.locator("#out")).to_contain_text("Stationary point")
    assert_no_overflow(app_page, "rsm contour")


def test_field_layout_map_and_book(app_page, tmp_path):
    open_module(app_page, "layout")
    analyse(app_page)
    fig = app_page.locator("#out .chart.graph").first
    expect(fig.locator("svg g[data-tip]")).to_have_count(24)              # 6 treatments x 4 blocks
    expect(fig.locator("svg")).to_contain_text("Block 4")
    expect(app_page.locator("#out")).to_contain_text("Re-use seed 2026")
    with app_page.expect_download() as dl:
        app_page.locator("[data-act=xlsx]").click()
    path = tmp_path / dl.value.suggested_filename
    dl.value.save_as(path)
    from openpyxl import load_workbook
    ws = load_workbook(path).active
    assert any(c.value == "Field book" for c in ws["A"])


def test_power_curve_with_reference_line(app_page):
    open_module(app_page, "power")
    analyse(app_page)
    svg = app_page.locator("#out .chart.graph svg").first
    expect(svg.locator("path")).to_have_count(2)                     # exact F and LSD curves
    expect(svg.locator("line[stroke-dasharray]")).to_have_count(1)   # 80% reference
    expect(app_page.locator("#out")).to_contain_text("Replications needed")


def test_pca_3d_scatter(app_page):
    open_module(app_page, "pca")
    analyse(app_page)
    n = len([l for l in app_page.locator("#f_data").input_value().splitlines() if l.strip()])
    fig = app_page.locator("#out .chart.rot").first
    expect(fig.locator("svg circle")).to_have_count(n)
    expect(fig).to_have_attribute("tabindex", "0")


# ------------------------------------------------------------------ export formatting
def test_svg_export_is_a_publication_frame(app_page, tmp_path):
    open_module(app_page, "rsm")
    analyse(app_page)
    app_page.locator("#themeBtn").click()
    app_page.locator("#themeBtn").click()                              # dark theme on screen
    with app_page.expect_download() as dl:
        app_page.locator("#out [data-act=svg]").first.click()
    path = tmp_path / dl.value.suggested_filename
    dl.value.save_as(path)
    svg = path.read_text(encoding="utf-8")
    assert "Response surface of Corn yield" in svg and "SK Stat" in svg
    assert 'fill="#ffffff"' in svg and "Arial" in svg                  # white page, portable font
    assert "Drag or use arrow keys" not in svg                         # no on-screen hints in a figure
    assert dl.value.suggested_filename.startswith("rsm_") and dl.value.suggested_filename.endswith(".svg")


def test_pdf_report_header_light_theme_and_title(app_page, tmp_path):
    open_module(app_page, "oneway")
    analyse(app_page)
    app_page.locator("#themeBtn").click()
    app_page.locator("#themeBtn").click()                              # dark theme on screen
    expect(app_page.locator(".print-head")).to_be_hidden()            # only on paper
    app_page.evaluate("beforePrint()")
    assert app_page.evaluate("document.documentElement.dataset.theme") == "light"
    assert app_page.title() == "One-way ANOVA — SK Stat"       # default PDF file name
    app_page.emulate_media(media="print")
    expect(app_page.locator(".print-head")).to_be_visible()
    expect(app_page.locator(".print-head")).to_contain_text("Tukey (compare all pairs)")
    expect(app_page.locator(".res-actions")).to_be_hidden()
    pdf = tmp_path / "report.pdf"
    app_page.pdf(path=str(pdf), format="A4", print_background=True)
    assert pdf.read_bytes()[:5] == b"%PDF-"
    app_page.emulate_media(media="screen")
    app_page.evaluate("afterPrint()")
    assert app_page.evaluate("document.documentElement.dataset.theme") == "dark"


def test_group_column_styling_only_for_letters(app_page):
    open_module(app_page, "oneway")
    analyse(app_page)
    expect(app_page.locator("#out td.grp")).to_have_count(0)          # 'Group' names in the summary are not letters
    assert app_page.locator("#out .chart:not(.graph)").count() == 0   # no letter chart for the data summary
