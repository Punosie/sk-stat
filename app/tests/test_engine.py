"""Cross-checks the engine against statsmodels / scipy reference implementations."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from opstat_engine import basic, designs, genetics  # noqa: E402
from opstat_engine.compare import letter_groups, critical_values  # noqa: E402

rng = np.random.default_rng(42)


def long_rbd(Y):
    t, r = Y.shape
    return pd.DataFrame({"y": Y.ravel(), "T": np.repeat(range(t), r).astype(str), "R": np.tile(range(r), t).astype(str)})


def test_rbd_vs_statsmodels():
    Y = rng.normal(50, 5, (6, 4)) + np.arange(6)[:, None] * 2
    res = designs.rbd(Y.tolist())
    c = res.raw("core")
    ref = sm.stats.anova_lm(smf.ols("y ~ C(T) + C(R)", long_rbd(Y)).fit(), typ=1)
    assert math.isclose(c["trss"], ref.loc["C(T)", "sum_sq"], rel_tol=1e-9)
    assert math.isclose(c["rss"], ref.loc["C(R)", "sum_sq"], rel_tol=1e-9)
    assert math.isclose(c["mse"], ref.loc["Residual", "mean_sq"], rel_tol=1e-9)


def test_crd_unequal_vs_scipy():
    groups = [list(rng.normal(10 + i, 2, n)) for i, n in enumerate([4, 5, 3, 6])]
    res = designs.crd(groups)
    F, _ = stats.f_oneway(*groups)
    assert math.isclose(res.raw("F"), F, rel_tol=1e-9)


def test_factorial_three_factor_vs_statsmodels():
    levels = [2, 3, 2]
    r = 3
    Y = rng.normal(20, 3, (12, r))
    res = designs.factorial(Y.tolist(), levels, design="rbd")
    ss = res.raw("ss")
    rows = []
    for idx, (a, b, c) in enumerate([(a, b, c) for a in range(2) for b in range(3) for c in range(2)]):
        for k in range(r):
            rows.append(dict(y=Y[idx, k], A=str(a), B=str(b), F3=str(c), R=str(k)))
    df = pd.DataFrame(rows)
    ref = sm.stats.anova_lm(smf.ols("y ~ C(R) + C(A)*C(B)*C(F3)", df).fit(), typ=1)
    assert math.isclose(ss["0"], ref.loc["C(A)", "sum_sq"], rel_tol=1e-9)
    assert math.isclose(ss["0x1"], ref.loc["C(A):C(B)", "sum_sq"], rel_tol=1e-9)
    assert math.isclose(ss["0x1x2"], ref.loc["C(A):C(B):C(F3)", "sum_sq"], rel_tol=1e-9)
    assert math.isclose(res.raw("mse"), ref.loc["Residual", "mean_sq"], rel_tol=1e-9)


def test_split_plot_error_terms():
    a, b, r = 3, 4, 3
    Y = rng.normal(30, 4, (a * b, r))
    res = designs.split_plot(Y.tolist(), a, b)
    rows = []
    for i in range(a):
        for j in range(b):
            for k in range(r):
                rows.append(dict(y=Y[i * b + j, k], A=str(i), B=str(j), R=str(k)))
    df = pd.DataFrame(rows)
    ref = sm.stats.anova_lm(smf.ols("y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(A):C(B)", df).fit(), typ=1)
    assert math.isclose(res.raw("Ea"), ref.loc["C(R):C(A)", "mean_sq"], rel_tol=1e-9)
    assert math.isclose(res.raw("Eb"), ref.loc["Residual", "mean_sq"], rel_tol=1e-9)


def test_strip_plot_error_terms():
    a, b, r = 3, 3, 4
    Y = rng.normal(30, 4, (a * b, r))
    Ea, Eb, Ec = designs.strip_plot(Y.tolist(), a, b).raw("E")
    rows = [dict(y=Y[i * b + j, k], A=str(i), B=str(j), R=str(k)) for i in range(a) for j in range(b) for k in range(r)]
    ref = sm.stats.anova_lm(smf.ols("y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(R):C(B) + C(A):C(B)", pd.DataFrame(rows)).fit(), typ=1)
    assert math.isclose(Ea, ref.loc["C(R):C(A)", "mean_sq"], rel_tol=1e-9)
    assert math.isclose(Eb, ref.loc["C(R):C(B)", "mean_sq"], rel_tol=1e-9)
    assert math.isclose(Ec, ref.loc["Residual", "mean_sq"], rel_tol=1e-9)


def test_latin_square():
    trt = [["A", "B", "C", "D"], ["B", "C", "D", "A"], ["C", "D", "A", "B"], ["D", "A", "B", "C"]]
    Y = rng.normal(10, 1, (4, 4))
    res = designs.latin_square(Y.tolist(), trt)
    rows = [dict(y=Y[i, j], Row=str(i), Col=str(j), T=trt[i][j]) for i in range(4) for j in range(4)]
    ref = sm.stats.anova_lm(smf.ols("y ~ C(Row)+C(Col)+C(T)", pd.DataFrame(rows)).fit(), typ=1)
    assert math.isclose(res.raw("mse"), ref.loc["Residual", "mean_sq"], rel_tol=1e-9)


def test_regression_and_t():
    x1, x2 = rng.normal(size=30), rng.normal(size=30)
    y = 2 + 3 * x1 - x2 + rng.normal(size=30)
    beta = basic.regression(list(y), [list(x1), list(x2)]).raw("beta")
    ref = sm.OLS(y, sm.add_constant(np.column_stack([x1, x2]))).fit().params
    assert np.allclose(beta, ref)
    a, b = rng.normal(size=10), rng.normal(1, size=12)
    assert math.isclose(basic.t_two_sample(list(a), list(b)).raw("t_pooled"), stats.ttest_ind(a, b).statistic)


def test_genetic_parameters_and_path():
    t, r = 10, 3
    g = rng.normal(0, 3, t)
    traits = [(50 + g[:, None] * s + rng.normal(0, 1, (t, r))) for s in (1.0, 0.5, 0.8)]
    res = genetics.genetic_parameters([m.tolist() for m in traits], ["X1", "X2", "Y"])
    rows = res.raw("rows")
    for row in rows:
        assert row[8] >= row[7]  # PCV >= GCV
    corr = genetics.genetic_correlations([m.tolist() for m in traits])
    Rp = np.array(corr.raw("Rp"))
    path = genetics.path_analysis(Rp.tolist(), ["X1", "X2", "Y"])
    P = np.array(path.raw("P"))
    # direct + indirect must reproduce correlation with Y
    assert np.allclose(Rp[:-1, :-1] @ P, Rp[:-1, -1])


def test_line_tester_effects_sum_to_zero():
    l, t, r = 4, 3, 3
    C = rng.normal(40, 5, (l * t, r))
    P = rng.normal(35, 5, (l + t, r))
    res = genetics.line_tester(C.tolist(), l, t, P.tolist())
    assert abs(sum(res.raw("gca_lines"))) < 1e-9
    sca = np.array(res.raw("sca"))
    assert np.allclose(sca.sum(axis=0), 0) and np.allclose(sca.sum(axis=1), 0)


def test_letters():
    means = [10, 9.8, 7, 6.9, 3]
    tags = letter_groups(means, lambda p: 0.5)
    assert tags[0] == tags[1] == "a" and tags[2] == tags[3] == "b" and tags[4] == "c"
    crit = critical_values("dmrt", 5, 4.0, 20, 4)
    assert crit(3) > crit(2)


def test_pooled_rbd_runs():
    envs = [rng.normal(30 + e, 3, (5, 3)).tolist() for e in range(3)]
    res = designs.pooled_rbd(envs)
    assert res.raw("bartlett") >= 0


def test_parse_blocks_empty_raises():
    from opstat_engine.common import parse_blocks
    with pytest.raises(ValueError):
        parse_blocks("   \n\n")


@pytest.mark.parametrize("p,k,df", [(0.95, 2, 10), (0.95, 5, 20), (0.99, 10, 3), (0.95 ** 9, 10, 60), (0.95, 50, 98),
                                    (0.99, 3, 2), (0.95, 4, 1)])
def test_studentized_range_matches_scipy(p, k, df):
    from opstat_engine.compare import srange_ppf
    assert srange_ppf(p, k, df) == pytest.approx(stats.studentized_range.ppf(p, k, df), rel=2e-6)


def test_fmt_keeps_precision():
    from opstat_engine.common import fmt
    assert fmt(57100201.33333) == 57100201.3333  # large SS: 4 decimals at every magnitude
    assert fmt(1.23456789012e9) == 1234567890.1200
    assert fmt(98765.43219) == 98765.4322 and fmt(0.5) == 0.5
    assert fmt(0.0113909) == 0.01139             # small coefficient: 4 significant digits
    assert fmt(12.345678) == 12.3457
    assert fmt(3.2e-6) == "3.2000e-06"


def test_negative_genotypic_variance_is_flagged_not_propagated():
    # trait 1 has no genotype effect (genotype MS < error MS); trait 2 has a strong one
    t1 = [[10, 12, 8], [11, 9, 10], [9, 11, 10], [12, 8, 10]]
    t2 = [[20, 21, 20], [25, 26, 25], [30, 29, 31], [35, 36, 34]]
    gp = genetics.genetic_parameters([t1, t2], ["A", "B"])
    row_a = gp.raw("rows")[0]
    assert row_a[4] < 0 and row_a[9] == 0 and row_a[10] == 0      # σ²g < 0, h² and GA clamped to 0
    assert any(s["type"] == "note" and "zero or negative" in s["text"] for s in gp.sections)
    gc = genetics.genetic_correlations([t1, t2], ["A", "B"])
    assert math.isnan(gc.raw("Rg")[0][1])                          # was ~1e149 before the fix
    with pytest.raises(ValueError, match="undefined"):
        genetics.path_analysis(gc.raw("Rg"), ["A", "B"])


def test_perfectly_additive_data_gives_clear_errors_not_crashes():
    from opstat_engine import multichar
    # treatment + replication effects only: error SS is 0 up to rounding (-2e-13)
    Y = [[50 + 3 * t + 0.7 * r for r in range(1, 4)] for t in range(1, 5)]
    with pytest.raises(ValueError, match="error variation is zero"):
        designs.rbd(Y)
    rows = ["Treatment\tRep\tHeight"] + [f"T{t}\t{r}\t{Y[t - 1][r - 1]}" for r in range(1, 4) for t in range(1, 5)]
    res = multichar.multi_character("\n".join(rows), 4, 3, 1, "rbd")
    assert any(s["type"] == "note" and "error sum of squares is zero" in s["text"] for s in res.sections)
