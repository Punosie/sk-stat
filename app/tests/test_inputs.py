"""Input handling shared by every analysis: headings and labels in the data, explanations for every field,
plain-language errors, and p values shown in place of significance marks."""
import base64

import pytest
from fileio import data_sheet_xlsx, parse_upload
from helpers import tsv
from modules import BY_ID, MODULES, catalog, explain_error
from opstat_engine.common import Result, fmt_p, sig_mark, strip_headings


def run(mid, **fields):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    return m["run"](f).to_dict()


def table(res, heading):
    return next(s for s in res["sections"] if s["type"] == "table" and heading.lower() in s["heading"].lower())


# ------------------------------------------------------------------ headings and labels
def test_strip_headings_per_block():
    text, header, labels = strip_headings(tsv([["Trt", "R1", "R2"], ["A", 1, 2], ["B", 3, 4]]) + "\n\n"
                                          + tsv([["Trt", "R1", "R2"], ["A", 5, 6], ["B", 7, 8]]))
    assert text == "1\t2\n3\t4\n\n5\t6\n7\t8"
    assert header == ["R1", "R2"] and labels == ["A", "B"]
    assert strip_headings("1\t2\n3\t4") == ("1\t2\n3\t4", None, None)


def test_heading_row_names_columns():
    res = run("descriptive", data=tsv([["Height", "Weight"], [1, 2], [3, 5], [4, 4]]))
    assert any(s["type"] == "note" and "Names used: Height, Weight" in s["text"] for s in res["sections"])
    assert table(res, "")["rows"][0][0] == "Height"


def test_label_column_names_rows():
    data = tsv([["Trt", "R1", "R2", "R3"], ["A", 1, 2, 3], ["B", 4, 5, 7], ["C", 2, 2, 3], [], ["Trt", "R1", "R2", "R3"],
                ["A", 2, 3, 3], ["B", 5, 5, 6], ["C", 1, 3, 2]])
    res = run("pooled", data=data, names="")
    assert "A" in str(table(res, "mean")["rows"])


def test_same_numbers_with_or_without_headings():
    plain = run("friedman", data=tsv([[1, 2, 3], [4, 6, 5], [7, 9, 8]]), names="")
    headed = run("friedman", data=tsv([["Trt", "B1", "B2", "B3"], ["T1", 1, 2, 3], ["T2", 4, 6, 5], ["T3", 7, 9, 8]]),
                 names="")
    strip = lambda r: [s for s in r["sections"] if s["type"] == "table"]
    assert [t["rows"] for t in strip(plain)][1:] == [t["rows"] for t in strip(headed)][1:]


# ------------------------------------------------------------------ field explanations
def test_every_field_has_an_explanation():
    missing = [(m["id"], f["name"]) for m in catalog() for f in m["fields"] if not f.get("info")]
    assert not missing


# ------------------------------------------------------------------ errors in plain words
@pytest.mark.parametrize("mid, fields, expect", [
    ("split", {"a": ""}, "'Main plot levels (a)' is empty"),
    ("factorial", {"levels": "2, x"}, "contains 'x'"),
    ("rbd", {"data": "1\t2\n3\tabc\n5\t6"}, "Cell B2 contains 'abc'"),
    ("split", {"a": "3"}, "need 9 rows"),
])
def test_errors_name_the_field_or_cell(mid, fields, expect):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    with pytest.raises((ValueError, IndexError, KeyError)) as e:
        m["run"](f)
    assert expect in explain_error(m, f, e.value)


def test_python_jargon_is_translated():
    m = BY_ID["rbd"]
    msg = explain_error(m, {}, IndexError("list index out of range"))
    assert "layout this analysis expects" in msg and "index" not in msg.split("How to arrange")[0]


# ------------------------------------------------------------------ p values instead of marks
def test_fmt_p():
    assert fmt_p(1e-9) == "< 0.0001" and fmt_p(0.00009999) == "< 0.0001"
    assert fmt_p(0.0001) == 0.0001 and fmt_p(0.0009999) == 0.001 and fmt_p(0.00049) == 0.0005
    assert fmt_p(0.001) == 0.001 and fmt_p(0.012345) == 0.0123 and fmt_p(0.5) == 0.5
    from opstat_engine.common import p_text
    assert p_text(1e-9) == "< 0.0001" and p_text(0.00012345) == "0.0001" and p_text(0.012345) == "0.0123"


def test_marks_become_p_values():
    res = Result("t")
    res.table("A", ["Source", "F", "p-value", "Sig."], [["T", 9.1, 0.00004, sig_mark(0.00004)],
                                                       ["R", 1.2, 0.3456, sig_mark(0.3456)]])
    res.table("B", ["Pair", "r", "Sig."], [["x–y", 0.8, sig_mark(0.02)]])
    a, b = [s for s in res.to_dict()["sections"]]
    assert a["columns"] == ["Source", "F", "p-value"]                     # duplicate marks column dropped
    assert [r[2] for r in a["rows"]] == ["< 0.0001", 0.3456]
    assert b["columns"] == ["Pair", "r", "p-value"] and b["rows"][0][2] == 0.02
    assert res.raw_rows("A")[0][3] == "**"                               # unrounded rows are unchanged


@pytest.mark.parametrize("mid", [m["id"] for m in MODULES if m["id"] not in ("layout", "power")])
def test_no_significance_marks_in_any_example(mid):
    res = run(mid)
    for s in res["sections"]:
        if s["type"] == "table":
            for r in s["rows"]:      # NS stands only in a C.D. column (no C.D. applies when the F test is not significant)
                assert not any(str(v) in ("*", "**", "***", "****", "NS", "ns") and not (v == "NS" and c.startswith("C.D."))
                               for c, v in zip(s["columns"], r)), (mid, s["heading"], r)


# ------------------------------------------------------------------ blank template
def test_blank_template_has_headings_only():
    up = parse_upload("t.xlsx", base64.b64encode(data_sheet_xlsx(blank=True)).decode())
    assert up["rows"] == [["Factor A", "Factor B", "Replication", "Character 1", "Character 2"]]


def test_matrix_row_and_cell_caps():
    from opstat_engine.common import parse_matrix
    with pytest.raises(ValueError, match="more than 20,000 rows"):
        parse_matrix("1\n" * 20_001)
    with pytest.raises(ValueError, match="more than 200,000 cells"):
        parse_matrix("\n".join(" ".join(["1"] * 50) for _ in range(4_001)))


def test_zip_bomb_xlsx_and_non_zip_rejected():
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/worksheets/sheet1.xml", b"0" * 60_000_000)      # ~60 MB, compresses to a few KB
    bomb = base64.b64encode(buf.getvalue()).decode()
    with pytest.raises(ValueError, match="unreasonable size"):
        parse_upload("bomb.xlsx", bomb)
    with pytest.raises(ValueError, match="valid Excel"):
        parse_upload("fake.xlsx", base64.b64encode(b"not a zip at all").decode())


def test_missing_plot_error_carries_open_action():
    from modules import explain_error_action
    err = ValueError("Cell B3 is empty. If a plot is missing, use the 'with missing plots' analysis or CRD.")
    msg, action = explain_error_action(BY_ID["rbd"], {}, err)
    assert "missing plots" in msg
    assert action == {"label": "Open RBD with Missing Plots", "module": "missrbd"}
    assert explain_error_action(BY_ID["missrbd"], {}, err)[1] is None
    assert explain_error_action(BY_ID["rbd"], {}, ValueError("Something else."))[1] is None


def test_missing_plot_action_only_for_matching_modules():
    from modules import explain_error_action
    err = ValueError("Cell B3 is empty. Every cell of this table needs a value. If a plot is missing, use the "
                     "'with missing plots' analysis or CRD (unequal replication).")
    assert explain_error_action(BY_ID["lsd"], {}, err)[1] == {"label": "Open Latin Square with Missing Plots",
                                                              "module": "misslsd"}
    assert explain_error_action(BY_ID["rbd"], {}, err)[1]["module"] == "missrbd"
    assert explain_error_action(BY_ID["corr"], {}, err)[1] is None
    assert explain_error_action(BY_ID["multichar"], {}, err)[1] is None
    assert explain_error_action(BY_ID["rbd"], {}, ValueError("Fewer missing plots are needed."))[1] is None


def _xlsx_b64(wb):
    import io
    buf = io.BytesIO()
    wb.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def test_xlsx_cell_cap_ignores_formatted_empty_cells():
    from openpyxl import Workbook
    from openpyxl.styles import Border, PatternFill, Side
    wb = Workbook()
    ws = wb.active
    for r in range(1, 7):
        for c in range(1, 4):
            ws.cell(r, c, r * c)
    fill, side = PatternFill("solid", fgColor="FFFF00"), Side(style="thin")
    for row in ws.iter_rows(min_row=1, max_row=10_000, min_col=1, max_col=25):
        for cell in row:
            cell.fill = fill
            cell.border = Border(left=side)
    out = parse_upload("fmt.xlsx", _xlsx_b64(wb))
    assert out["n_rows"] == 6 and out["n_cols"] == 3


def test_xlsx_cell_cap_still_rejects_real_data():
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    for _ in range(4_001):
        ws.append([1] * 50)
    with pytest.raises(ValueError, match="more than 200,000 cells"):
        parse_upload("big.xlsx", _xlsx_b64(wb))
