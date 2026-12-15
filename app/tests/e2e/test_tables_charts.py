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


# ---------------------------------------------------------------- multi-character sheets, nesting, theme, phones
import math
import re


def _noise(i):
    return math.sin(i * 12.9898) * 0.5          # deterministic wobble in [-0.5, 0.5]


def _sheet(factors, reps, scales):
    """A long-format sheet: factor columns, Rep, then one column per character (Yield ~10, Height ~1000, ...)."""
    import itertools
    names, levels = zip(*factors)
    head = "\t".join(list(names) + ["Rep"] + list(scales))
    rows, n = [head], 0
    for k, combo in enumerate(itertools.product(*levels)):
        for r in range(1, reps + 1):
            n += 1
            vals = [f"{sc * (1 + 0.08 * k) + sc * 0.04 * _noise(n * (j + 2)):.3f}" for j, sc in enumerate(scales.values())]
            rows.append("\t".join(list(combo) + [f"R{r}"] + vals))
    return "\n".join(rows)


def run_sheet(page, mid, sheet, fields=None):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)
    page.locator("#f_data").fill(sheet)
    for name, value in (fields or {}).items():
        page.locator(f"#f_{name}").fill(value)
    page.locator("#runBtn").click()
    expect(page.locator("#out h2")).not_to_be_empty()
    expect(page.locator("#out .char-tab")).to_have_count(3)


def sec(page, pattern):
    return page.locator("#out section.sec").filter(has=page.locator("h3", has_text=re.compile(pattern)))


def whisker_ses(section):
    return [float(v) for v in section.locator("g.whisker").evaluate_all("els => els.map(e => e.dataset.se)")]


def check_scale(section):
    """The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heights (mean -> pixels)."""
    pairs = section.evaluate("""el => [...el.querySelectorAll('svg g[data-tip]')].map(g => {
      const w = g.querySelector('g.whisker'), r = g.querySelector('rect.gbar');
      const tip = g.getAttribute('data-tip');
      return [w ? +w.dataset.se : null, w ? +w.dataset.len : null, r ? +r.getAttribute('height') : null, +/Mean: ([-\\d.e]+)/.exec(tip)[1]];
    })""")
    pairs = [p for p in pairs if p[0] is not None]
    assert pairs
    for se, ln, h, mean in pairs:
        assert abs(ln / (2 * se) - h / mean) < 0.02 * h / mean, (se, ln, h, mean)


def se_cell(page, character, row_label):
    t = sec(page, rf"^{character}: SE and C\.D\.").locator("tbody tr").filter(has_text=row_label).first
    return float(t.locator("td").nth(1).inner_text().strip())


SCALES = {"Yield": 10.0, "Height": 1000.0}


def test_multi_character_crd_charts_use_their_own_se(app_page):
    run_sheet(app_page, "crd", _sheet([("Treatment", ["T1", "T2", "T3", "T4"])], 4, SCALES))
    ses = {}
    for ch in SCALES:
        s = sec(app_page, rf"^{ch}: Mean comparison")
        ses[ch] = whisker_ses(s)
        assert ses[ch] and len(set(ses[ch])) == 1
        assert ses[ch][0] == se_cell(app_page, ch, "Treatments")
        check_scale(s)
    assert ses["Height"][0] > 20 * ses["Yield"][0]                          # very different scales, not character 1's SE(m)


def test_multi_character_rbd_charts_use_their_own_se(app_page):
    run_sheet(app_page, "rbd", _sheet([("Treatment", ["T1", "T2", "T3", "T4"])], 4, SCALES))
    for ch in SCALES:
        s = sec(app_page, rf"^{ch}: Mean comparison")
        ses = whisker_ses(s)
        assert ses and ses[0] == se_cell(app_page, ch, "Treatments")
        check_scale(s)
    assert whisker_ses(sec(app_page, r"^Height: Mean comparison"))[0] > 20 * whisker_ses(sec(app_page, r"^Yield: Mean comparison"))[0]


def test_multi_character_split_plot_charts_use_their_own_se(app_page):
    sheet = _sheet([("Irrigation", ["I1", "I2"]), ("Nitrogen", ["N1", "N2", "N3"])], 3, SCALES)
    run_sheet(app_page, "split", sheet)
    for ch in SCALES:
        main = sec(app_page, rf"^{ch}: LSD / C\.D\. — Irrigation \(Error a\)")
        sub = sec(app_page, rf"^{ch}: LSD / C\.D. — Nitrogen \(Error b\)")
        assert set(whisker_ses(main)) == {se_cell(app_page, ch, "Irrigation (main plot")}
        assert set(whisker_ses(sub)) == {se_cell(app_page, ch, "Nitrogen (sub plot")}
        check_scale(main)
        check_scale(sub)
    assert whisker_ses(sec(app_page, r"^Height: LSD / C\.D\. — Nitrogen \(Error b\)"))[0] > \
        20 * whisker_ses(sec(app_page, r"^Yield: LSD / C\.D\. — Nitrogen \(Error b\)"))[0]


def test_interaction_chart_nests_by_its_own_factor_pair(app_page):
    # three factors whose levels overlap (0 / 60 each): the N x K chart must nest by N and K, not by the first two-way table (N x P)
    sheet = _sheet([("N", ["0", "60"]), ("P", ["0", "60"]), ("K", ["0", "60"])], 2, {"Yield": 10.0})
    app_page.evaluate("id => { location.hash = id; }", "factorial")
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "factorial")
    app_page.locator("#f_data").fill(sheet)
    app_page.locator("#runBtn").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()
    for pair, series, group in (("N x K", "K:", "N"), ("P x K", "K:", "P"), ("N x P", "P:", "N")):
        s = sec(app_page, rf"— {pair} \(combination means\)")
        labels = texts(s.locator("svg text"))
        assert series in labels and group in labels, (pair, labels)
        assert s.locator("svg g[data-tip] rect.gbar").count() == 4
    # the three-way chart has no two-way table of its own: a single series, no legend
    three = sec(app_page, r"— N x P x K \(combination means\)")
    assert not any(t.endswith(":") for t in texts(three.locator("svg text")))


def test_footnote_wraps_on_a_phone_and_whiskers_have_a_halo(app_page):
    app_page.set_viewport_size({"width": 390, "height": 800})
    open_and_run(app_page, "rbd")
    svg = app_page.locator("#out .chart:not(.graph) svg").last
    foot = svg.locator("text", has_text=re.compile(r"^(Error bars|Letters)"))
    assert foot.count() == 2
    right = foot.evaluate_all("els => els.map(e => e.getBoundingClientRect().right)")
    assert all(r <= 390 for r in right), right
    assert svg.locator("g.whisker line").count() == 2 * 3 * svg.locator("g.whisker").count()   # halo + core, stem and two caps


def test_prose_tables_keep_the_body_font(app_page, live_server):
    app_page.goto(live_server + "/licenses")
    cells = app_page.locator("td:not(:first-child)")
    assert cells.count() > 0
    fams = set(cells.evaluate_all("els => els.map(e => getComputedStyle(e).fontFamily)"))
    body = app_page.evaluate("() => getComputedStyle(document.body).fontFamily")
    assert fams == {body}, (fams, body)
