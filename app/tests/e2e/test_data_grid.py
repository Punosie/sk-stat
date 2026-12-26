"""The table of cells over the data box: the box stays the source of truth, byte for byte."""
import json

import pytest
from playwright.sync_api import expect

TEXT = "Env 1\nT1\t25.1\t26.0\nT 2\t28.4\t\n\n\nEnv 2\nT1\t1\t2\nT 2\t3\t4"


@pytest.fixture
def grid(app_page, live_server):
    """Open an analysis with the table showing."""
    def go(module="rbd"):
        app_page.evaluate("localStorage.setItem('opstat-grid', '\"table\"')")
        app_page.goto(f"{live_server}/#{module}")
        app_page.wait_for_selector("#runBtn")
        return app_page
    return go


def box(page):
    return page.locator("#f_data").input_value()


def cell(page, ref):
    return page.locator(f'.dg input[aria-label="{ref}"]')


def paste(page, ref, text):
    cell(page, ref).focus()
    page.evaluate("""t => { const d = new DataTransfer(); d.setData('text/plain', t);
        document.activeElement.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); }""", text)


def test_opening_every_example_as_a_table_changes_nothing(grid):
    page = grid()
    bad = page.evaluate("""async () => {
        const bad = [];
        for (const m of state.modules) for (const f of m.fields.filter(f => f.type === 'textarea' && f.default)) {
          const { rows } = DataGrid.parse(f.default);
          if (DataGrid.serialise(rows).trimEnd() !== f.default.replace(/\\r/g, '').trimEnd()) bad.push(m.id + '.' + f.name);
        }
        for (const m of state.modules) {
          select(m.id, { push: false, restore: false });
          for (const f of m.fields.filter(f => f.type === 'textarea')) if ($('#f_' + f.name).value !== String(f.default ?? '').replace(/\\r/g, '')) bad.push(m.id + ' opened');
        }
        return bad; }""")
    assert bad == []


def test_an_edited_example_gives_the_same_results_as_text(grid):
    """Retype one cell with its own value in every example: the server must read the rewritten text as before."""
    page = grid()
    bad = page.evaluate("""async () => {
        const bad = [];
        const ask = async (id, fields) => { const r = await fetch('/api/analyze/' + id, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fields }) }); return r.text(); };
        let tried = 0;
        for (const m of state.modules) {
          select(m.id, { push: false, restore: false });
          const ta = $('#f_data');
          if (!ta || !ta.value || !DataGrid.isOn(ta)) continue;
          const before = getValues();
          const el = [...document.querySelectorAll('.dg input')].filter(x => x.value).pop();
          el.focus(); el.dispatchEvent(new Event('input', { bubbles: true }));
          const after = getValues();
          tried++;
          if (await ask(m.id, before) !== await ask(m.id, after)) bad.push(m.id);
        }
        return { bad, tried }; }""")
    assert bad["bad"] == [] and bad["tried"] > 40


def test_blank_rows_names_and_empty_cells_survive_an_edit(grid):
    page = grid()
    page.evaluate("t => { const ta = $('#f_data'); ta.value = t; updateStatus(ta); }", TEXT)
    expect(cell(page, "A3")).to_have_value("T 2")
    cell(page, "B8").fill("9.5")
    assert box(page) == TEXT.replace("T 2\t3\t4", "T 2\t9.5\t4")


def test_first_paste_replaces_the_example_and_undo_brings_it_back(grid):
    page = grid()
    example = box(page)
    paste(page, "B3", "1\t2\n3\t4\r\n5\t6\n")
    assert box(page) == "1\t2\n3\t4\n5\t6"
    expect(page.locator("#exampleNote")).to_be_hidden()
    page.locator('[data-dg="undo"]').click()
    assert box(page) == example


def test_later_pastes_go_in_at_the_cell(grid):
    page = grid()
    paste(page, "A1", "1\t2\n3\t4")
    paste(page, "C1", "7\t8\n9\t10")
    assert box(page) == "1\t2\t7\t8\n3\t4\t9\t10"
    paste(page, "E1", "N 120\nN 60")                      # one column of names is not cut at its spaces
    assert box(page) == "1\t2\t7\t8\tN 120\n3\t4\t9\t10\tN 60"


def test_keyboard_moves_and_leaves(grid):
    page = grid()
    cell(page, "A1").focus()
    page.keyboard.press("Enter")
    expect(cell(page, "A2")).to_be_focused()
    page.keyboard.press("Tab")
    expect(cell(page, "B2")).to_be_focused()
    page.keyboard.press("ArrowUp")
    expect(cell(page, "B1")).to_be_focused()
    page.keyboard.type("99")
    assert box(page).splitlines()[0].split() == ["25.1", "99", "24.8"]
    page.keyboard.press("Control+z")
    assert box(page).splitlines()[0].split() == ["25.1", "26.0", "24.8"]
    expect(page.locator("#out")).to_be_hidden()            # Enter in a cell never runs the analysis
    page.keyboard.press("Escape")
    page.keyboard.press("Tab")
    assert page.evaluate("!document.activeElement.closest('.dg-scroll')")


def test_rows_and_columns_can_be_added_and_deleted(grid):
    page = grid()
    cell(page, "A2").focus()
    page.locator('[data-dg="row-del"]').click()
    assert len(box(page).splitlines()) == 4
    page.locator('[data-dg="col-del"]').click()
    assert box(page).splitlines()[0] == "26.0\t24.8"
    page.locator('[data-dg="row-add"]').click()
    assert box(page).splitlines()[1] == ""
    page.locator('[data-dg="undo"]').click()
    page.locator('[data-dg="undo"]').click()
    page.locator('[data-dg="undo"]').click()
    assert len(box(page).splitlines()) == 5


def test_a_word_among_the_numbers_is_marked_in_place(grid):
    page = grid()
    cell(page, "B2").fill("dead")
    expect(page.locator("#f_data_st")).to_contain_text("Cell B2")
    expect(page.locator(".dg td.bad input")).to_have_attribute("aria-label", "B2")
    cell(page, "B2").fill("27.9")
    expect(page.locator(".dg td.bad")).to_have_count(0)


def test_edit_run_draft_and_switch(grid):
    page = grid()
    cell(page, "A1").fill("35.1")
    page.locator("#runBtn").click()
    page.wait_for_selector("#out .bento")
    page.wait_for_timeout(500)                              # drafts are saved 300 ms after the last change
    assert json.loads(page.evaluate("localStorage.getItem('opstat-draft:rbd')"))["data"] == box(page)
    page.reload()
    expect(cell(page, "A1")).to_have_value("35.1")
    page.locator('[data-mode="text"]').click()
    expect(page.locator("#f_data")).to_be_visible()
    page.locator("#f_data").fill("1\t2\n3\t4")
    page.locator('[data-mode="table"]').click()
    expect(cell(page, "B2")).to_have_value("4")


def test_a_share_link_fills_the_table(grid):
    page = grid()
    cell(page, "A1").fill("35.1")
    page.locator("#runBtn").click()
    page.wait_for_selector("#out .bento")
    url = page.evaluate("shareUrl()")
    page.evaluate("localStorage.removeItem('opstat-draft:rbd')")
    page.goto("about:blank")
    page.goto(url)
    page.wait_for_selector("#out .bento")
    expect(cell(page, "A1")).to_have_value("35.1")


def test_upload_fills_the_table(grid):
    page = grid()
    page.locator("#fileInput").set_input_files({"name": "t.csv", "mimeType": "text/csv", "buffer": b"1,2,3\n4,5,6\n7,8,9\n"})
    page.locator("#uploadOk").click()
    expect(cell(page, "C3")).to_have_value("9")


def test_large_or_unusual_data_stays_as_text(grid):
    page = grid()
    page.evaluate("t => { const ta = $('#f_data'); ta.value = t; updateStatus(ta); }", "\n".join("1\t2" for _ in range(400)))
    expect(page.locator(".dg")).to_be_hidden()
    expect(page.locator("#f_data")).to_be_visible()
    for text in ("25,1;26,0\n24,8;25,3", "25,1 26,0\n24,8 25,3"):      # decimal commas: only the server sorts these out
        page.locator("#f_data").fill(text)
        page.locator('[data-mode="table"]').click()
        expect(page.locator(".dg")).to_be_hidden()
        assert box(page) == text


def test_phones_start_with_text(browser, live_server):
    ctx = browser.new_context(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
    page = ctx.new_page()
    page.goto(live_server + "/#rbd")
    page.wait_for_selector("#runBtn")
    expect(page.locator("#f_data")).to_be_visible()
    expect(page.locator(".dg")).to_be_hidden()
    ctx.close()


# ---------------------------------------------------------------- found by the code review
def test_a_slip_beside_the_data_leaves_nothing_behind(grid):
    page = grid()
    before = box(page)
    cell(page, "D2").fill("5")
    cell(page, "D2").fill("")
    assert box(page).split() == before.split() and not any(line.endswith("\t") for line in box(page).splitlines())
    cell(page, "E2").focus()
    page.locator('[data-dg="col-add"]').click()
    assert not any(line.endswith("\t") for line in box(page).splitlines())
    cell(page, "C2").fill("")                              # a missing plot inside the table does stay an empty cell
    assert box(page).splitlines()[1].endswith("\t")


def test_forget_my_data_clears_undo_and_the_backup(grid):
    page = grid()
    cell(page, "A1").fill("77.7")
    page.wait_for_timeout(500)
    page.goto(page.url.split("#")[0] + "#rbd?example=1")
    page.wait_for_selector("#out .bento")
    assert "77.7" in page.evaluate("localStorage.getItem('opstat-draft-backup:rbd')")
    cell(page, "A1").fill("88.8")
    forget = page.locator("#formCard [data-forget]")
    forget.click()
    forget.click()
    page.wait_for_timeout(500)
    expect(page.locator('[data-dg="undo"]')).to_be_disabled()
    expect(page.locator('[data-dg="redo"]')).to_be_disabled()
    assert "77.7" not in page.evaluate("JSON.stringify({ ...localStorage, ...sessionStorage })")
    assert "88.8" not in page.evaluate("JSON.stringify({ ...localStorage, ...sessionStorage })")


def test_each_table_of_line_x_tester_replaces_its_own_example(grid):
    page = grid("lxt")
    page.locator(".dg").nth(0).locator('input[aria-label="A1"]').focus()
    for k, name in enumerate(("data", "parents")):
        page.locator(".dg").nth(k).locator('input[aria-label="A1"]').focus()
        page.evaluate("""() => { const d = new DataTransfer(); d.setData('text/plain', '1\\t2\\n3\\t4');
            document.activeElement.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); }""")
        assert page.locator(f"#f_{name}").input_value() == "1\t2\n3\t4"


def test_undo_steps_back_over_text_edits_and_redo_returns(grid):
    page = grid()
    cell(page, "A1").fill("1")
    one = box(page)
    page.locator('[data-mode="text"]').click()
    page.locator("#f_data").fill("5\t6\n7\t8")
    page.locator('[data-mode="table"]').click()
    page.locator('[data-dg="undo"]').click()
    assert box(page) == one
    page.locator('[data-dg="redo"]').click()
    assert box(page) == "5\t6\n7\t8"


def test_a_huge_paste_goes_to_text_without_drawing_cells(grid):
    page = grid()
    page.evaluate("window.most = 0; new MutationObserver(() => { most = Math.max(most, document.querySelectorAll('.dg input').length); }).observe($('.dg-scroll'), { childList: true })")
    text = "\n".join("\t".join(["1.5"] * 20) for _ in range(3000))
    paste(page, "A1", text)
    expect(page.locator("#f_data")).to_be_visible()
    assert box(page) == text and page.evaluate("most") < 200


def test_space_separated_headings_stay_as_text(grid):
    page = grid()
    page.locator('[data-mode="text"]').click()
    page.locator("#f_data").fill("Yield Height Tillers\n10 20 3\n11 21 4")
    page.locator('[data-mode="table"]').click()
    expect(page.locator(".dg")).to_be_hidden()


def test_the_active_cell_is_never_under_the_headings(grid):
    page = grid("rsm")
    cell(page, "C40").focus()
    for _ in range(30):
        page.keyboard.press("ArrowUp")
    assert page.evaluate("document.activeElement.getBoundingClientRect().top >= $('.dg thead th').getBoundingClientRect().bottom - 1")
