"""Excel export: numbers stay numbers with sensible formats, styled headers, embedded graphs, input sheet."""
import base64
import io

import pytest
from fileio import _number_format, export_xlsx
from modules import BY_ID
from openpyxl import load_workbook

# 1 x 1 white PNG
PNG = base64.b64encode(bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c63f8ffff3f0005fe02fea7d6a4"
    "e50000000049454e44ae426082")).decode()


def _run(mid):
    m = BY_ID[mid]
    return m["run"]({f["name"]: str(f.get("default", "")) for f in m["fields"]}).to_dict()


def test_number_formats_keep_significant_digits():
    assert _number_format(0.09824, "SE") == "0.00000"
    assert _number_format(-0.001581, "Estimate") == "0.000000"
    assert _number_format(25.3, "Mean") == "0.0000"
    assert _number_format(1.7523e-05, "p-value") == "0.0000E+00"
    assert _number_format(0.7225, "P value") == "0.0000"
    assert _number_format(12345.678, "SS") == "#,##0.0000"
    assert _number_format(2.5e9 + 0.5, "SS") == "#,##0.0000" and _number_format(5.5e12 + 0.25, "SS") == "#,##0.0000"
    assert _number_format(3e9, "SS") == "#,##0"                      # whole numbers need no decimals
    assert _number_format(3.2e-6, "Estimate") == "0.0000E+00"
    assert _number_format(3.2e-6, "p-value") == "0.0000E+00" and _number_format(0.00012, "p-value") == "0.0000"
    assert _number_format(0.0001, "SE") == "0.0000000"
    assert _number_format(8, "df") == "0"


def test_workbook_layout_formats_images_and_inputs():
    res = _run("rbd")
    chart_i = next(i for i, s in enumerate(res["sections"]) if s["type"] == "table" and s["heading"].startswith("Mean comparison"))
    data = export_xlsx(res, [{"i": chart_i, "png": PNG, "w": 600, "h": 200}], [["Design", "RBD"], ["Data", "1\t2\n3\t4"]], "RBD (One Factor)")
    wb = load_workbook(io.BytesIO(data))
    assert wb.sheetnames == ["Results", "Input data"]
    ws = wb["Results"]
    assert ws["A2"].value == "Randomized Block Design (RBD)"
    assert "RBD (One Factor)" in ws["A3"].value
    assert "without any claim of accuracy" in ws["A4"].value and "verify before use" in ws["A4"].value
    cells = {c.value: c for row in ws.iter_rows() for c in row if c.value is not None}
    head = cells["Source of variation"]
    assert head.border.top.style == "medium" and head.border.bottom.style == "thin" and head.font.bold      # ruled
    # p values read '< 0.0001' or carry four decimals; no significance marks
    assert any(c.value == "< 0.0001" for row in ws.iter_rows() for c in row)
    p_head = next(c for row in ws.iter_rows() for c in row if c.value == "p-value")
    p_vals = [ws.cell(row=r, column=p_head.column).value for r in range(p_head.row + 1, p_head.row + 3)]
    assert all(v == "< 0.0001" or (isinstance(v, float) and v == round(v, 4)) for v in p_vals if v is not None)
    assert not any(c.value in ("**", "*", "NS") for row in ws.iter_rows() for c in row)
    assert len(ws._images) == 1
    assert int(ws.page_setup.paperSize) == int(ws.PAPERSIZE_A4) and ws.sheet_properties.pageSetUpPr.fitToPage
    assert "&P" in ws.oddFooter.right.text
    wi = wb["Input data"]
    assert wi["A3"].value == "Design" and wi["B3"].value == "RBD"
    assert [wi["B4"].value, wi["C4"].value, wi["B5"].value, wi["C5"].value] == [1, 2, 3, 4]   # data grid as numbers


def test_every_module_exports():
    for mid in ("oneway", "twoway", "rsm", "layout", "multichar", "splitsplit", "survival"):
        wb = load_workbook(io.BytesIO(export_xlsx(_run(mid))))
        assert wb["Results"].max_row > 5, mid


def test_exported_cells_use_four_decimal_formats_at_every_magnitude():
    from opstat_engine.common import Result
    res = Result("magnitudes")
    res.table("T", ["Name", "Value"], [["small", 3.2e-6], ["mid", 0.123456], ["unit", 12.34567], ["large", 98765.43219],
                                       ["huge", 2.5e9 + 0.1234], ["whole", 4000000000.0]])
    ws = load_workbook(io.BytesIO(export_xlsx(res.to_dict())))["Results"]
    got = {ws.cell(row=r, column=1).value: ws.cell(row=r, column=2) for r in range(1, ws.max_row + 1)
           if ws.cell(row=r, column=1).value in ("small", "mid", "unit", "large", "huge", "whole")}
    assert got["small"].number_format == "0.0000E+00"
    assert got["mid"].number_format == "0.0000"
    assert got["unit"].number_format == "0.0000"
    assert got["large"].number_format == "#,##0.0000"
    assert got["huge"].number_format == "#,##0.0000"
    assert got["whole"].number_format == "#,##0"
    assert got["large"].value == pytest.approx(98765.4322, abs=1e-9)    # value shown to 4 dp, not 2


def test_xlsx_carries_cite_line():
    data = export_xlsx(_run("rbd"))
    ws = load_workbook(io.BytesIO(data))["Results"]
    assert "How to cite: https://sk-stat.vercel.app/cite" in ws["A4"].value
    assert "verify before use" in ws["A4"].value


def test_graph_sits_under_its_heading_and_long_labels_wrap():
    res = _run("rbd")
    i = next(i for i, s in enumerate(res["sections"]) if (s.get("heading") or "").startswith("Mean comparison"))
    ws = load_workbook(io.BytesIO(export_xlsx(res, [{"i": i, "png": PNG, "w": 600, "h": 200}])))["Results"]
    rows = {str(ws.cell(row=r, column=1).value): r for r in range(1, ws.max_row + 1)}
    head = next(r for v, r in rows.items() if v.startswith("Mean comparison"))
    assert ws._images[0].anchor._from.row + 1 == head + 1
    levene = next(r for v, r in rows.items() if v.startswith("Levene F"))
    assert ws.cell(row=levene, column=1).alignment.wrap_text and ws.row_dimensions[levene].height >= 30
    assert "A4:F4" in [str(m) for m in ws.merged_cells.ranges] and ws["A4"].alignment.wrap_text


def test_every_sheet_named_in_the_template_reads_the_standard_layout():
    """The newer analyses listed on 'How to fill' give the same ANOVA from the standard sheet as from their own example."""
    from fileio import TEMPLATE_DESIGNS
    listed = " ".join(d[3] for d in TEMPLATE_DESIGNS)
    for name in ("Dunnett", "Contrasts", "Dose Trend", "ANCOVA", "Repeated Measures", "Alpha Lattice", "AMMI", "GGE"):
        assert name in listed
    for mid in ("dunnett", "contrasts", "trend"):
        fields = {f["name"]: f.get("default", "") for f in BY_ID[mid]["fields"]}
        head, *body = [line.split("\t") for line in fields["data"].split("\n")]
        long = "\n".join(["Treatment\tReplication\tYield"] + ["\t".join((r[0], c, v)) for r in body for c, v in zip(head[1:], r[1:])])
        a, b = (BY_ID[mid]["run"](x).to_dict()["sections"] for x in (fields, {**fields, "data": long}))
        a, b = ([s["rows"] for s in x if s["type"] == "table"] for x in (a, b))
        assert a == b, mid
