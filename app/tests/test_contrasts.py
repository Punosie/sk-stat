"""Dunnett's test, treatment contrasts and dose trends against independent references: numerical integration of the
multivariate t for Dunnett, statsmodels OLS for everything else. SciPy's stats.dunnett is not used as the reference: it
integrates with random numbers, so its p values are not repeatable to 5e-5."""
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf
from helpers import load, table
from modules import BY_ID
from opstat_engine import contrasts as K
from scipy import integrate, special, stats
from statsmodels.stats.anova import anova_lm

TOL = dict(abs=5e-5, rel=1e-7)
RNG = np.random.default_rng(20261226)
SQUARE = [list("ABCDE"[i:] + "ABCDE"[:i]) for i in range(5)]


def close(v):
    return pytest.approx(v, **TOL)


def p_dunnett(t, ratios, df):
    """Two-sided adjusted p: adaptive quadrature over the error SD, trapezium rule over the control mean (its error is far
    below 1e-12 for a normal density), instead of the engine's fixed Gauss rules."""
    r, z = np.asarray(ratios, float)[:, None], np.linspace(-10, 10, 801)
    w, m = stats.norm.pdf(z) * (z[1] - z[0]), np.sqrt(r) * z

    def f(s):
        a = abs(t) * s * np.sqrt(1 + r)
        return float(w @ np.prod(special.ndtr(m + a) - special.ndtr(m - a), axis=0)) * stats.chi.pdf(s * math.sqrt(df), df) * math.sqrt(df)
    return 1 - integrate.quad(f, 0, 6, epsabs=1e-10, epsrel=1e-10, limit=200, points=[0.5, 1, 1.5])[0]


def frame(rows):
    return pd.DataFrame([{"T": f"T{i}", "R": j, "y": v} for i, row in enumerate(rows) for j, v in enumerate(row)])


def grid(t=5, r=4, spread=1.2):
    return (30 + spread * np.arange(t)[:, None] + RNG.normal(0, 1.2, (t, r)) + RNG.normal(0, 1, r)).round(2)


GRID, UNEQUAL = grid(), [list(row[:n]) for row, n in zip(grid(4, 6), (6, 4, 5, 3))]
LATIN = (grid(5, 5) + np.array([[1.5 * "ABCDE".index(c) for c in row] for row in SQUARE])).round(2)
FACT = grid(6, 3)


def cases(name):
    """(Trial, fitted OLS model, data frame with the treatment column T)"""
    if name == "crd":
        d = frame(UNEQUAL)
        return K.trial("crd", UNEQUAL, [f"T{i}" for i in range(4)]), smf.ols("y ~ C(T)", d).fit(), d
    if name == "rbd":
        d = frame(GRID)
        return K.trial("rbd", GRID.tolist(), [f"T{i}" for i in range(5)]), smf.ols("y ~ C(T) + C(R)", d).fit(), d
    if name == "lsd":
        d = pd.DataFrame([{"T": SQUARE[i][j], "R": i, "Col": j, "y": LATIN[i, j]} for i in range(5) for j in range(5)])
        return K.trial("lsd", LATIN.tolist(), trt=SQUARE), smf.ols("y ~ C(T) + C(R) + C(Col)", d).fit(), d
    d = frame(FACT)
    d["A"], d["B"] = [f"A{int(s[1]) // 3 + 1}" for s in d["T"]], [f"B{int(s[1]) % 3 + 1}" for s in d["T"]]
    crd = name == "factcrd"
    return (K.trial(name, FACT.tolist(), [f"T{i}" for i in range(6)], levels=[2, 3]),
            smf.ols("y ~ C(T)" + ("" if crd else " + C(R)"), d).fit(), d)


def check_dunnett(rows, d, col, control, fit):
    mse, df = fit.mse_resid, int(fit.df_resid)
    m, n = d.groupby(col)["y"].mean(), d.groupby(col)["y"].size()
    others = [k for k in m.index if k != control]
    ratios = [n[k] / n[control] for k in others]
    assert [r[0] for r in rows[1:]] == others and rows[0][2] == close(m[control])
    for r, k in zip(rows[1:], others):
        se = math.sqrt(mse * (1 / n[k] + 1 / n[control]))
        assert r[2:6] == [close(m[k]), close(m[k] - m[control]), close(se), close((m[k] - m[control]) / se)]
        assert r[6] == close(p_dunnett(r[5], ratios, df))
        assert p_dunnett(float(r[7]) / se, ratios, df) == pytest.approx(0.05, abs=1e-7)      # so d is good to 1e-6
        assert p_dunnett(float(r[8]) / se, ratios, df) == pytest.approx(0.01, abs=1e-7)


@pytest.mark.parametrize("name", ["crd", "rbd", "lsd", "factorial", "factcrd"])
def test_dunnett_matches_integration_and_ols(name):
    tr, fit, d = cases(name)
    control = "B" if name == "lsd" else "T1"
    res = K.dunnett(tr, control)
    check_dunnett(res.raw_rows("Comparison with the control"), d, "T", control, fit)
    if name.startswith("fact"):                       # T1 = A1 B2, so factor A is compared with A1 and B with B2
        check_dunnett(res.raw_rows("control: A"), d, "A", "A1", fit)
        check_dunnett(res.raw_rows("control: B"), d, "B", "B2", fit)


def test_dunnett_plantgrowth():
    d = load("PlantGrowth").rename(columns={"group": "T", "weight": "y"})
    tr = K.trial("crd", [list(g["y"]) for _, g in d.groupby("T")], ["ctrl", "trt1", "trt2"])
    check_dunnett(K.dunnett(tr, "CTRL ").raw_rows("Comparison"), d, "T", "ctrl", smf.ols("y ~ C(T)", d).fit())


@pytest.mark.parametrize("name", ["crd", "rbd", "lsd"])
def test_contrasts_match_ols(name):
    tr, fit, d = cases(name)
    t = len(tr.names)
    sets = {"first": [t - 1] + [-1] * (t - 1), "ends": [1] + [0] * (t - 2) + [-1], "mix": [1, 1, -2] + [0] * (t - 3)}
    text = "\n".join(f"{k}: {', '.join(map(str, c))}" for k, c in sets.items())
    rows = K.contrasts(tr, text).raw_rows("Tests of the contrasts")
    table_ = {r[0].strip(): r for r in K.contrasts(tr, text).raw_rows("ANOVA")}
    names = list(fit.params.index)
    for row, (k, c) in zip(rows, sets.items()):
        L = np.zeros(len(names))
        for lev, cc in zip(tr.names[1:], c[1:]):
            L[names.index(f"C(T)[T.{lev}]")] = cc
        ref = fit.t_test(L)
        assert row[1] == close(ref.effect[0]) and row[3] == close(ref.sd[0, 0])
        assert row[4] == close(ref.tvalue[0, 0]) and row[5] == close(ref.tvalue[0, 0] ** 2) and row[6] == close(ref.pvalue)
        # SS: extra residual SS of the model with this contrast forced to zero
        assert table_[k][2] == close(float(fit.f_test(L).fvalue) * fit.mse_resid)


def test_orthogonal_set_adds_up_and_the_others_are_named():
    tr = K.trial("rbd", GRID[:4].tolist())
    res = K.contrasts(tr, "a: 3 -1 -1 -1\nb: 0, 2, -1, -1\n0, 0, 1/2, -1/2")
    a = {r[0].strip(): r for r in res.raw_rows("ANOVA")}
    assert a["a"][2] + a["b"][2] + a["Contrast 3"][2] == pytest.approx(a["Treatments"][2], abs=1e-9)
    assert any(s.get("heading") == "Orthogonal" for s in res.sections)
    part = {r[0].strip(): r for r in K.contrasts(tr, "a: 3 -1 -1 -1").raw_rows("ANOVA")}
    assert part["Remaining treatment variation"][1:3] == [2, pytest.approx(a["b"][2] + a["Contrast 3"][2], abs=1e-9)]
    res = K.contrasts(tr, "a: 3 -1 -1 -1\nb: 1, -1, 0, 0")
    assert "a and b" in next(s for s in res.sections if s.get("heading") == "Not orthogonal")["text"]
    # orthogonal for equal replication, not for unequal replication
    uneq = K.contrasts(K.trial("crd", UNEQUAL), "a: 3 -1 -1 -1\nb: 0, 2, -1, -1")
    assert any(s.get("heading") == "Not orthogonal" for s in uneq.sections)


DOSES = {"equal": [0, 40, 80, 120, 160], "unequal": [0, 25, 50, 100, 200], "decimal": [0, 0.5, 1, 4, 10]}


@pytest.mark.parametrize("spacing", DOSES)
@pytest.mark.parametrize("design", ["rbd", "crd"])
def test_trend_matches_sequential_ols(spacing, design):
    x = DOSES[spacing]
    data = GRID.tolist() if design == "rbd" else [list(r[:n]) for r, n in zip(GRID, (4, 3, 4, 2, 3))]
    d = frame(data)
    d["x"] = [x[int(s[1])] / max(x) for s in d["T"]]
    block = "C(R) + " if design == "rbd" else ""
    full = smf.ols(f"y ~ {block}C(T)", d).fit()
    fits = [smf.ols("y ~ " + block + (" + ".join(f"I(x**{j})" for j in range(1, k + 1)) if k else "1"), d).fit() for k in range(4)]
    res = K.dose_trend(K.trial(design, data), x)
    a = {r[0].strip(): r for r in res.raw_rows("ANOVA")}
    for k, name in enumerate(("Linear", "Quadratic", "Cubic"), 1):
        ss = fits[k - 1].ssr - fits[k].ssr
        assert a[name][2] == close(ss) and a[name][4] == close(ss / full.mse_resid)
        assert a[name][5] == close(stats.f.sf(ss / full.mse_resid, 1, full.df_resid))
        row = next(r for r in res.raw_rows("Fitted equations") if r[0] == name)
        lof = anova_lm(fits[k], full).iloc[1]                  # pure error = the design's error
        assert row[6:9] == [int(lof["df_diff"]), close(lof["F"]), close(lof["Pr(>F)"])]
        eq = smf.ols("y ~ " + " + ".join(f"I(x**{j})" for j in range(1, k + 1)), d).fit().params
        assert [v * max(x) ** j for j, v in enumerate(row[1:2 + k])] == [close(v) for v in eq]
        assert row[5] == close((fits[0].ssr - fits[k].ssr) / (fits[0].ssr - full.ssr))
    assert a["Remainder (lack of fit)"][1:3] == [1, close(fits[3].ssr - full.ssr)]


def test_equally_spaced_doses_give_the_textbook_coefficients():
    P = {4: ([-3, -1, 1, 3], [1, -1, -1, 1], [-1, 3, -3, 1]), 5: ([-2, -1, 0, 1, 2], [2, -1, -2, -1, 2], [-1, 2, 0, -2, 1])}
    for t, want in P.items():
        got = [K._tidy(c).tolist() for c in K.orthogonal_polynomials(np.arange(t) * 30, np.full(t, 4), 3)]
        assert got == [list(map(float, w)) for w in want]


def test_turning_point_of_a_quadratic():
    x = np.array([0, 40, 80, 120, 200.0])
    noise = np.array([[.1, -.1, .2, -.2], [-.2, .2, .1, -.1], [.1, .1, -.2, 0], [0, -.1, -.1, .2], [-.1, .2, 0, -.1]])
    Y = (20 + 0.3 * x - 0.001 * x ** 2)[:, None] + noise
    c2, c1, _ = np.polyfit(np.repeat(x, 4), Y.ravel(), 2)
    assert K.dose_trend(K.trial("rbd", Y.tolist()), list(x)).raw("turning_point") == close(-c1 / 2 / c2)


@pytest.mark.parametrize("shift", [1e4, 1e6])
def test_adding_a_constant_changes_nothing(shift):
    def numbers(k):
        tr = K.trial("rbd", (GRID + k).tolist())
        parts = [(K.dunnett(tr, "T1"), "Comparison", (3, 4, 5, 6, 7)), (K.contrasts(tr, "a: 1,-1,0,0,0"), "Tests", range(1, 7)),
                 (K.contrasts(tr, "a: 1,-1,0,0,0"), "ANOVA", (2, 4, 5)), (K.dose_trend(tr, [0, 10, 30, 60, 100]), "ANOVA", (2, 4, 5)),
                 (K.dose_trend(tr, [0, 10, 30, 60, 100]), "Fitted", (2, 3, 4, 5, 7, 8))]
        return [float(r[j]) for res, h, cols in parts for r in res.raw_rows(h) for j in cols if r[j] is not None]
    assert numbers(shift) == pytest.approx(numbers(0), abs=1e-6, rel=1e-6)


def test_ns_after_a_non_significant_f():
    flat = [[10, 12, 11, 13], [12, 10, 13, 11], [11, 13, 10, 12.5]]
    res = K.dunnett(K.trial("crd", flat), "T1")
    shown = [r[7:9] for r in table(res.to_dict(), "Comparison")["rows"][1:]]
    assert shown == [["NS", "NS"]] * 2 and any(s.get("heading") == "NS" for s in res.sections)


def run(mid, **kw):
    f = {x["name"]: str(x.get("default", "")) for x in BY_ID[mid]["fields"]}
    return BY_ID[mid]["run"]({**f, **kw})


@pytest.mark.parametrize("mid,kw,message", [
    ("dunnett", dict(control="Check"), "'Check' was not found"),
    ("dunnett", dict(control=""), "Enter the name of the control"),
    ("dunnett", dict(data="a\t3\nb\t4\nc\t5", control="a"), "only one value"),
    ("dunnett", dict(data="a\t3\t4\nb\t4\t\nc\t5\t6", control="a"), "empty|no value"),
    ("contrasts", dict(contrasts="x: 1, 1, -1, 0"), "add up to 1, but they must add up to 0"),
    ("contrasts", dict(contrasts="x: 1, -1"), "has 2 coefficients but there are 4 treatments"),
    ("contrasts", dict(contrasts="x: 0 0 0 0"), "all coefficients are 0"),
    ("contrasts", dict(contrasts="x: a, b, c, d"), "'a' is not a number"),
    ("contrasts", dict(contrasts=""), "at least one contrast"),
    ("trend", dict(data="T1\t3\t4\nT2\t6\t5\nT3\t9\t8"), "Type the dose"),
    ("trend", dict(doses="0, 30, 60"), "3 doses were typed but the data has 5"),
    ("trend", dict(doses="0, 30, 60, 120, 200"), "not the same as the doses in the first column"),
    ("trend", dict(data="a\t3\t4\nb\t6\t5\nc\t9\t8", doses="0, 10, 10"), "same dose occurs more than once"),
])
def test_input_errors(mid, kw, message):
    with pytest.raises(ValueError, match=message):
        run(mid, **kw)


def test_sheet_and_grid_give_the_same_results():
    grid_ = BY_ID["dunnett"]["fields"][0]["default"].split("\n")
    sheet = "Treatment\tReplication\tYield\n" + "\n".join(
        f"{c[0]}\tR{j}\t{v}" for c in (ln.split("\t") for ln in grid_[1:]) for j, v in enumerate(c[1:], 1))
    plain = "\n".join(ln.split("\t", 1)[1] for ln in grid_[1:])
    want = run("dunnett").raw_rows("Comparison")
    assert run("dunnett", data=sheet).raw_rows("Comparison") == want
    got = run("dunnett", data=plain, names="Control, FYM, Urea, NPK").raw_rows("Comparison")
    assert got == want


def test_factorial_sheet_with_a_control_combination():
    sheet = "Nitrogen\tVariety\tRep\tYield\n" + "\n".join(
        f"N{60 * (i // 3)}\tV{i % 3 + 1}\tR{j + 1}\t{FACT[i, j]}" for i in range(6) for j in range(3))
    res = run("dunnett", data=sheet, design="factorial", control="N0 V2")
    want = K.dunnett(cases("factorial")[0], "T1")
    for a, b in (("treatment combinations", "treatment combinations"), ("control: Nitrogen", "control: A"), ("control: Variety", "control: B")):
        assert [r[1:] for r in res.raw_rows(a)] == [r[1:] for r in want.raw_rows(b)]


def test_a_numeric_dose_column_is_not_a_replication():
    for head in ("Dose", "Nitrogen (kg/ha)"):
        data = f"{head}\t1\t2\t3\n" + "\n".join(f"{x}\t" + "\t".join(map(str, r[:3])) for x, r in zip((0, 30, 60, 120, 180), GRID.tolist()))
        rows = run("trend", data=data).raw_rows("Dose means")
        assert [r[:2] for r in rows] == [[0, 3], [30, 3], [60, 3], [120, 3], [180, 3]]
        assert run("dunnett", data=data, control="0").raw_rows("Comparison")[0][2] == close(GRID[0, :3].mean())


@pytest.mark.parametrize("mid,heading", [("dunnett", "Comparison with the control"), ("contrasts", "Tests of the contrasts"),
                                         ("trend", "Fitted equations")])
def test_examples_through_the_api(analyze, mid, heading):
    got = table(analyze(mid, **{f["name"]: f.get("default", "") for f in BY_ID[mid]["fields"]}), heading)
    assert len(got["rows"]) >= 3
