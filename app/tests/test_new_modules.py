"""Validation of the non-parametric, multivariate, probit, stability, generation-mean, augmented-design
and missing-plot modules against independent references (scipy, statsmodels, numpy) and published
results (R documentation examples quoted below)."""
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from scipy.spatial.distance import mahalanobis

from helpers import load
from opstat_engine import breeding, designs, multivariate, nonparametric, probit

rel = lambda v, r=1e-6: pytest.approx(v, rel=r, abs=1e-9)


def anova(formula, df, typ=1):
    return sm.stats.anova_lm(smf.ols(formula, df).fit(), typ=typ)


# ------------------------------------------------------------------ non-parametric (published R outputs)
def test_mann_whitney_sleep_matches_r():
    sl = load("sleep")
    x, y = sl[sl.group == 1].extra.tolist(), sl[sl.group == 2].extra.tolist()
    res = nonparametric.mann_whitney(x, y)
    # R: wilcox.test(extra ~ group, data = sleep)  ->  W = 25.5, p-value = 0.06933
    assert res.raw("U1") == 25.5
    assert res.raw("p_norm") == pytest.approx(0.06933, abs=5e-5)
    assert res.raw("U1") == stats.mannwhitneyu(x, y).statistic


def test_mann_whitney_exact_without_ties():
    x, y = [1.1, 2.3, 3.8, 4.4, 6.0], [5.2, 7.1, 8.3, 9.9, 10.4, 11.0]
    res = nonparametric.mann_whitney(x, y)
    assert res.raw("p_exact") == rel(stats.mannwhitneyu(x, y, method="exact").pvalue)


def test_wilcoxon_signed_rank_sleep_matches_r():
    sl = load("sleep")
    x, y = sl[sl.group == 1].extra.tolist(), sl[sl.group == 2].extra.tolist()
    res = nonparametric.wilcoxon_signed_rank(x, y)
    # R: wilcox.test(x, y, paired = TRUE)  ->  V = 0, p-value = 0.009091
    assert res.raw("Wp") == 0
    assert res.raw("p_norm") == pytest.approx(0.009091, abs=5e-6)


def test_wilcoxon_exact_without_ties():
    x = [125, 115, 130, 140, 140.5, 115.5, 140.2, 125.3, 140.7, 135]
    y = [110, 122, 125, 120, 140.1, 124, 123, 137, 135.6, 145]
    res = nonparametric.wilcoxon_signed_rank(x, y)
    assert res.raw("p_exact") == rel(stats.wilcoxon(x, y, method="exact").pvalue)


def test_kruskal_wallis_airquality_matches_r():
    aq = load("airquality").dropna(subset=["Ozone"])
    groups = [g.Ozone.tolist() for _, g in aq.groupby("Month")]
    res = nonparametric.kruskal_wallis(groups)
    # R: kruskal.test(Ozone ~ Month, data = airquality)  ->  chi-squared = 29.267, df = 4, p-value = 6.901e-06
    assert res.raw("H") == pytest.approx(29.267, abs=5e-4)
    assert res.raw("p") == pytest.approx(6.901e-6, rel=1e-3)
    assert res.raw("H") == rel(stats.kruskal(*groups).statistic)


ROUNDING_TIMES = np.array([
    5.40, 5.50, 5.55, 5.85, 5.70, 5.75, 5.20, 5.60, 5.50, 5.55, 5.50, 5.40, 5.90, 5.85, 5.70, 5.45, 5.55, 5.60,
    5.40, 5.40, 5.35, 5.45, 5.50, 5.35, 5.25, 5.15, 5.00, 5.85, 5.80, 5.70, 5.25, 5.20, 5.10, 5.65, 5.55, 5.45,
    5.60, 5.35, 5.45, 5.05, 5.00, 4.95, 5.50, 5.50, 5.40, 5.45, 5.55, 5.50, 5.55, 5.55, 5.35, 5.45, 5.50, 5.55,
    5.50, 5.45, 5.25, 5.65, 5.60, 5.40, 5.70, 5.65, 5.55, 6.30, 6.30, 6.25]).reshape(22, 3)


def test_friedman_rounding_times_matches_r():
    # R ?friedman.test example (Hollander & Wolfe): Friedman chi-squared = 11.143, df = 2, p-value = 0.003805
    res = nonparametric.friedman(ROUNDING_TIMES.T.tolist())        # treatments x blocks
    assert res.raw("chi") == pytest.approx(11.143, abs=5e-4)
    assert res.raw("p") == pytest.approx(0.003805, abs=5e-7)
    assert res.raw("chi") == rel(stats.friedmanchisquare(*ROUNDING_TIMES.T).statistic)


# ------------------------------------------------------------------ multivariate
def test_partial_correlation_equals_inverse_correlation_formula():
    mb = load("mcleod.barley")
    cols = ["yield", "plants", "tillers", "heads", "grains", "weight"]
    X = mb[cols].values
    res = multivariate.partial_correlation([list(c) for c in X.T], cols)
    P = np.linalg.inv(np.corrcoef(X.T))
    ref = -P / np.sqrt(np.outer(np.diag(P), np.diag(P)))
    got = np.array(res.raw("PR"))
    iu = np.triu_indices(len(cols), 1)
    assert np.allclose(got[iu], ref[iu], atol=1e-10)
    assert res.raw("df") == len(mb) - 2 - (len(cols) - 2)
    # also equals the correlation of regression residuals (yield, heads | others)
    others = sm.add_constant(mb[["plants", "tillers", "grains", "weight"]])
    e1 = sm.OLS(mb["yield"], others).fit().resid
    e2 = sm.OLS(mb["heads"], others).fit().resid
    assert got[0, 3] == pytest.approx(np.corrcoef(e1, e2)[0, 1], abs=1e-10)


def test_pca_matches_eigen_decomposition():
    mb = load("mcleod.barley")
    cols = ["plants", "tillers", "heads", "grains", "weight", "yield"]
    res = multivariate.pca([list(mb[c]) for c in cols], cols, scores=True)
    vals = np.sort(np.linalg.eigvalsh(np.corrcoef(mb[cols].values.T)))[::-1]
    assert np.allclose(res.raw("eigenvalues"), vals, atol=1e-10)
    assert sum(res.raw("eigenvalues")) == pytest.approx(len(cols))
    S = np.array(res.raw("scores"))
    assert np.allclose(np.var(S, axis=0, ddof=1), vals, rtol=1e-8)   # score variances = eigenvalues


def _trait_blocks(df, traits, gen, rep):
    return [df.pivot(index=gen, columns=rep, values=t).values.tolist() for t in traits]


def test_mahalanobis_d2_matches_scipy_with_error_covariance():
    ro = load("rothamsted.oats")
    traits = ["grain", "straw"]
    res = multivariate.mahalanobis_d2(_trait_blocks(ro, traits, "trt", "block"), traits)
    # pooled error variance-covariance from the residuals of each trait's RBD fit
    R = np.column_stack([smf.ols(f"{t} ~ C(block) + C(trt)", ro).fit().resid for t in traits])
    dfe = (12 - 1) * (8 - 1)
    E = R.T @ R / dfe
    assert np.allclose(res.raw("E"), E, rtol=1e-9)
    M = ro.groupby("trt")[traits].mean().values
    VI = np.linalg.inv(E)
    D2 = np.array(res.raw("D2"))
    for i in range(len(M)):
        for j in range(len(M)):
            assert D2[i, j] == pytest.approx(mahalanobis(M[i], M[j], VI) ** 2, rel=1e-9, abs=1e-12)
    clusters = res.raw("clusters")
    assert sorted(g for c in clusters for g in c) == list(range(12))       # a partition of all genotypes
    theta = res.raw("theta")
    for c in clusters:                                                      # Tocher's criterion
        if len(c) > 1:
            pairs = [D2[a, b] for i, a in enumerate(c) for b in c[i + 1:]]
            assert np.mean(pairs) <= theta + 1e-9


# ------------------------------------------------------------------ probit (Finney)
def _probit_reference(dose, n, r):
    x = np.log10(dose)
    fit = sm.GLM(np.column_stack([r, n - r]), sm.add_constant(x),
                 family=sm.families.Binomial(link=sm.families.links.Probit())).fit()
    return fit


@pytest.mark.parametrize("name,cols", [("deguelin", ("dose", "n", "r")), ("H.virescens", ("dose", "total", "numdead"))])
def test_probit_matches_glm(name, cols):
    d = load(name)
    if name == "H.virescens":
        d = d[d.sex == "M"]
    dose, n, r = (d[c].to_numpy(float) for c in cols)
    res = probit.probit(np.column_stack([dose, n, r]).tolist(), None, True)
    fit = _probit_reference(dose, n, r)
    a0, b0 = fit.params
    assert res.raw("b") == pytest.approx(b0, rel=1e-6)
    # engine reports the classical probit (NED + 5) intercept
    assert res.raw("a") in (pytest.approx(a0, rel=1e-6), pytest.approx(a0 + 5, rel=1e-6))
    m50, lo50, hi50, _ = res.raw("ld")["50"]
    x50 = -a0 / b0
    assert m50 == pytest.approx(x50, rel=1e-6)                       # log10 LD50
    # Fieller limits from the GLM covariance, scaled by the heterogeneity factor when chi-square is significant
    P = stats.norm.cdf(a0 + b0 * np.log10(dose))
    chi_ref = float(((r - n * P) ** 2 / (n * P * (1 - P))).sum())
    df = len(dose) - 2
    het = stats.chi2.sf(chi_ref, df) < 0.05
    V = fit.cov_params() * (chi_ref / df if het else 1.0)
    tq = stats.t.ppf(0.975, df) if het else stats.norm.ppf(0.975)
    # (a + b x)^2 = tq^2 (Vaa + 2 x Vab + x^2 Vbb)  ->  quadratic in x
    A = b0 ** 2 - tq ** 2 * V[1, 1]
    B = 2 * (a0 * b0 - tq ** 2 * V[0, 1])
    Cq = a0 ** 2 - tq ** 2 * V[0, 0]
    roots = sorted(np.roots([A, B, Cq]).real)
    assert (lo50, hi50) == (pytest.approx(roots[0], rel=1e-6), pytest.approx(roots[1], rel=1e-6))
    chi = float(((r - n * stats.norm.cdf(a0 + b0 * np.log10(dose))) ** 2 /
                 (n * stats.norm.cdf(a0 + b0 * np.log10(dose)) * (1 - stats.norm.cdf(a0 + b0 * np.log10(dose))))).sum())
    assert res.raw("chi") == pytest.approx(chi, rel=1e-6)


# ------------------------------------------------------------------ stability (Eberhart & Russell 1966)
def test_eberhart_russell_omer_sorghum():
    o = load("omer.sorghum")
    envs = sorted(o.env.unique())
    blocks = [o[o.env == e].pivot(index="gen", columns="rep", values="yield").values.tolist() for e in envs]
    res = breeding.eberhart_russell(blocks)
    Y = o.groupby(["gen", "env"])["yield"].mean().unstack().values      # 18 x 6
    I = Y.mean(axis=0) - Y.mean()
    b = (Y - Y.mean(axis=1, keepdims=True)) @ I / (I @ I)
    assert np.allclose(res.raw("b"), b, rtol=1e-9)
    fitted = Y.mean(axis=1, keepdims=True) + np.outer(b, I)
    dev = ((Y - fitted) ** 2).sum(axis=1)
    assert np.allclose(res.raw("dev"), dev, rtol=1e-9)
    # pooled error (plot basis) from the per-environment RBD fits, on the mean basis
    me = np.mean([anova("Q('yield') ~ C(rep) + C(gen)", o[o.env == e]).mean_sq.iloc[2] for e in envs]) / 4
    assert np.allclose(res.raw("s2d"), dev / (len(envs) - 2) - me, rtol=1e-9)
    # each genotype's regression slope equals OLS of its means on the environmental index
    g0 = sm.OLS(Y[0], sm.add_constant(I)).fit()
    assert res.raw("b")[0] == pytest.approx(g0.params[1], rel=1e-9)


# ------------------------------------------------------------------ generation mean analysis
GMA = [[16.2, 2.1, 30], [24.8, 2.9, 30], [27.5, 3.4, 30], [22.9, 9.8, 150], [21.4, 6.2, 60], [26.0, 6.9, 60]]


def test_generation_mean_scaling_tests_and_models():
    res = breeding.generation_mean(GMA, "var")
    m = np.array([r[0] for r in GMA])
    vm = np.array([r[1] / r[2] for r in GMA])
    P1, P2, F1, F2, B1, B2 = m
    # Mather (1949) scaling tests
    A, B, C, D = 2 * B1 - P1 - F1, 2 * B2 - P2 - F1, 4 * F2 - 2 * F1 - P1 - P2, 2 * F2 - B1 - B2
    assert np.allclose(res.raw("scaling"), [A, B, C, D])
    # Hayman (1958) / Jinks & Jones six-parameter model
    hay = [F2, B1 - B2, F1 - 4 * F2 - 0.5 * P1 - 0.5 * P2 + 2 * B1 + 2 * B2, 2 * B1 + 2 * B2 - 4 * F2,
           B1 - 0.5 * P1 - B2 + 0.5 * P2, P1 + P2 + 2 * F1 + 4 * F2 - 4 * B1 - 4 * B2]
    assert np.allclose(res.raw("hayman"), hay)
    vP1, vP2, vF1, vF2, vB1, vB2 = vm
    assert res.raw("hayman_se")[0] == pytest.approx(math.sqrt(vF2))
    assert res.raw("hayman_se")[1] == pytest.approx(math.sqrt(vB1 + vB2))
    # Cavalli joint scaling: weighted least squares of m, [d], [h]
    Xc = np.array([[1, 1, 0], [1, -1, 0], [1, 0, 1], [1, 0, .5], [1, .5, .5], [1, -.5, .5]])
    wls = sm.WLS(m, Xc, weights=1 / vm).fit()
    cav = res.raw("cavalli")
    assert np.allclose(cav["est"], wls.params, rtol=1e-9)
    assert np.allclose(cav["se"], np.sqrt(np.diag(np.linalg.inv(Xc.T @ np.diag(1 / vm) @ Xc))), rtol=1e-9)
    assert cav["chi"] == pytest.approx(float(((m - Xc @ wls.params) ** 2 / vm).sum()), rel=1e-9)


# ------------------------------------------------------------------ augmented block design (Federer)
def test_augmented_design_kling_matches_ols():
    k = load("kling.augmented")
    records = [(b, g, v) for b, g, v in zip(k.block, k.gen, k.tsw)]
    res = designs.augmented_rbd(records)
    ss = res.raw("ss")
    a1 = anova("tsw ~ C(block) + C(gen)", k)
    assert ss["blk"] == pytest.approx(a1.loc["C(block)", "sum_sq"], rel=1e-9)
    assert ss["ent_adj"] == pytest.approx(a1.loc["C(gen)", "sum_sq"], rel=1e-9)
    # adjusted means of test entries = least-squares means (average over blocks)
    fit = smf.ols("tsw ~ C(block) + C(gen)", k).fit()
    blocks = sorted(k.block.unique())
    for g, adj in list(res.raw("adjusted").items())[:10]:
        pred = fit.predict(pd.DataFrame({"block": blocks, "gen": [g] * len(blocks)})).mean()
        assert adj == pytest.approx(pred, rel=1e-9), g


# ------------------------------------------------------------------ missing plots
def _rbd_long(Y, missing):
    rows = [(f"T{i}", f"R{j}", Y[i, j]) for i in range(Y.shape[0]) for j in range(Y.shape[1]) if (i, j) not in missing]
    return pd.DataFrame(rows, columns=["trt", "rep", "y"])


@pytest.mark.parametrize("missing", [[(2, 3)], [(1, 0), (6, 5)], [(0, 0), (4, 2), (9, 7)]])
def test_missing_rbd_matches_least_squares(missing):
    ro = load("rothamsted.oats")
    Y = ro.pivot(index="trt", columns="block", values="grain").values.astype(float)
    Ym = Y.copy()
    for i, j in missing:
        Ym[i, j] = np.nan
    res = designs.missing_rbd(Ym)
    df = _rbd_long(Y, missing)
    fit = smf.ols("y ~ C(rep) + C(trt)", df).fit()
    for (i, j), est in zip(missing, res.raw("estimates")):
        pred = fit.predict(pd.DataFrame({"trt": [f"T{i}"], "rep": [f"R{j}"]}))[0]
        assert est == pytest.approx(pred, rel=1e-8)                 # missing-value estimate = LS prediction
    ss = res.raw("ss")
    assert ss["ess"] == pytest.approx(fit.ssr, rel=1e-8)            # error SS of the observed data
    t2 = anova("y ~ C(rep) + C(trt)", df, typ=2)
    assert ss["trss"] == pytest.approx(t2.loc["C(trt)", "sum_sq"], rel=1e-8)   # exact adjusted treatment SS
    if len(missing) == 1:                                           # Yates (1933) closed form
        t, r = Y.shape
        i, j = missing[0]
        T, B, G = np.nansum(Ym[i]), np.nansum(Ym[:, j]), np.nansum(Ym)
        assert res.raw("estimates")[0] == pytest.approx((r * B + t * T - G) / ((r - 1) * (t - 1)), rel=1e-10)


def test_missing_latin_square_matches_least_squares():
    o = load("OrchardSprays")
    V = o.pivot(index="rowpos", columns="colpos", values="decrease").values.astype(float)
    L = o.pivot(index="rowpos", columns="colpos", values="treatment").values.tolist()
    Vm = V.copy()
    Vm[2, 5] = np.nan
    res = designs.missing_latin(Vm, L)
    m = 8
    Rt, Ct, G = np.nansum(Vm[2]), np.nansum(Vm[:, 5]), np.nansum(Vm)
    trt = L[2][5]
    T = sum(Vm[i, j] for i in range(m) for j in range(m) if L[i][j] == trt and not np.isnan(Vm[i, j]))
    assert res.raw("estimates")[0] == pytest.approx((m * (Rt + Ct + T) - 2 * G) / ((m - 1) * (m - 2)), rel=1e-10)
    obs = o[~((o.rowpos == 3) & (o.colpos == 6))]
    fit = smf.ols("decrease ~ C(rowpos) + C(colpos) + C(treatment)", obs).fit()
    assert res.raw("ss")["ess"] == pytest.approx(fit.ssr, rel=1e-8)
