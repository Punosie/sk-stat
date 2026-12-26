"""Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against independent computations:
residuals from statsmodels OLS, tests from SciPy."""
import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from opstat_engine import designs
from opstat_engine.assumptions import compute_checks
from scipy import stats

TOL = 5e-5
RBD = [[20, 22, 19, 25], [26, 27, 24, 30], [31, 29, 33, 34], [22, 25, 21, 24], [35, 38, 36, 41]]
CRD = [[20, 22, 19, 21], [25, 27, 26, 24], [30, 31, 29, 32, 28]]
FACT = [[20, 22, 21], [24, 25, 23], [27, 26, 28], [22, 23, 21], [29, 30, 28], [33, 31, 32]]


def checks(res):
    rows = {r[0].split()[0]: r for r in res.raw_rows("Assumption checks")}
    return rows


def expected(resid, groups):
    w, pw = stats.shapiro(resid)
    lv = stats.levene(*groups, center="median")
    bt = stats.bartlett(*groups)
    return (w, pw), (lv.statistic, lv.pvalue), (bt.statistic, bt.pvalue)


def assert_rows(rows, exp):
    for key, (s, p) in zip(("Shapiro-Wilk", "Levene", "Bartlett"), exp):
        assert rows[key][1] == pytest.approx(s, abs=TOL), key
        assert rows[key][2] == pytest.approx(p, abs=TOL), key


def long_frame(M, rows_name="trt", cols_name="blk"):
    M = np.asarray(M, float)
    return pd.DataFrame([{rows_name: f"T{i}", cols_name: f"B{j}", "y": M[i, j]}
                         for i in range(M.shape[0]) for j in range(M.shape[1])])


def test_rbd_checks_match_statsmodels_and_scipy():
    res = designs.rbd(RBD)
    df = long_frame(RBD)
    fit = smf.ols("y ~ C(trt) + C(blk)", df).fit()
    exp = expected(fit.resid.values, [np.asarray(r, float) for r in RBD])
    assert_rows(checks(res), exp)
    assert [s["heading"] for s in res.sections if s["type"] == "table"][:2] == ["ANOVA", "Assumption checks"]


def test_rbd_tukey_nonadditivity_matches_ols_fitted_squared():
    # Tukey's test equals the F test of fitted^2 added to the additive model
    res = designs.rbd(RBD)
    df = long_frame(RBD)
    fit = smf.ols("y ~ C(trt) + C(blk)", df).fit()
    df["f2"] = fit.fittedvalues.values ** 2
    big = smf.ols("y ~ C(trt) + C(blk) + f2", df).fit()
    an = sm.stats.anova_lm(fit, big)
    row = checks(res)["Tukey"]
    assert row[1] == pytest.approx(an["F"].iloc[1], abs=TOL)
    assert row[2] == pytest.approx(an["Pr(>F)"].iloc[1], abs=TOL)


def test_crd_checks_match_statsmodels_and_scipy():
    res = designs.crd(CRD)
    df = pd.DataFrame([{"trt": f"T{i}", "y": float(v)} for i, g in enumerate(CRD) for v in g])
    fit = smf.ols("y ~ C(trt)", df).fit()
    assert_rows(checks(res), expected(fit.resid.values, [np.asarray(g, float) for g in CRD]))


def test_factorial_checks_match_statsmodels_and_scipy():
    res = designs.factorial(FACT, [2, 3])
    rows = []
    for i, row in enumerate(FACT):
        for j, v in enumerate(row):
            rows.append({"a": str(i // 3), "b": str(i % 3), "blk": str(j), "y": float(v), "cell": str(i)})
    df = pd.DataFrame(rows)
    fit = smf.ols("y ~ C(a) * C(b) + C(blk)", df).fit()
    assert_rows(checks(res), expected(fit.resid.values, [np.asarray(r, float) for r in FACT]))


def test_latin_square_checks_match_statsmodels():
    vals = [[10, 12, 14, 11], [13, 15, 10, 12], [15, 11, 12, 14], [12, 13, 15, 10]]
    trt = [list("ABCD"), list("BCDA"), list("CDAB"), list("DABC")]
    res = designs.latin_square(vals, trt)
    df = pd.DataFrame([{"r": i, "c": j, "t": trt[i][j], "y": float(vals[i][j])} for i in range(4) for j in range(4)])
    fit = smf.ols("y ~ C(r) + C(c) + C(t)", df).fit()
    groups = [df.y[df.t == t].values for t in "ABCD"]
    assert_rows(checks(res), expected(fit.resid.values, groups))


def test_split_plot_checks_use_error_b_residuals():
    M = np.array([[20, 22, 21], [24, 25, 23], [27, 26, 29], [22, 23, 24], [29, 30, 27], [33, 31, 35]], float)
    res = designs.split_plot(M.tolist(), 2, 3)
    rows = [{"a": i // 3, "b": i % 3, "rep": j, "y": M[i, j]} for i in range(6) for j in range(3)]
    df = pd.DataFrame(rows)
    # sub-plot stratum: within each main plot (a x rep), remove the A x B and A x rep effects
    fit = smf.ols("y ~ C(a) * C(b) + C(a):C(rep)", df).fit()
    assert_rows(checks(res), expected(fit.resid.values, [r for r in M]))


def test_strip_plot_checks_use_error_c_residuals():
    rng = np.random.default_rng(11)
    M = 20 + rng.normal(0, 1, (6, 4)) + np.arange(6)[:, None]
    res = designs.strip_plot(M.tolist(), 2, 3)
    df = pd.DataFrame([{"a": i // 3, "b": i % 3, "rep": j, "y": M[i, j]} for i in range(6) for j in range(4)])
    fit = smf.ols("y ~ C(a) * C(b) + C(rep) + C(a):C(rep) + C(b):C(rep)", df).fit()
    assert_rows(checks(res), expected(fit.resid.values, list(M)))


def test_split_split_plot_checks_use_error_c_residuals():
    rng = np.random.default_rng(12)
    M = 20 + rng.normal(0, 1, (12, 3)) + np.arange(12)[:, None]
    res = designs.split_split_plot(M.tolist(), 2, 3, 2)
    df = pd.DataFrame([{"a": i // 6, "b": i // 2 % 3, "c": i % 2, "rep": j, "y": M[i, j]}
                       for i in range(12) for j in range(3)])
    fit = smf.ols("y ~ C(a) * C(b) * C(c) + C(a):C(b):C(rep)", df).fit()
    assert_rows(checks(res), expected(fit.resid.values, list(M)))


def test_pooled_rbd_checks_use_residuals_within_environments():
    rng = np.random.default_rng(13)
    M = 20 + rng.normal(0, 1, (3, 4, 3)) + np.arange(4)[None, :, None]
    res = designs.pooled_rbd(M.tolist())
    df = pd.DataFrame([{"e": e, "t": t, "rep": j, "y": M[e, t, j]} for e in range(3) for t in range(4) for j in range(3)])
    fit = smf.ols("y ~ C(e) * C(t) + C(e):C(rep)", df).fit()
    assert_rows(checks(res), expected(fit.resid.values, list(M.reshape(12, 3))))
    heads = [s["heading"] for s in res.sections if s["type"] == "table"]
    assert heads.index("Assumption checks") == heads.index("Pooled ANOVA") + 1


def test_planted_outlier_and_heteroscedasticity_are_flagged():
    rng = np.random.default_rng(3)
    base = rng.normal(0, 0.3, size=(4, 5))
    spread = np.array([[0.1], [0.2], [3.0], [8.0]])
    Y = 20 + 5 * np.arange(4)[:, None] + base * spread * 3
    res = designs.crd([list(r) for r in Y])
    rows = checks(res)
    assert rows["Levene"][3] == "Check" or rows["Bartlett"][3] == "Check"
    Z = np.array(RBD, float)
    Z[2, 1] += 60
    rows = checks(designs.rbd(Z.tolist()))
    assert rows["Shapiro-Wilk"][3] == "Check"


def test_well_behaved_data_is_ok_and_note_present():
    res = designs.rbd(RBD)
    assert all(r[3] == "OK at 5%" for r in res.raw_rows("Assumption checks"))
    assert any("guide, they don't decide" in s.get("text", "") for s in res.sections if s["type"] == "note")


def test_constant_data_does_not_crash():
    res = designs.crd([[5, 5, 6], [7, 7, 7]])
    assert res.raw_rows("Assumption checks")


@pytest.mark.parametrize("shift,scale", [(0, 1), (0.1, 0.1), (1e6, 0.1), (0, 1e-6)])
def test_levene_is_not_available_with_two_replications(shift, scale):
    """Both values are equally far from their median, so any F would be rounding noise."""
    rng = np.random.default_rng(5)
    for _ in range(50):
        Y = shift + scale * rng.integers(20, 60, (5, 2)).astype(float)
        assert compute_checks(Y - Y.mean(axis=1, keepdims=True), list(Y))[1][3] == "Not available"


@pytest.mark.parametrize("shift,scale", [(0, 1), (0.1, 0.1), (1e6, 0.1)])
def test_bartlett_is_not_available_with_a_constant_treatment(shift, scale):
    rng = np.random.default_rng(6)
    for r in (3, 7):
        for _ in range(50):
            Y = shift + scale * rng.integers(20, 60, (5, r)).astype(float)
            Y[0] = Y[0, 0]
            assert compute_checks(Y - Y.mean(axis=1, keepdims=True), list(Y))[2][3] == "Not available"
