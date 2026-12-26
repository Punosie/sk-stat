"""Defects found by independent verification, each checked against a reference computed here without the engine:
dose-response convergence, D² in mixed units and far from zero, SE(d) with several missing plots, C.D. headings."""
import itertools
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf
from opstat_engine import designs, multivariate, prism
from scipy import optimize, stats

T4 = 5e-5


def near(v, tol=T4):
    return pytest.approx(v, abs=tol)


# ------------------------------------------------------------------ dose-response
DOSES = [0.1, 0.3, 1, 3, 10, 30, 100]
NOISY = [[87.562, 95.142, 89.602], [83.041, 82.899, 84.706], [67.6, 63, 64.979], [47.595, 52.608, 48.304],
         [31.557, 38.752, 24.684], [18.591, 29.513, 43.106], [13.566, 10.915, 10.469]]


def reference_4pl(doses, ys):
    """Variable projection: Bottom and Top are linear once EC50 and HillSlope are fixed, so only two parameters are
    searched (from a grid of starts, on the exact gradient). SE from the inverse of J'J with central differences."""
    x = np.repeat(np.log10(doses), [len(r) for r in ys])
    y = np.concatenate(ys)
    m, s = y.mean(), y.std()
    z = (y - m) / s

    def linear(q):
        f = 1 / (1 + 10 ** ((q[0] - x) * q[1]))
        A = np.column_stack([1 - f, f])
        b = np.linalg.lstsq(A, z, rcond=None)[0]
        return b, A @ b - z, f

    def gradient(q):                                       # derivative of SSE/2 at the best Bottom and Top
        b, r, f = linear(q)
        g = -(b[1] - b[0]) * f * (1 - f) * math.log(10)
        return [r @ (g * q[1]), r @ (g * (q[0] - x))]
    best = None
    for l0, h0 in itertools.product(np.linspace(x.min(), x.max(), 7), (-2, -1, -0.5, 0.5, 1, 2)):
        o = optimize.least_squares(lambda q: linear(q)[1], [l0, h0], xtol=1e-15, ftol=1e-15, gtol=1e-15)
        if best is None or o.cost < best.cost:
            best = o
    q = optimize.root(gradient, best.x, tol=1e-15).x
    assert np.abs(gradient(q)).max() < 1e-11 and np.allclose(q, best.x, atol=1e-3)
    b, r, _ = linear(q)
    p = np.array([*b, *q])
    if p[1] < p[0]:                                        # the same curve written with Bottom < Top
        p = np.array([p[1], p[0], p[2], -p[3]])
    model = lambda v: v[0] + (v[1] - v[0]) / (1 + 10 ** ((v[2] - x) * v[3]))
    J = np.column_stack([(8 * (model(p + d) - model(p - d)) - (model(p + 2 * d) - model(p - 2 * d))) / (12 * 1e-3)
                         for d in np.eye(4) * 1e-3])
    se = np.sqrt(np.diag(np.linalg.inv(J.T @ J)) * (r @ r) / (len(y) - 4))
    u = np.array([s, s, 1, 1])
    return p * u + [m, m, 0, 0], se * u


def ordered(res):
    p, se = np.array(res.raw("params")), np.array(res.raw("se"))
    return (p, se) if p[0] <= p[1] else (np.array([p[1], p[0], p[2], -p[3]]), se[[1, 0, 2, 3]])


def test_dose_response_is_iterated_to_convergence():
    p, se = ordered(prism.dose_response(DOSES, NOISY))
    want, want_se = reference_4pl(DOSES, NOISY)
    assert p == near(want) and se == near(want_se)
    # the values found by the independent verification
    assert [p[0], p[1], p[3], se[1]] == [near(-1.4835), near(117.6124), near(-0.458939, 5e-7), near(31.7215)]


@pytest.mark.parametrize("seed", range(20))
def test_dose_response_matches_variable_projection(seed):
    rng = np.random.default_rng(seed)
    doses = [0.01, 0.1, 0.3, 1, 3, 10, 30, 100, 1000]
    bottom, top, ec, hill = rng.uniform(0, 20), rng.uniform(60, 120), rng.uniform(-0.3, 1.2), rng.uniform(0.6, 1.8)
    hill *= -1 if seed % 2 else 1
    ys = [[round(bottom + (top - bottom) / (1 + 10 ** ((ec - math.log10(d)) * hill)) + rng.normal(0, 4), 3)
           for _ in range(3)] for d in doses]
    want, want_se = reference_4pl(doses, ys)
    p, se = ordered(prism.dose_response(doses, ys))
    assert p == near(want) and se == near(want_se)


@pytest.mark.parametrize("shift,factor", [(1e6, 1), (0, 1e-6), (0, 1e6)])
def test_dose_response_does_not_depend_on_origin_or_units(shift, factor):
    a = prism.dose_response(DOSES, NOISY)
    b = prism.dose_response(DOSES, [[v * factor + shift for v in r] for r in NOISY])
    assert b.raw("params")[2:] == near(a.raw("params")[2:], 1e-7)
    assert b.raw("se")[2:] == near(a.raw("se")[2:], 1e-7)
    assert [(v - shift) / factor for v in b.raw("params")[:2]] == near(a.raw("params")[:2], 1e-5)


def test_dose_response_says_when_the_curve_is_not_determined():
    scatter = [[3, 1], [2, 5], [1, 2], [4, 3], [2, 2]]
    step = [[0, 0], [0, 0], [0, 0], [1, 1], [1, 1]]
    for ys in (scatter, step):
        res = prism.dose_response([1, 10, 100, 1000, 10000], ys)
        assert any("do not determine all four" in s.get("text", "") for s in res.sections)
    with pytest.raises(ValueError, match="did not converge"):          # a straight line has no best-fitting 4PL
        prism.dose_response([1, 10, 100, 1000], [[1, 1.1], [2, 2.1], [3, 2.9], [4, 4.1]])
    good = prism.dose_response(DOSES, NOISY)
    assert not any("do not determine all four" in s.get("text", "") for s in good.sections)
    with pytest.raises(ValueError, match="Every response is the same"):
        prism.dose_response([1, 2, 3, 4, 5], [[5, 5]] * 5)


# ------------------------------------------------------------------ Mahalanobis D²
def characters():
    """Plants/ha, 1000-seed weight in kg and height in cm for 8 genotypes in 4 replications."""
    rng = np.random.default_rng(3)
    g, b = rng.normal(0, 1, (3, 8, 1)), rng.normal(0, 0.4, (3, 1, 4))
    e = rng.normal(0, 0.7, (3, 8, 4))
    return [330000 + 9000 * (g[0] + b[0] + e[0]), 0.04 + 0.003 * (g[1] + b[1] + e[1] + 0.4 * e[0]),
            95 + 6 * (g[2] + b[2] + e[2])]


def reference_d2(mats):
    """D², Wilks' Λ and Bartlett's V from residuals on dummy variables, each character in its own SD."""
    t, r = mats[0].shape
    Z = np.column_stack([((m - m.mean()) / m.std()).ravel() for m in mats])
    gen, blk = np.repeat(np.arange(t), r), np.tile(np.arange(r), t)
    G, B = np.eye(t)[gen], np.eye(r)[blk]
    sse = lambda X: (lambda e: e.T @ e)(Z - X @ np.linalg.lstsq(X, Z, rcond=1e-10)[0])
    W, WG = sse(np.hstack([G, B])), sse(B)
    dfe, k = (t - 1) * (r - 1), len(mats)
    M = G.T @ Z / r
    d = M[:, None] - M[None]
    lam = np.linalg.det(W) / np.linalg.det(WG)
    return (np.einsum("ijk,kl,ijl->ij", d, np.linalg.inv(W / dfe), d), lam,
            -(dfe + t - 1 - (k + t) / 2) * math.log(lam))


def test_d2_accepts_characters_in_very_different_units():
    mats = characters()
    D2, lam, V = reference_d2(mats)
    base = multivariate.mahalanobis_d2(mats)
    for f in itertools.product((1, 1e-6, 1e6), repeat=3):
        res = multivariate.mahalanobis_d2([m * c for m, c in zip(mats, f)])
        assert np.abs(np.array(res.raw("D2")) - D2).max() < 1e-6
        row = res.raw_rows("Wilks")[0]
        assert [row[0], row[1]] == [near(lam, 1e-8), near(V, 1e-6)]
        assert res.raw("clusters") == base.raw("clusters")


def test_d2_far_from_zero():
    small = [m / m.std() for m in characters()]
    D2, lam, V = reference_d2(small)
    res = multivariate.mahalanobis_d2([m + 1e6 for m in small])
    row = res.raw_rows("Wilks")[0]
    assert [row[0], row[1]] == [near(lam, 1e-7), near(V, 1e-5)]
    assert np.abs(np.array(res.raw("D2")) - D2).max() < 1e-5


@pytest.mark.parametrize("scale", [1e-6, 1, 1e6])
@pytest.mark.parametrize("shift", [0, 1e6])
def test_d2_still_refuses_characters_without_information(scale, shift):
    a, b, c = (m / m.std() for m in characters())
    additive = a.mean(axis=1, keepdims=True) + b.mean(axis=0)       # genotype + replication: no error variation
    for bad in (np.full_like(a, 3.7), additive, a + b, 2 * a - 0.5 * b):
        with pytest.raises(ValueError, match="Drop that character"):
            multivariate.mahalanobis_d2([(m + shift) * scale for m in (a, b, bad)])
    multivariate.mahalanobis_d2([(m + shift) * scale for m in (a, b, c)])


# ------------------------------------------------------------------ several missing plots
NA = float("nan")
RBD2 = np.array([[30, 31, 29, 32], [33, NA, 35, 34], [28, 30, 29, 31], [36, 38, NA, 37], [31, 33, 30, 34]])


def ls_sed(frame, formula, names):
    """SE(d) of every pair of treatments from statsmodels OLS on the plots that were harvested."""
    fit = smf.ols(formula, frame).fit()
    contrast = lambda a: np.array([float(p == f"C(trt)[T.{a}]") for p in fit.params.index])
    return {(a, b): float(fit.t_test(contrast(a) - contrast(b)).sd.item())
            for a, b in itertools.permutations(names, 2)}, fit.df_resid


def rbd_frame(Y):
    return pd.DataFrame([(f"T{i + 1}", f"R{j + 1}", Y[i, j]) for i, j in np.argwhere(~np.isnan(Y))],
                        columns=["trt", "rep", "y"])


def sed_table(res):
    return {r[0]: [float(v) for v in r[1:4]] for r in res.raw_rows("SE(d) and C.D.")}


def test_two_missing_plots_have_one_row_for_each_kind_of_pair():
    sed, dfe = ls_sed(rbd_frame(RBD2), "y ~ C(rep) + C(trt)", [f"T{i}" for i in range(1, 6)])
    res = designs.missing_rbd(RBD2)
    got = sed_table(res)
    q5, q1 = stats.t.ppf([0.975, 0.995], dfe)
    want = {"Two treatments without missing values": sed["T1", "T3"],
            "T2 (has missing value) vs a treatment without missing values": sed["T2", "T1"],
            "T4 (has missing value) vs a treatment without missing values": sed["T4", "T5"],
            "T2 vs T4 (both have missing values)": sed["T2", "T4"]}
    assert set(got) == set(want)
    for label, s in want.items():
        assert got[label] == near([s, q5 * s, q1 * s], 1e-9)
    assert want["T2 vs T4 (both have missing values)"] == near(0.8131)
    assert want["T2 (has missing value) vs a treatment without missing values"] == near(0.7416)


def test_one_missing_plot_keeps_its_two_rows():
    Y = RBD2.copy()
    Y[3, 2] = 36
    sed, _ = ls_sed(rbd_frame(Y), "y ~ C(rep) + C(trt)", [f"T{i}" for i in range(1, 6)])
    got = sed_table(designs.missing_rbd(Y))
    assert list(got) == ["Two treatments without missing values", "T2 (has missing value) vs another treatment"]
    assert [v[0] for v in got.values()] == near([sed["T1", "T3"], sed["T2", "T5"]], 1e-9)


@pytest.mark.parametrize("lost", [[(0, 0)], [(0, 0), (1, 1)], [(0, 1), (2, 1)], [(0, 0), (0, 3), (4, 2)]])
def test_latin_square_rows_fit_every_pair(lost):
    m = 5
    square = [["ABCDE"[(i + j) % m] for j in range(m)] for i in range(m)]
    rng = np.random.default_rng(8)
    eff = dict(zip("ABCDE", (0, 4, 8, 11, 15)))
    Y = np.array([[50 + i + 2 * j + eff[square[i][j]] for j in range(m)] for i in range(m)]) + rng.normal(0, 1, (m, m))
    for c in lost:
        Y[c] = NA
    frame = pd.DataFrame([(square[i][j], i, j, Y[i, j]) for i, j in np.argwhere(~np.isnan(Y))],
                         columns=["trt", "row", "col", "y"])
    sed, _ = ls_sed(frame, "y ~ C(row) + C(col) + C(trt)", list("ABCDE"))
    missing = {square[i][j] for i, j in lost}
    got = {k: v[0] for k, v in sed_table(designs.missing_latin(Y, square)).items()}

    def shown(a, b):
        """The SE(d) a reader finds in the table for this pair."""
        hits = [v for k, v in got.items() if k.split(" (")[0] in (f"{a} vs {b}", f"{b} vs {a}")]
        if hits:
            return hits[0]
        if a not in missing and b not in missing:
            return got["Two treatments without missing values"]
        a = a if a in missing else b
        return got[f"{a} (has missing value) vs " + ("another treatment" if len(missing) == 1 else
                                                     "a treatment without missing values")]
    for a, b in itertools.combinations("ABCDE", 2):
        assert shown(a, b) == near(sed[a, b], 1e-9), (a, b)


def test_missing_plot_notes_name_the_uncorrected_ss():
    notes = lambda res: " ".join(s.get("text", "") for s in res.sections if s["type"] == "note")
    assert "Replications SS comes from the table completed" in notes(designs.missing_rbd(RBD2))
    L = np.array([[21, 21, 32, 23], [28, 30, 25, NA], [32, 24, 22, 28], [20, 16, 26, 27]])
    text = notes(designs.missing_latin(L, [list("ABCD"), list("BCDA"), list("CDAB"), list("DABC")]))
    assert "Rows and Columns SS come from the table completed" in text and "F tests are approximate" in text


# ------------------------------------------------------------------ C.D. in headings
@pytest.mark.parametrize("cd,text", [(12.5, "12.5000"), (1.23456, "1.2346"), (0.0123456, "0.01235"),
                                     (0.00034567, "0.0003457"), (0.0000123456, "1.2346e-05")])
def test_cd_heading_keeps_four_significant_digits(cd, text):
    assert designs._cd_text(cd, 0.01) == f", C.D. = {text}"
    assert designs._cd_text(cd, 0.2) == ""
