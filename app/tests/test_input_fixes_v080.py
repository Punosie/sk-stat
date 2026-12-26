"""Input reading behind the v0.8.0 analyses: dose columns, level numbers, infinite values, treatment order of a Latin square,
repeated names, and one labelled table per character."""
import numpy as np
import pytest
import statsmodels.formula.api as smf
from helpers import table
from modules import BY_ID, MODULES
from opstat_engine import covariance as cov
from opstat_engine.common import CELL_OFFSET, cell_ref
from pandas import DataFrame

DOSE_ROWS = [(0, 24.6, 23.1, 25.8, 24.0), (30, 31.5, 30.2, 32.9, 30.8), (60, 36.8, 35.1, 37.4, 36.0), (120, 41.2, 39.7, 42.6, 40.1)]
ROWS = {"Control": (31.2, 29.8, 32.5, 30.4), "FYM": (34.1, 33.0, 36.2, 33.9), "Urea": (38.4, 36.9, 40.1, 37.2), "NPK": (41.0, 40.3, 42.8, 38.9)}


def lines(rows, sep="\t"):
    return "\n".join(sep.join(map(str, r)) for r in rows)


def run(mid, **kw):
    return BY_ID[mid]["run"]({**{x["name"]: str(x.get("default", "")) for x in BY_ID[mid]["fields"]}, **kw})


def notes(res):
    return " ".join(s["text"] for s in res.sections if s["type"] == "note")


def anova(res):
    return {r[0].strip(): r for r in res.raw_rows("ANOVA")}


# ------------------------------------------------------------------ 1. dose column without a heading
@pytest.mark.parametrize("design", ["rbd", "crd"])
@pytest.mark.parametrize("sep", ["\t", ",", " "])
def test_unheaded_dose_column_is_not_a_replication(design, sep):
    res = run("trend", data=lines(DOSE_ROWS, sep), doses="0,30,60,120", design=design)
    d = DataFrame([{"x": r[0], "R": j, "y": v} for r in DOSE_ROWS for j, v in enumerate(r[1:])])
    block = "C(R) + " if design == "rbd" else ""
    full = smf.ols(f"y ~ {block}C(x)", d).fit()
    ss = smf.ols(f"y ~ {block}1", d).fit().ssr - smf.ols(f"y ~ {block}x", d).fit().ssr
    a = anova(res)
    assert a["Error"][1:4] == [full.df_resid, pytest.approx(full.ssr, abs=5e-5), pytest.approx(full.mse_resid, abs=5e-5)]
    assert a["Linear"][4] == pytest.approx(ss / full.mse_resid, rel=1e-7, abs=5e-5)
    assert [r[:2] for r in res.raw_rows("Dose means")] == [[0, 4], [30, 4], [60, 4], [120, 4]]
    assert "read as the dose of each row" in notes(res)
    if design == "rbd":
        assert a["Error"][3] == pytest.approx(0.04639, abs=5e-6) and a["Linear"][4] == pytest.approx(12028.781, abs=5e-4)
    # the same as the table with the doses in the Doses box only
    assert anova(run("trend", data=lines(r[1:] for r in DOSE_ROWS), doses="0,30,60,120", design=design)) == a


def test_row_numbers_in_front_of_the_values_are_refused():
    with pytest.raises(ValueError, match="only the row numbers 1, 2, 3"):
        run("trend", data=lines((i, *r[1:]) for i, r in enumerate(DOSE_ROWS, 1)), doses="0,30,60,120")


# ------------------------------------------------------------------ 2. level numbers are not doses
@pytest.mark.parametrize("names", [["N0", "N1", "N2", "N3"], ["N1", "N2", "N3", "N4"], [0, 1, 2, 3]])
def test_level_numbers_need_typed_doses(names):
    head = "Dose\tR1\tR2\tR3\tR4\n"
    data = head + lines((n, *r[1:]) for n, r in zip(names, DOSE_ROWS))
    with pytest.raises(ValueError, match="look like level numbers and not doses. Type the dose"):
        run("trend", data=data)
    assert [r[0] for r in run("trend", data=data, doses="0, 1, 2, 3").raw_rows("Dose means")] == [0, 1, 2, 3]
    assert [r[0] for r in run("trend", data=data, doses="0, 30, 60, 120").raw_rows("Dose means")] == [0, 30, 60, 120]


# ------------------------------------------------------------------ 3. infinite values
@pytest.mark.parametrize("bad", ["inf", "-inf", "Infinity", "1e400", "-1E+999", "-nan"])
@pytest.mark.parametrize("mid", [m["id"] for m in MODULES if any(x["name"] == "data" for x in m["fields"])])
def test_every_analysis_names_an_infinite_cell(mid, bad):
    rows = [ln.split("\t") for ln in BY_ID[mid]["fields"][0]["default"].split("\n")]
    i = len(rows) - 1
    CELL_OFFSET.set((0, 0))
    j = 0 if mid == "survival" else len(rows[i]) - 1                    # its last column holds group names
    rows[i][j] = bad
    with pytest.raises(ValueError, match=f"Cell {cell_ref(i + 1, j + 1)} contains '{bad.replace('+', '[+]')}'"):
        run(mid, data=lines(rows))


def test_infinite_values_in_a_labelled_table_and_a_sheet():
    table_ = "Treatment\tR1\tR2\nA\t3\t4\nB\tinf\t5\nC\t6\t8"
    sheet = "Treatment\tRep\tYield\nA\t1\t3\nA\t2\t4\nB\t1\t1e400\nB\t2\t5"
    for mid, data, cell in (("rbd", table_, "B3"), ("crd", sheet, "C4"), ("dunnett", table_, "B3"), ("multichar", sheet, "C4")):
        with pytest.raises(ValueError, match=f"Cell {cell} contains"):
            run(mid, data=data)
    with pytest.raises(ValueError, match="'Hypothesised mean' contains 'inf'"):
        run("t1", mu="inf")


def test_missing_marks_and_names_are_not_infinite_values():
    grid = [["Treatment", "R1", "R2", "R3"], ["A", 3, 4, 6], ["B", 5, "*", 7], ["C", 6, 8, 9]]
    want = run("missrbd", data=lines(grid)).raw_rows("ANOVA")
    for mark in ("nan", "NaN", "NA", "-"):
        grid[2][2] = mark
        assert run("missrbd", data=lines(grid)).raw_rows("ANOVA") == want
    named = "Variety\tRep\tYield\nInf\t1\t3\nInf\t2\t4\nMet\t1\t6\nMet\t2\t5"
    assert [r[0] for r in run("crd", data=named).raw_rows("Treatment means")] == ["Inf", "Met"]


# ------------------------------------------------------------------ 4. order of the treatments
def test_latin_square_contrasts_follow_the_first_row_of_the_grid():
    res = run("contrasts", design="lsd")
    f = {x["name"]: x["default"] for x in BY_ID["contrasts"]["fields"]}
    Y = [list(map(float, ln.split("\t")[1:])) for ln in f["data"].split("\n")[1:]]
    T = [ln.split("\t") for ln in f["trt"].split("\n")]
    mean = {t: np.mean([y for a, b in zip(Y, T) for y, u in zip(a, b) if u == t]) for t in T[0]}
    got = {r[0]: r[1] for r in res.raw_rows("Tests of the contrasts")}
    assert got["Urea vs NPK"] == pytest.approx(mean["Urea"] - mean["NPK"], abs=1e-9)
    assert got["FYM vs fertilisers"] == pytest.approx(2 * mean["FYM"] - mean["Urea"] - mean["NPK"], abs=1e-9)
    assert "in the order of the first row of the treatment grid: Control, FYM, Urea, NPK" in notes(res)
    for r in run("dunnett", design="lsd").raw_rows("Comparison"):
        assert r[2] == pytest.approx(mean[r[0]], abs=1e-9)


@pytest.mark.parametrize("design", ["rbd", "crd", "lsd"])
def test_every_contrast_is_written_out_with_names(design):
    assert run("contrasts", design=design).raw_rows("What each contrast compares") == [
        ["Control vs rest", "3 × Control − FYM − Urea − NPK"], ["FYM vs fertilisers", "2 × FYM − Urea − NPK"],
        ["Urea vs NPK", "Urea − NPK"]]


# ------------------------------------------------------------------ 5. wording
def test_notes_read_well():
    text = notes(run("trend", data=lines(DOSE_ROWS), doses="0,30,60,120")) + notes(run("ancova"))
    assert "p < 0.0001" in text and "= <" not in text
    flat = notes(run("dunnett", design="crd", data="A\t10\t12\t11\nB\t12\t10\t13\nC\t11\t13\t10", control="A"))
    assert "where it is given, a larger difference is significant" in flat


def test_mauchly_note_gives_the_real_reason():
    rng = np.random.default_rng(1)
    y = rng.normal(50, 3, (8, 2)).round(1)
    rows = [("AB"[i % 2], i // 2, a, b, round(2 * b - a, 1)) for i, (a, b) in enumerate(y)]
    res = cov.repeated_measures(cov.read_plots(lines(rows), "Repeated measures"))
    assert "exactly related" in notes(res) and "at least" not in notes(res)
    few = cov.repeated_measures(cov.read_plots(lines((t, r, *v) for (t, r), v in zip(
        [("A", 1), ("A", 2), ("B", 1), ("B", 2)], rng.normal(5, 1, (4, 5)))), "Repeated measures"))
    assert "needs at least 4 error degrees of freedom between plots and this trial has 2" in notes(few)


@pytest.mark.parametrize("head", ["", "Treatment\tR1\tR2\tR3\n"])
@pytest.mark.parametrize("mid", ["dunnett", "contrasts"])
@pytest.mark.parametrize("design", ["rbd", "crd"])
def test_a_repeated_treatment_name_is_named(mid, head, design):
    data = head + "A\t31.1\t29.5\t33.2\nB\t35.1\t36.2\t34.8\nA\t30.2\t31.9\t33.3\nC\t38.1\t36.6\t37.7"
    with pytest.raises(ValueError, match="'A' occurs more than once"):
        run(mid, data=data, design=design, control="A")


def test_a_sheet_without_headings_may_repeat_names():
    sheet = lines((t, f"R{j}", v) for t, r in ROWS.items() for j, v in enumerate(r, 1))
    assert run("dunnett", data=sheet).raw_rows("Comparison") == run("dunnett").raw_rows("Comparison")


# ------------------------------------------------------------------ 6. one labelled table per character
BLOCK = lines((n, *r) for n, r in ROWS.items())
SECOND = lines((n, *(round(2 * v + k * j, 1) for j, v in enumerate(r))) for k, (n, r) in enumerate(ROWS.items()))
HEAD = "Treatment\tR1\tR2\tR3\tR4\n"
DOSED = [HEAD.replace("Treatment", "Nitrogen") + lines((r[0], *(v * f for v in r[1:])) for r in DOSE_ROWS) for f in (1, 1.5)]


def tables(res, prefix=""):
    return [(s["heading"], s["_raw"]) for s in res.sections if s["type"] == "table" and s["heading"].startswith(prefix)]


@pytest.mark.parametrize("mid,blocks,named", [
    (mid, blocks, named)
    for mid in ("rbd", "dunnett", "contrasts", "friedman", "factorial")
    for blocks in ([BLOCK, SECOND], [HEAD + BLOCK, HEAD + SECOND]) for named in (True, False) if named or blocks[0] != BLOCK
] + [("trend", DOSED, True), ("trend", DOSED, False)])
def test_each_character_equals_its_own_result(mid, blocks, named):
    kw = {"levels": "2, 2"} if mid == "factorial" else {}
    names = ["Yield", "Height"] if named else ["Character 1", "Character 2"]
    joint = run(mid, data="\n\n".join((n + "\n" if named else "") + b for n, b in zip(names, blocks)), **kw)
    for name, b in zip(names, blocks):
        alone = tables(run(mid, data=b, **kw))
        got = [(h.split(f"{name}: ", 1)[1], raw) for h, raw in tables(joint) if f"{name}: " in h]
        assert alone and got[:len(alone)] == alone


def test_blank_rows_in_one_sheet_are_still_only_spacers():
    rows = [f"{t}\t{j}\t{v}" for t, r in ROWS.items() for j, v in enumerate(r, 1)]
    head = "Treatment\tRep\tYield\n"
    spaced = head + "\n\n".join("\n".join(rows[i:i + 4]) for i in range(0, 16, 4))
    assert run("rbd", data=spaced).raw_rows("ANOVA") == run("rbd", data=head + "\n".join(rows)).raw_rows("ANOVA")


def test_infinite_value_through_the_api(client):
    r = client.post("/api/analyze/rbd", json={"fields": {"data": "A\t3\t4\nB\tinf\t5\nC\t6\t8", "names": "", "method": "lsd"}})
    assert r.status_code == 400 and "Cell B2 contains 'inf'" in r.json()["detail"]
    assert table(client.post("/api/analyze/rbd", json={"fields": {"data": BLOCK, "names": "", "method": "lsd"}}).json(), "ANOVA")
