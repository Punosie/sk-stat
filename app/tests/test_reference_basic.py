"""Independent reference checks for the basic and non-parametric modules. Every comparison is on the engine's
UNROUNDED values (Result.raw_rows / raw) at abs <= 5e-5 or tighter; references are scipy / statsmodels / numpy, or
textbook formulas coded here separately from the engine."""
import math

import numpy as np
import pytest
import statsmodels.api as sm
from opstat_engine import basic, multivariate, nonparametric, prism
from scipy import stats

TOL = dict(abs=5e-5)
RNG = np.random.default_rng(20260101)


def _same_p(shown, true_p):
    """Engine p values are shown to 4 dp, or as '< 0.0001' when below that."""
    if isinstance(shown, str):
        assert shown == "< 0.0001" and true_p < 1e-4
    else:
        assert shown == pytest.approx(true_p, **TOL)


# ------------------------------------------------------------------ chi-square goodness of fit
@pytest.mark.parametrize("obs,ratio", [([315, 108, 101, 32], [9, 3, 3, 1]), ([18, 22, 31, 29], [1, 1, 1, 1]),
                                       ([44, 56], [3, 5])])
def test_chigof_matches_scipy(obs, ratio):
    res = basic.chi_goodness(obs, ratio)
    exp = np.array(ratio, float) / sum(ratio) * sum(obs)
    ref = stats.chisquare(obs, exp)
    chi, df, p, _ = res.raw_rows("Result")[0]
    assert chi == pytest.approx(ref.statistic, **TOL) and df == len(obs) - 1 and p == pytest.approx(ref.pvalue, **TOL)
    for (_, o, e, c), oo, ee in zip(res.raw_rows("Classes"), obs, exp):
        assert e == pytest.approx(ee, abs=1e-12) and c == pytest.approx((oo - ee) ** 2 / ee, abs=1e-12)


# ------------------------------------------------------------------ transformations
def test_transform_formulas():
    X = np.array([[0, 1, 4, 9, 16.5], [2, 3, 5, 8, 13]])
    got = np.array([r for r in basic.transform(X.tolist(), "sqrt").raw_rows("Transformed")]).T
    assert np.allclose(got, np.sqrt(X + 0.5), atol=1e-12)
    got = np.array(basic.transform(X.tolist(), "log").raw_rows("Transformed")).T
    assert np.allclose(got, np.log10(X + 1), atol=1e-12)
    P = np.array([[0, 5, 25, 50, 75, 100.0]])
    got = np.array(basic.transform(P.tolist(), "arcsine").raw_rows("Transformed")).T
    assert np.allclose(got, np.degrees(np.arcsin(np.sqrt(P / 100))), atol=1e-12)
    assert got[0, -1] == pytest.approx(90.0, abs=1e-12) and got[0, 3] == pytest.approx(45.0, abs=1e-12)


# ------------------------------------------------------------------ Grubbs
def test_grubbs_critical_value_and_p():
    x = [199.31, 199.53, 200.19, 200.82, 201.92, 201.95, 202.18, 245.57]       # NIST handbook Grubbs data
    res = prism.grubbs(x)
    step = res.raw_rows("Steps")[0]
    n = len(x)
    a = np.array(x)
    G = abs(a - a.mean()).max() / a.std(ddof=1)
    t = stats.t.ppf(1 - 0.05 / (2 * n), n - 2)
    Gc = (n - 1) / math.sqrt(n) * math.sqrt(t ** 2 / (n - 2 + t ** 2))
    assert step[5] == pytest.approx(G, abs=1e-12)                        # NIST prints G = 2.4687 (4 dp, truncated)
    assert step[6] == pytest.approx(Gc, abs=1e-12)
    # exact two-sided p of G: P(G_n > g) = n * P(t_{n-2} > sqrt(n(n-2)g^2 / ((n-1)^2 - n g^2)))  (Bonferroni, exact for p < 0.5 here)
    tt = math.sqrt(n * (n - 2) * G ** 2 / ((n - 1) ** 2 - n * G ** 2))
    assert step[7] == pytest.approx(min(1, 2 * n * stats.t.sf(tt, n - 2)), abs=1e-12)


@pytest.mark.parametrize("n", [5, 12, 30])
def test_grubbs_critical_value_formula_for_various_n(n):
    x = list(RNG.normal(size=n - 1)) + [9.0]
    step = prism.grubbs(x, alpha=0.01).raw_rows("Steps")[0]
    t = stats.t.ppf(1 - 0.01 / (2 * n), n - 2)
    assert step[6] == pytest.approx((n - 1) / math.sqrt(n) * math.sqrt(t * t / (n - 2 + t * t)), abs=1e-12)


# ------------------------------------------------------------------ one-sample, paired, two-sample
def test_t_tests_all_columns():
    x, y = RNG.normal(10, 2, 14), RNG.normal(11, 3, 14)
    r = basic.t_one_sample(x.tolist(), 9.5).raw_rows("Result")[0]
    ref = stats.ttest_1samp(x, 9.5)
    assert r[5] == pytest.approx(ref.statistic, **TOL) and r[7] == pytest.approx(ref.pvalue, **TOL)
    assert r[3] == pytest.approx(x.std(ddof=1) / math.sqrt(14), abs=1e-12)
    r = basic.t_paired(x.tolist(), y.tolist()).raw_rows("Result")[0]
    ref = stats.ttest_rel(x, y)
    assert r[4] == pytest.approx(ref.statistic, **TOL) and r[6] == pytest.approx(ref.pvalue, **TOL) and r[5] == 13
    d = x - y
    assert r[3] == pytest.approx(d.std(ddof=1) / math.sqrt(14), abs=1e-12)


def test_two_sample_variance_ratio_f_test_and_welch():
    x, y = RNG.normal(10, 1, 9), RNG.normal(11, 3, 15)
    res = basic.t_two_sample(x.tolist(), y.tolist())
    v1, v2 = x.var(ddof=1), y.var(ddof=1)
    F = max(v1, v2) / min(v1, v2)                       # larger variance on top
    dn, dd = (14, 8) if v2 > v1 else (8, 14)
    row = res.raw_rows("F-test")[0]
    assert row[0] == pytest.approx(F, abs=1e-12) and (row[1], row[2]) == (dn, dd)
    assert row[3] == pytest.approx(min(1, 2 * stats.f.sf(F, dn, dd)), **TOL)
    # same two-sided p from the variance-ratio F = s1^2/s2^2 with the smaller tail doubled
    F12 = v1 / v2
    assert row[3] == pytest.approx(min(1, 2 * min(stats.f.cdf(F12, 8, 14), stats.f.sf(F12, 8, 14))), **TOL)
    t = res.raw_rows("t-test")
    assert t[0][1] == pytest.approx(stats.ttest_ind(x, y).statistic, **TOL) and t[0][3] == pytest.approx(stats.ttest_ind(x, y).pvalue, **TOL)
    w = stats.ttest_ind(x, y, equal_var=False)
    assert t[1][1] == pytest.approx(w.statistic, **TOL) and t[1][2] == pytest.approx(w.df, **TOL) and t[1][3] == pytest.approx(w.pvalue, **TOL)


# ------------------------------------------------------------------ regression, correlation, partial correlation
def test_regression_se_t_p_match_statsmodels():
    n = 25
    x1, x2 = RNG.normal(size=n), RNG.normal(size=n)
    y = 3 + 1.5 * x1 - 0.7 * x2 + RNG.normal(scale=0.8, size=n)
    res = basic.regression(y.tolist(), [x1.tolist(), x2.tolist()], ["a", "b"])
    fit = sm.OLS(y, sm.add_constant(np.column_stack([x1, x2]))).fit()
    for i, row in enumerate(res.raw_rows("Coefficients")):
        assert row[1] == pytest.approx(fit.params[i], abs=1e-9) and row[2] == pytest.approx(fit.bse[i], abs=1e-9)
        assert row[3] == pytest.approx(fit.tvalues[i], abs=1e-8) and row[4] == pytest.approx(fit.pvalues[i], abs=1e-9)
    a = res.raw_rows("ANOVA")
    assert a[0][4] == pytest.approx(fit.fvalue, abs=1e-8) and a[0][5] == pytest.approx(fit.f_pvalue, abs=1e-10)
    f = res.raw_rows("Fit")[0]
    assert f[0] == pytest.approx(fit.rsquared, abs=1e-12) and f[1] == pytest.approx(fit.rsquared_adj, abs=1e-12)
    assert f[3] == pytest.approx(math.sqrt(fit.mse_resid), abs=1e-12)


def test_correlation_and_partial_correlation_p_values():
    n = 30
    a = RNG.normal(size=n)
    cols = [a, a * 0.6 + RNG.normal(size=n), RNG.normal(size=n) + 0.3 * a, RNG.normal(size=n)]
    res = basic.correlation([c.tolist() for c in cols])
    pr = res.raw_rows("p values")
    rr = res.raw_rows("Correlation coefficients")
    for i in range(4):
        for j in range(4):
            if i != j:
                r, p = stats.pearsonr(cols[i], cols[j])
                assert rr[i][j + 1] == pytest.approx(r, abs=1e-12)
                _same_p(pr[i][j + 1], p)        # engine rounds p to 4 dp (half-step 5e-5)
    # partial r from regression residuals; p with df = n - k
    pc = multivariate.partial_correlation([c.tolist() for c in cols])
    pairs = pc.raw_rows("Pairwise")
    others = [2, 3]
    Z = sm.add_constant(np.column_stack([cols[k] for k in others]))
    ra = sm.OLS(cols[0], Z).fit().resid
    rb = sm.OLS(cols[1], Z).fit().resid
    r_part = np.corrcoef(ra, rb)[0, 1]
    df = n - 2 - len(others)
    t = r_part * math.sqrt(df / (1 - r_part ** 2))
    row = pairs[0]
    assert row[3] == pytest.approx(r_part, abs=1e-10) and row[4] == pytest.approx(t, abs=1e-8)
    assert row[5] == pytest.approx(2 * stats.t.sf(abs(t), df), abs=1e-10)


# ------------------------------------------------------------------ Mann-Whitney / Wilcoxon / Kendall's W
def test_mann_whitney_z_and_p():
    x, y = RNG.normal(0, 1, 12).round(1), RNG.normal(0.8, 1.4, 17).round(1)       # rounding creates ties
    res = nonparametric.mann_whitney(x.tolist(), y.tolist())
    row = res.raw_rows("Result")[0]
    ref = stats.mannwhitneyu(x, y, alternative="two-sided", method="asymptotic", use_continuity=True)
    n1, n2 = len(x), len(y)
    N = n1 + n2
    ranks = stats.rankdata(np.r_[x, y])
    U1 = ranks[:n1].sum() - n1 * (n1 + 1) / 2
    _, counts = np.unique(np.r_[x, y], return_counts=True)
    var = n1 * n2 / 12 * ((N + 1) - (counts ** 3 - counts).sum() / (N * (N - 1)))
    z = (abs(U1 - n1 * n2 / 2) - 0.5) / math.sqrt(var)
    assert row[0] == pytest.approx(U1, abs=1e-12) and row[0] == pytest.approx(ref.statistic, abs=1e-12)
    assert row[3] == pytest.approx(z, abs=1e-10)
    assert row[4] == pytest.approx(ref.pvalue, **TOL) and row[4] == pytest.approx(2 * stats.norm.sf(z), abs=1e-12)


def test_mann_whitney_exact_p_without_ties():
    x, y = [1.1, 2.3, 3.9, 4.4, 6.0], [2.0, 5.5, 7.1, 8.2, 9.3, 10.4, 11.0]
    row = nonparametric.mann_whitney(x, y).raw_rows("Result")[0]
    assert row[5] == pytest.approx(stats.mannwhitneyu(x, y, method="exact").pvalue, abs=1e-12)


def test_wilcoxon_z_and_p():
    x = RNG.normal(5, 1, 20).round(1)
    y = (x + RNG.normal(0.3, 0.6, 20)).round(1)
    res = nonparametric.wilcoxon_signed_rank(x.tolist(), y.tolist())
    row = res.raw_rows("Result")[0]
    diff = np.round(x - y, 1)             # one-decimal data: without this, equal differences are not seen as ties
    d = diff[diff != 0]
    n = len(d)
    rk = stats.rankdata(np.abs(d))
    Wp = rk[d > 0].sum()
    _, counts = np.unique(np.abs(d), return_counts=True)
    var = n * (n + 1) * (2 * n + 1) / 24 - (counts ** 3 - counts).sum() / 48
    z = (abs(Wp - n * (n + 1) / 4) - 0.5) / math.sqrt(var)
    ref = stats.wilcoxon(diff, method="approx", correction=True)
    assert row[0] == pytest.approx(Wp, abs=1e-12) and row[3] == n
    assert row[4] == pytest.approx(z, abs=1e-10)
    assert row[5] == pytest.approx(ref.pvalue, **TOL) and row[5] == pytest.approx(2 * stats.norm.sf(z), abs=1e-12)


def test_wilcoxon_exact_p_without_ties():
    x = [1.83, 0.50, 1.62, 2.48, 1.68, 1.88, 1.55, 3.06, 1.30]
    y = [0.878, 0.647, 0.598, 2.05, 1.06, 1.29, 1.06, 3.14, 1.29]           # Hollander & Wolfe
    row = nonparametric.wilcoxon_signed_rank(x, y).raw_rows("Result")[0]
    assert row[6] == pytest.approx(stats.wilcoxon(x, y, method="exact").pvalue, abs=1e-12)
    assert row[6] == pytest.approx(0.0391, abs=5e-5)                         # R: V = 40, p-value = 0.03906


def test_friedman_chi_p_and_kendall_w():
    Y = RNG.normal(size=(5, 8)).round(1)                                    # 5 treatments x 8 blocks, ties likely
    Y[1] += 1.0
    row = nonparametric.friedman(Y.tolist()).raw_rows("Result")[0]
    t, b = Y.shape
    ref = stats.friedmanchisquare(*Y)                                       # tie-corrected, one argument per treatment
    assert row[2] == pytest.approx(ref.statistic, abs=1e-10) and row[4] == pytest.approx(ref.pvalue, abs=1e-10)
    # Kendall's W with the tie correction: W = 12 S / (b^2 (t^3 - t) - b * sum_j T_j), T_j = sum(tie^3 - tie) of block j
    R = np.column_stack([stats.rankdata(Y[:, j]) for j in range(b)]).sum(axis=1)
    S = ((R - R.mean()) ** 2).sum()
    T = sum(((c ** 3 - c).sum()) for c in (np.unique(Y[:, j], return_counts=True)[1] for j in range(b)))
    W = 12 * S / (b ** 2 * (t ** 3 - t) - b * T)
    assert row[6] == pytest.approx(W, abs=1e-12)
    # no ties: W = 12 S / (b^2 (t^3 - t))
    Yn = RNG.normal(size=(4, 6))
    Rn = np.column_stack([stats.rankdata(Yn[:, j]) for j in range(6)]).sum(axis=1)
    assert nonparametric.friedman(Yn.tolist()).raw_rows("Result")[0][6] == pytest.approx(
        12 * ((Rn - Rn.mean()) ** 2).sum() / (36 * (64 - 4)), abs=1e-12)


# ------------------------------------------------------------------ D'Agostino-Pearson, Anderson-Darling
def test_normality_tests_match_scipy():
    x = np.r_[RNG.normal(5, 2, 40), 14.0, 12.5]
    row = prism.column_stats([x.tolist()]).raw_rows("Normality")[0]
    k2 = stats.normaltest(x)
    sw = stats.shapiro(x)
    ad = stats.anderson(x, dist="norm")
    assert row[1] == pytest.approx(sw.statistic, abs=1e-10) and row[2] == pytest.approx(sw.pvalue, abs=1e-10)
    assert row[4] == pytest.approx(k2.statistic, abs=1e-10) and row[5] == pytest.approx(k2.pvalue, abs=1e-10)
    assert row[7] == pytest.approx(ad.statistic, **TOL)


def test_anderson_darling_matches_statsmodels_on_every_branch():
    """A² and the D'Agostino & Stephens (1986) p (as in R nortest::ad.test) vs statsmodels.normal_ad, covering all four
    A²* branches (< 0.2, 0.2-0.34, 0.34-0.6, >= 0.6)."""
    from statsmodels.stats.diagnostic import normal_ad
    rng = np.random.default_rng(7)
    branches = set()
    for k in range(120):
        n = int(rng.integers(8, 60))
        x = rng.exponential(size=n) if k % 3 == 0 else rng.normal(size=n) if k % 3 == 1 else rng.uniform(size=n) ** 3
        a2, p = prism._anderson_darling(x)
        ref_a2, ref_p = normal_ad(x)
        assert a2 == pytest.approx(ref_a2, **TOL) and p == pytest.approx(ref_p, **TOL)
        s = a2 * (1 + 0.75 / n + 2.25 / n ** 2)
        branches.add(0 if s < 0.2 else 1 if s < 0.34 else 2 if s < 0.6 else 3)
    assert branches == {0, 1, 2, 3}


def test_grubbs_p_matches_nist_and_outliers_formula():
    """NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, one-sided) / 2.1266 (two-sided);
    p as R outliers::grubbs.test(type = 10, two.sided = TRUE) = min(1, 2n * P(t_{n-2} > t))."""
    x = [199.31, 199.53, 200.19, 200.82, 201.92, 201.95, 202.18, 245.57]
    step = prism.grubbs(x).raw_rows("Steps")[0]
    assert math.floor(step[5] * 1e4) / 1e4 == 2.4687            # NIST truncates G to 4 dp
    n = len(x)
    tc = stats.t.isf(0.05 / (2 * n), n - 2)
    assert step[6] == pytest.approx((n - 1) / math.sqrt(n) * math.sqrt(tc ** 2 / (n - 2 + tc ** 2)), abs=5e-5)
    assert round(step[6], 4) == 2.1266                                    # two-sided critical value, alpha = 0.05
    t = math.sqrt(n * (n - 2) * step[5] ** 2 / ((n - 1) ** 2 - n * step[5] ** 2))
    assert step[7] == pytest.approx(min(1.0, 2 * n * stats.t.sf(t, n - 2)), abs=5e-5)
    assert step[7] < 0.05 and step[5] > step[6]
    # the p-value crosses alpha exactly where G crosses the critical value
    for nn in (5, 12, 30):
        y = list(np.random.default_rng(nn).normal(size=nn - 1)) + [6.0]
        s = prism.grubbs(y).raw_rows("Steps")[0]
        assert (s[7] < 0.05) == (s[5] > s[6])


# ------------------------------------------------------------------ PCA
def test_pca_matches_numpy_eigh():
    n = 40
    a, b = RNG.normal(size=n), RNG.normal(size=n)
    cols = np.array([a, a + 0.5 * b, b - 0.3 * a + RNG.normal(size=n) * 0.5, RNG.normal(size=n), a * 0.2 + RNG.normal(size=n)])
    res = multivariate.pca(cols.tolist(), scores=True)
    R = np.corrcoef(cols)
    w, V = np.linalg.eigh(R)
    w, V = w[::-1], V[:, ::-1]
    ev = res.raw_rows("Eigenvalues")
    vec = np.array([r[1:] for r in res.raw_rows("Eigenvectors")])
    load = np.array([r[1:1 + 5] for r in res.raw_rows("Loadings")])
    for i in range(5):
        assert ev[i][1] == pytest.approx(w[i], abs=1e-10)
        assert ev[i][2] == pytest.approx(w[i] / 5 * 100, abs=1e-9)
        v = V[:, i] * np.sign(V[np.abs(V[:, i]).argmax(), i])                 # largest |coefficient| positive
        assert np.allclose(vec[:, i], v, atol=1e-8)
        assert np.allclose(load[:, i], v * math.sqrt(w[i]), atol=1e-8)
    assert ev[-1][3] == pytest.approx(100.0, abs=1e-9)
    # scores: standardised data x eigenvectors
    Z = (cols - cols.mean(axis=1, keepdims=True)) / cols.std(axis=1, ddof=1, keepdims=True)
    assert np.allclose(np.array(res.raw("scores")), Z.T @ vec, atol=1e-8)
