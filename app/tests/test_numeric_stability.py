"""Sums of squares must not depend on where the data sit on the number line: adding a constant to every value leaves
SS, F, p, SE(d) and C.D. unchanged, and changing the unit leaves F and p unchanged (v0.6.1)."""
import math
import re

import pytest
from modules import BY_ID
from opstat_engine import basic, designs, genetics

NUMBER = re.compile(r"^-?\d+(\.\d+)?$")
SHIFTS = [1e4, 1e5, 1e6, 1e7]
# analysis -> the data box whose values are shifted, and the columns of it that are labels, not values
CASES = {"multichar": ("data", 0), "crd": ("data", 0), "rbd": ("data", 0), "lsd": ("data", 0), "factorial": ("data", 0),
         "split": ("data", 0), "strip": ("data", 0), "splitsplit": ("data", 0), "pooled": ("data", 0),
         "augmented": ("data", 2), "lattice": ("data", 3), "ammi": ("data", 0), "gge": ("data", 1),
         "missrbd": ("data", 0), "misslsd": ("data", 0), "diallel": ("data", 2),
         "stability": ("data", 0), "lxt": ("data", 0), "oneway": ("data", 0), "twoway": ("data", 0)}
INVARIANT = {"SS", "MSS", "MS", "F cal.", "F", "p", "p-value", "SE(d)", "SE(m) ±", "C.D. (5%)", "C.D. (1%)", "bi", "GCA"}


def defaults(mid):
    return {f["name"]: "" if f.get("default") is None else str(f["default"]) for f in BY_ID[mid]["fields"]}


def moved(text, fn, skip):
    def cell(j, c):
        return repr(fn(float(c))) if j >= skip and NUMBER.match(c.strip()) else c
    return "\n".join("\t".join(cell(j, c) for j, c in enumerate(line.split("\t"))) for line in text.split("\n"))


def invariant_cells(res, columns=INVARIANT):
    out = []
    for s in res.sections:
        if s["type"] != "table":
            continue
        for i, row in enumerate(s["_raw"]):
            for col, v in zip(s["_columns"], row):
                if col in columns and isinstance(v, (int, float)) and not isinstance(v, bool):
                    out.append((s["heading"], i, col, float(v)))
    return out


def run(mid, fn=None):
    f = defaults(mid)
    box, skip = CASES[mid]
    if mid == "stability":                       # the example's own error MS is used only with the example's data
        f["reps"], f["mse"] = "3", "24000"
    if fn:
        f[box] = moved(f[box], fn, skip)
        if mid == "lxt" and f.get("parents"):
            f["parents"] = moved(f["parents"], fn, 0)
    return BY_ID[mid]["run"](f)


@pytest.mark.parametrize("shift", SHIFTS)
@pytest.mark.parametrize("mid", CASES)
def test_adding_a_constant_changes_no_test(mid, shift):
    base, got = invariant_cells(run(mid)), invariant_cells(run(mid, lambda v: v + shift))
    assert base and [b[:3] for b in base] == [g[:3] for g in got]
    for b, g in zip(base, got):
        assert g[3] == pytest.approx(b[3], abs=5e-5, rel=1e-7, nan_ok=True), b


@pytest.mark.parametrize("scale", [1e-6, 1e6])
@pytest.mark.parametrize("mid", ["crd", "rbd", "lsd", "factorial", "split", "strip", "splitsplit", "pooled"])
def test_changing_the_unit_changes_no_f_or_p(mid, scale):
    cols = {"F cal.", "F", "p-value", "p"}
    base, got = invariant_cells(run(mid), cols), invariant_cells(run(mid, lambda v: v * scale), cols)
    assert base and [g[3] for g in got] == pytest.approx([b[3] for b in base], abs=5e-5, nan_ok=True)


@pytest.mark.parametrize("shift", [0.0, 1e6])
def test_additive_data_still_has_zero_error(shift):
    """Perfectly additive data must be reported as such, not analysed with rounding noise as its error."""
    Y = [[shift + t + r for r in (0.1, 0.7, 1.9)] for t in (10.3, 12.1, 15.7, 11.4)]
    with pytest.raises(ValueError, match="agree perfectly"):
        designs.rbd(Y)


@pytest.mark.parametrize("fn", [lambda v: designs.crd([[v] * 3, [v] * 3]), lambda v: designs.rbd([[v] * 3] * 3)])
def test_constant_data_is_not_analysed(fn):
    with pytest.raises(ValueError, match="agree perfectly"):
        fn(1234567.1)


def test_covariance_components_ignore_a_constant():
    X = [[25.1, 26.0, 24.8], [28.4, 27.9, 29.1], [22.0, 23.5, 21.8], [30.2, 31.0, 29.6]]
    Z = [[4.1, 4.4, 4.0], [5.2, 5.0, 5.5], [3.9, 3.7, 3.5], [5.9, 6.1, 5.6]]
    import numpy as np
    a = genetics._components([np.array(X), np.array(Z)])
    b = genetics._components([np.array(X) + 1e6, np.array(Z) + 1e6])
    for m, n in zip(a, b):
        assert n == pytest.approx(m, abs=5e-5)


def test_nist_simon_lesperance_style_one_way():
    """NIST StRD SmLs07 idea: nine digits in common (1e12 + small differences) defeat Σy² − CF. Exact by hand:
    groups 0.1-spaced around 1e6 with within-group deviations ±0.1."""
    base = 1_000_000.0
    groups = [[base + m + d for d in (-0.1, 0.1, -0.1, 0.1)] for m in (0.4, 0.3, 0.5)]
    res = designs.crd(groups)
    rows = {r[0]: r for r in res.raw_rows("ANOVA")}
    assert rows["Treatments"][2] == pytest.approx(0.08, abs=5e-8)     # 4·(0² + 0.1² + 0.1²)
    assert rows["Error"][2] == pytest.approx(0.12, abs=5e-8)          # 12 · 0.1²
    assert rows["Treatments"][4] == pytest.approx(3.0, abs=5e-5)


def test_nist_longley_regression():
    """NIST StRD Longley (higher difficulty): certified coefficients and residual standard deviation."""
    y = [60323, 61122, 60171, 61187, 63221, 63639, 64989, 63761, 66019, 67857, 68169, 66513, 68655, 69564, 69331, 70551]
    x = [[83.0, 88.5, 88.2, 89.5, 96.2, 98.1, 99.0, 100.0, 101.2, 104.6, 108.4, 110.8, 112.6, 114.2, 115.7, 116.9],
         [234289, 259426, 258054, 284599, 328975, 346999, 365385, 363112, 397469, 419180, 442769, 444546, 482704, 502601,
          518173, 554894],
         [2356, 2325, 3682, 3351, 2099, 1932, 1870, 3578, 2904, 2822, 2936, 4681, 3813, 3931, 4806, 4007],
         [1590, 1456, 1616, 1650, 3099, 3594, 3547, 3350, 3048, 2857, 2798, 2637, 2552, 2514, 2572, 2827],
         [107608, 108632, 109773, 110929, 112075, 113270, 115094, 116219, 117388, 118734, 120445, 121950, 123366, 125368,
          127852, 130081], list(range(1947, 1963))]
    res = basic.regression(y, x)
    rows = next(res.raw_rows(s["heading"]) for s in res.sections
                if s["type"] == "table" and s["rows"] and s["rows"][0][0] == "Intercept")
    certified = [-3482258.63459582, 15.0618722713733, -0.358191792925910e-01, -2.02022980381683, -1.03322686717359,
                 -0.511041056535807e-01, 1829.15146461355]
    assert [r[1] for r in rows] == pytest.approx(certified, rel=1e-8)
    assert math.isfinite(rows[0][2])
