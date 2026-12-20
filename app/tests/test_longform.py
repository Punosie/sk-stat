"""The standard data sheet (one row per plot): reading it — including labels typed only once per group — and
converting the Prism grouped-table and side-by-side layouts into it. Every analysis of the sheet must
match the same analysis of the grid it replaces."""
import base64
import io

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from fileio import data_sheet_xlsx, parse_upload
from helpers import tsv
from modules import BY_ID
from opstat_engine import convert, designs, longform, prism

rel = lambda v, r=1e-9: pytest.approx(v, rel=r, abs=1e-9)

# 3 natural enemies x 3 concentrations x 3 replications, labels written once per group (as in an Excel field book)
ENEMIES, CONCS = ["TCS", "TB", "T.JAP"], ["C1", "C2", "C3"]
GRID = np.array([[13, 13, 14], [15, 14, 14], [15, 14, 15],
                 [0, 1, 0], [1, 1, 1], [1, 2, 2],
                 [13, 12, 14], [29, 28, 27], [21, 20, 22]], float)


def merged_sheet():
    rows = [["NATURAL ENEMY", "CONC.", "REPLICA", "PAI"]]
    for i, (e, c) in enumerate((e, c) for e in ENEMIES for c in CONCS):
        for k in range(3):
            rows.append([e if (c == "C1" and k == 0) else "", c if k == 0 else "", f"R{k + 1}", GRID[i, k]])
    return tsv(rows)


def run(mid, **fields):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    return m["run"](f)


def test_merged_labels_are_filled_and_shaped():
    p = longform.parse(merged_sheet())
    assert p.filled
    assert p.factor_names == ["NATURAL ENEMY", "CONC."]
    assert p.levels == [ENEMIES, CONCS]
    assert p.rep_names == ["R1", "R2", "R3"]
    assert np.array_equal(p.grid(), GRID)


def test_plain_grid_is_not_a_sheet():
    assert longform.parse(tsv(GRID.tolist())) is None


def test_numeric_levels_left_of_replication_are_labels():
    p = longform.parse(tsv([["Dose", "Replication", "Yield"], [0, 1, 5], [0, 2, 6], [50, 1, 8], [50, 2, 9]]))
    assert p.levels == [["0", "50"]] and p.value_names == ["Yield"]


def test_factorial_from_sheet_matches_grid_and_statsmodels():
    long_ = run("factorial", data=merged_sheet(), design="crd")
    wide = designs.factorial(GRID.tolist(), [3, 3], ["NATURAL ENEMY", "CONC."], "crd")
    a, b = long_.raw_rows("ANOVA"), wide.raw_rows("ANOVA")
    assert [r[2] for r in a] == [rel(r[2]) for r in b]
    df = pd.DataFrame([(e, c, v) for i, (e, c) in enumerate((e, c) for e in ENEMIES for c in CONCS) for v in GRID[i]],
                      columns=["ne", "conc", "y"])
    ref = sm.stats.anova_lm(smf.ols("y ~ C(ne) * C(conc)", df).fit(), typ=2)
    ss = {r[0].strip(): r[2] for r in a}
    assert ss["NATURAL ENEMY"] == rel(ref.loc["C(ne)", "sum_sq"])
    assert ss["CONC."] == rel(ref.loc["C(conc)", "sum_sq"])
    assert ss["NATURAL ENEMY x CONC."] == rel(ref.loc["C(ne):C(conc)", "sum_sq"])
    assert ss["Error"] == rel(ref.loc["Residual", "sum_sq"])
    assert [r[0] for r in long_.raw_rows("Means of NATURAL ENEMY")] == ENEMIES


def test_two_way_from_sheet_matches_grouped_table():
    long_ = run("twoway", data=merged_sheet())
    grouped = prism.two_way_anova(GRID.reshape(3, 9), 3, ENEMIES, CONCS, ("NATURAL ENEMY", "CONC."))
    assert [r[1:3] for r in long_.raw_rows("ANOVA")] == [[rel(x) for x in r[1:3]] for r in grouped.raw_rows("ANOVA")]


def test_quick_paste_takes_combinations_and_counts_from_sheet():
    res = run("multichar", data=merged_sheet(), t="", r="", k="", design="crd")
    assert "9 treatments × 3 replications" in res.title
    with pytest.raises(ValueError, match="9 treatments"):
        run("multichar", data=merged_sheet(), t="3", r="3", k="1")


def test_several_characters_are_analysed_in_turn():
    sheet = tsv([["A", "B", "Rep", "Y", "H"]] + [[a, b, k + 1, GRID[i, k], 2 * GRID[i, k]]
                                                 for i, (a, b) in enumerate((a, b) for a in "xyz" for b in "pqr")
                                                 for k in range(3)])
    res = run("factorial", data=sheet, design="crd")
    y, h = res.raw_rows("Y: ANOVA"), res.raw_rows("H: ANOVA")
    assert [r[2] * 4 for r in y] == [rel(r[2]) for r in h]          # doubling the data quadruples every SS


def test_errors_are_clear():
    with pytest.raises(ValueError, match="not fully crossed"):
        longform.parse(tsv([["A", "B", "Rep", "Y"], ["a", "p", 1, 1], ["a", "q", 1, 2], ["b", "p", 1, 3],
                            ["b", "p", 2, 4]]))
    with pytest.raises(ValueError, match="appears twice"):
        longform.parse(tsv([["T", "Rep", "Y"], ["a", 1, 1], ["a", 1, 2], ["b", 1, 3], ["b", 2, 4]]))
    with pytest.raises(ValueError, match="needs 2 factor columns"):
        run("split", data=tsv([["T", "Rep", "Y"], ["a", 1, 1], ["a", 2, 2], ["b", 1, 3], ["b", 2, 4]]))


# ------------------------------------------------------------------ converting other layouts
def sheet_of(res):
    return longform.parse(res.use["data"])


def test_convert_no_longer_offers_a_grid_layout():
    assert "grid" not in convert.LAYOUTS
    assert not any("opstat" in v.lower() for v in convert.LAYOUTS.values())
    with pytest.raises(ValueError, match="Could not recognise the layout"):
        convert.convert(tsv(GRID.tolist()))
    with pytest.raises(ValueError, match="Unknown layout"):
        convert.convert(tsv(GRID.tolist()), "bogus")


def test_convert_legacy_layout_values_act_as_auto():
    plots = "Trt\tRep\tY\nA\t1\t2\nA\t2\t3\nB\t1\t4\nB\t2\t5"
    ref = convert.convert(plots, "auto")
    for legacy in ("", "grid"):
        assert convert.convert(plots, legacy).use == ref.use
        with pytest.raises(ValueError, match="Could not recognise the layout"):
            convert.convert(tsv(GRID.tolist()), legacy)


def test_convert_output_has_no_opstat_layout_table():
    res = convert.convert(tsv(GRID.reshape(3, 9).tolist()), "grouped", "Enemy, Conc", "3", "TCS, TB, T.JAP; C1, C2, C3", "PAI")
    p = sheet_of(res)
    assert p.levels == [ENEMIES, CONCS] and p.value_names == ["PAI"]
    assert np.array_equal(p.grid(), GRID)
    assert res.use["modules"][:2] == ["multichar", "factorial"]
    assert not any("opstat" in str(s.get("heading", "")).lower() for s in res.sections)


def test_convert_prism_grouped_table_with_headings():
    head = [""] + [c if k == 0 else "" for c in CONCS for k in range(3)]
    text = tsv([head] + [[e] + GRID[3 * i:3 * i + 3].ravel().tolist() for i, e in enumerate(ENEMIES)])
    p = sheet_of(convert.convert(text, "grouped", "Enemy, Conc", reps="3"))
    assert p.levels == [ENEMIES, CONCS]
    assert np.array_equal(p.grid(), GRID)


def test_convert_characters_side_by_side_and_blocks():
    side = tsv([["Trt", "Y1", "Y2", "Y3", "H1", "H2", "H3"]]
               + [[f"T{i + 1}"] + GRID[i].tolist() + (2 * GRID[i]).tolist() for i in range(9)])
    p = sheet_of(convert.convert(side, "side", reps="3"))
    assert p.value_names == ["Y", "H"] and np.array_equal(p.Y[1], 2 * GRID)
    blocks = tsv(GRID.reshape(3, 9).tolist()) + "\n\n" + tsv((2 * GRID).reshape(3, 9).tolist())
    q = sheet_of(convert.convert(blocks, "grouped", reps="3", chars="Y, H"))
    assert np.array_equal(q.Y, p.Y)


def test_convert_keeps_missing_plots():
    G = GRID.reshape(3, 9).tolist()
    G[0][7] = "*"                                                    # treatment 3 (row 0, column level 3), replication 2
    p = sheet_of(convert.convert(tsv(G), "grouped", reps="3"))
    assert np.isnan(p.Y[0, 2, 1]) and int(np.isnan(p.Y).sum()) == 1


def test_template_workbook_uploads_as_a_sheet(client):
    up = parse_upload("t.xlsx", base64.b64encode(data_sheet_xlsx()).decode())
    assert up["sheets"] == ["Data", "Table layout", "How to fill"] and up["long_guess"]
    p = longform.parse("\n".join("\t".join(r) for r in up["rows"]))
    assert p.factor_names == ["Nitrogen", "Variety"] and p.value_names == ["Yield", "Plant height"]
    r = client.get("/api/template")
    assert r.status_code == 200 and r.content[:2] == b"PK"
    filled = client.post("/api/template", json={"data": convert.convert(merged_sheet()).use["data"]})
    from openpyxl import load_workbook
    ws = load_workbook(io.BytesIO(filled.content))["Data"]
    assert [c.value for c in ws[1]] == ["NATURAL ENEMY", "CONC.", "Replication", "PAI"]
    assert ws.max_row == 28
