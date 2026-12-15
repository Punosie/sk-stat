"""Independent references for the plant-breeding modules: genetic parameters and correlations (covariance-ANOVA),
Line x Tester (Kempthorne 1957; Singh & Chaudhary 1977), Griffing diallel standard errors and Model II components,
and Eberhart-Russell stability. Formulas are coded here separately from the engine; values are unrounded, abs <= 5e-5
or tighter."""
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from opstat_engine import breeding, genetics

RNG = np.random.default_rng(11)


def _rbd_ms(Y):
    """(MS genotypes, MS error, r) of a genotype x replication matrix, via statsmodels two-way ANOVA."""
    t, r = Y.shape
    df = pd.DataFrame({"y": Y.ravel(), "g": np.repeat(np.arange(t), r), "b": np.tile(np.arange(r), t)})
    a = sm.stats.anova_lm(smf.ols("y ~ C(b) + C(g)", df).fit(), typ=1)
    return a.mean_sq["C(g)"], a.mean_sq["Residual"], r


def _traits(t=12, r=3, k=3):
    g = RNG.normal(0, 1, (k, t, 1))
    base = [10 + 4 * g[0] + RNG.normal(0, 1, (t, r)), 50 + 6 * g[0] + 3 * g[1] + RNG.normal(0, 2, (t, r)),
            5 + 2 * g[2] + RNG.normal(0, 1.5, (t, r))]
    return base


# ------------------------------------------------------------------ genetic parameters (k = 2.06 at 5%)
@pytest.mark.parametrize("intensity,k", [(5, 2.06), (10, 1.76), (1, 2.64)])
def test_genetic_parameters_gcv_pcv_h2_ga(intensity, k):
    Y = _traits()[0]
    res = genetics.genetic_parameters([Y.tolist()], ["x"], intensity=intensity)
    row = res.raw_rows("Variability parameters")[0]
    mg, me, r = _rbd_ms(Y)
    vg, vp = (mg - me) / r, (mg - me) / r + me
    mean = Y.mean()
    h2 = vg / vp
    ga = k * math.sqrt(vp) * h2                      # Johnson et al. (1955): k = 2.06 at 5% selection intensity
    assert row[4] == pytest.approx(vg, abs=1e-10) and row[5] == pytest.approx(me, abs=1e-10)
    assert row[7] == pytest.approx(100 * math.sqrt(vg) / mean, abs=1e-9)
    assert row[8] == pytest.approx(100 * math.sqrt(vp) / mean, abs=1e-9)
    assert row[9] == pytest.approx(100 * h2, abs=1e-9)
    assert row[10] == pytest.approx(ga, abs=1e-9) and row[11] == pytest.approx(100 * ga / mean, abs=1e-9)
    note = " ".join(s["text"] for s in res.sections if s["type"] == "note")
    assert f"k = {k}" in note and "Johnson et al. 1955" in note


# ------------------------------------------------------------------ genotypic / phenotypic / environmental correlations
def test_genetic_correlations_from_covariance_anova():
    X, Yv, _ = _traits()
    res = genetics.genetic_correlations([X.tolist(), Yv.tolist()], ["x", "y"])
    t, r = X.shape
    mgx, mex, _ = _rbd_ms(X)
    mgy, mey, _ = _rbd_ms(Yv)
    mgp, mep, _ = _rbd_ms(X + Yv)
    mgm, mem, _ = _rbd_ms(X - Yv)
    mpg, mpe = (mgp - mgm) / 4, (mep - mem) / 4           # mean products by polarisation: Cov = (V(X+Y) - V(X-Y)) / 4
    cg = (mpg - mpe) / r
    vgx, vgy = (mgx - mex) / r, (mgy - mey) / r
    rg = cg / math.sqrt(vgx * vgy)
    rp = (cg + mpe) / math.sqrt((vgx + mex) * (vgy + mey))
    re = mpe / math.sqrt(mex * mey)
    row = res.raw_rows("Pairwise")[0]
    assert row[1] == pytest.approx(rg, abs=1e-9) and row[2] == pytest.approx(rp, abs=1e-9) and row[4] == pytest.approx(re, abs=1e-9)
    # r_p is also the plain correlation of genotype means only when e = 0; check it against the direct definition
    tv = rp * math.sqrt((t - 2) / (1 - rp ** 2))
    from opstat_engine.common import sig_mark
    assert row[3] == sig_mark(2 * stats.t.sf(abs(tv), t - 2))


# ------------------------------------------------------------------ Line x Tester
def _lxt_reference(Y):
    l, t, r = Y.shape
    gm = Y.mean()
    CF = Y.sum() ** 2 / Y.size
    cross = (Y.sum(axis=2) ** 2).sum() / r - CF
    rep = (Y.sum(axis=(0, 1)) ** 2).sum() / (l * t) - CF
    tot = (Y ** 2).sum() - CF
    err = tot - rep - cross
    dfe = (l * t - 1) * (r - 1)
    Me = err / dfe
    Ls = (Y.sum(axis=(1, 2)) ** 2).sum() / (t * r) - CF
    Ts = (Y.sum(axis=(0, 2)) ** 2).sum() / (l * r) - CF
    LTs = cross - Ls - Ts
    ML, MT, MLT = Ls / (l - 1), Ts / (t - 1), LTs / ((l - 1) * (t - 1))
    return dict(l=l, t=t, r=r, gm=gm, Me=Me, dfe=dfe, ML=ML, MT=MT, MLT=MLT, Ls=Ls, Ts=Ts, LTs=LTs, cross=cross)


def test_line_x_tester_effects_ses_and_components():
    l, t, r = 4, 3, 3
    Y = RNG.normal(30, 3, (l, t, r)) + RNG.normal(0, 2, (l, 1, 1)) + RNG.normal(0, 2, (1, t, 1)) + RNG.normal(0, 1.5, (l, t, 1))
    res = genetics.line_tester(Y.reshape(l * t, r).tolist(), l, t)
    c = _lxt_reference(Y)
    gm = c["gm"]
    # GCA, SCA effects (deviations of marginal / cell means)
    gl = Y.mean(axis=(1, 2)) - gm
    gt = Y.mean(axis=(0, 2)) - gm
    sca = Y.mean(axis=2) - Y.mean(axis=(1, 2))[:, None] - Y.mean(axis=(0, 2))[None, :] + gm
    assert [r_[2] for r_ in res.raw_rows("GCA effects of lines")] == pytest.approx(gl, abs=1e-10)
    assert [r_[2] for r_ in res.raw_rows("GCA effects of testers")] == pytest.approx(gt, abs=1e-10)
    assert [r_[2] for r_ in res.raw_rows("SCA effects")] == pytest.approx(sca.ravel(), abs=1e-10)
    # standard errors (Singh & Chaudhary): SE(gi) = sqrt(Me/(r t)), SE(gj) = sqrt(Me/(r l)), SE(sij) = sqrt(Me/r)
    se = {r_[0]: r_ for r_ in res.raw_rows("Standard errors")}
    assert se["GCA lines"][1] == pytest.approx(math.sqrt(c["Me"] / (r * t)), abs=1e-10)
    assert se["GCA lines"][2] == pytest.approx(math.sqrt(2 * c["Me"] / (r * t)), abs=1e-10)
    assert se["GCA testers"][1] == pytest.approx(math.sqrt(c["Me"] / (r * l)), abs=1e-10)
    assert se["GCA testers"][2] == pytest.approx(math.sqrt(2 * c["Me"] / (r * l)), abs=1e-10)
    assert se["SCA"][1] == pytest.approx(math.sqrt(c["Me"] / r), abs=1e-10)
    assert se["SCA"][2] == pytest.approx(math.sqrt(2 * c["Me"] / r), abs=1e-10)
    # F tests of lines and testers against L x T
    ft = {r_[0]: r_ for r_ in res.raw_rows("Lines and Testers tested")}
    assert ft["Lines"][1] == pytest.approx(c["ML"] / c["MLT"], abs=1e-9)
    assert ft["Testers"][2] == pytest.approx(stats.f.sf(c["MT"] / c["MLT"], t - 1, (l - 1) * (t - 1)), abs=1e-10)
    # proportional contributions
    pc = [r_[1] for r_ in res.raw_rows("Proportional")]
    assert pc == pytest.approx([100 * c["Ls"] / c["cross"], 100 * c["Ts"] / c["cross"], 100 * c["LTs"] / c["cross"]], abs=1e-9)
    # genetic components (Kempthorne 1957): E(ML) = s2e + r s2lt + r t s2l, E(MT) = s2e + r s2lt + r l s2t,
    # E(MLT) = s2e + r s2lt  =>  Cov H.S. (average) = [(l-1)(ML-MLT) + (t-1)(MT-MLT)] / [r (2 l t - l - t)]
    cov_hs = ((l - 1) * (c["ML"] - c["MLT"]) + (t - 1) * (c["MT"] - c["MLT"])) / (r * (2 * l * t - l - t))
    s2sca = (c["MLT"] - c["Me"]) / r
    comp = {r_[0]: r_[1] for r_ in res.raw_rows("Genetic components")}
    assert comp["σ²GCA (Cov HS, average)"] == pytest.approx(cov_hs, abs=1e-9)
    assert comp["σ²SCA"] == pytest.approx(s2sca, abs=1e-9)
    assert comp["σ²GCA / σ²SCA"] == pytest.approx(cov_hs / s2sca, abs=1e-8)
    for F in (0, 1):
        vA = 4 / (1 + F) * cov_hs
        vD = (2 / (1 + F)) ** 2 * s2sca
        assert comp[f"σ²A (F = {F})"] == pytest.approx(vA, abs=1e-9) and comp[f"σ²D (F = {F})"] == pytest.approx(vD, abs=1e-9)


def test_line_x_tester_gca_variance_recovers_known_components():
    """Plugging the expected mean squares of known variance components into the engine formula returns them."""
    l, t, r = 5, 4, 3
    s2l, s2t, s2lt, s2e = 2.0, 3.0, 1.5, 4.0
    ML, MT, MLT = s2e + r * s2lt + r * t * s2l, s2e + r * s2lt + r * l * s2t, s2e + r * s2lt
    cov = ((l - 1) * (ML - MLT) + (t - 1) * (MT - MLT)) / (r * (2 * l * t - l - t))
    # with s2l = s2t the average equals the common value
    ML2, MT2 = s2e + r * s2lt + r * t * 2.5, s2e + r * s2lt + r * l * 2.5
    assert ((l - 1) * (ML2 - MLT) + (t - 1) * (MT2 - MLT)) / (r * (2 * l * t - l - t)) == pytest.approx(2.5, abs=1e-12)
    assert cov == pytest.approx(((l - 1) * r * t * s2l + (t - 1) * r * l * s2t) / (r * (2 * l * t - l - t)), abs=1e-12)


# ------------------------------------------------------------------ diallel: constrained least-squares reference
def _ls_reference(cells, p, method, Me):
    """Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij + r_ij) with sum g = 0.
    Returns g, residual-based s and r, and their sampling variances for entry-mean error variance Me."""
    n = len(cells)
    A = np.zeros((n, p))
    for k, (i, j) in enumerate(cells):
        A[k, i] += 1
        A[k, j] += 1
    Ac = A[:, :-1] - A[:, [-1]]                          # g_p = -(g_1 + ... + g_{p-1})
    X = np.column_stack([np.ones(n), Ac])
    XtXi = np.linalg.inv(X.T @ X)
    H = X @ XtXi @ X.T
    M = np.eye(n) - H
    Cg = np.zeros((p, X.shape[1]))
    Cg[:p - 1, 1:] = np.eye(p - 1)
    Cg[p - 1, 1:] = -1
    return X, XtXi, M, Cg


@pytest.mark.parametrize("method", [1, 2, 3, 4])
def test_diallel_standard_errors_and_model2_components(method):
    p, r = 6, 3
    cells = genetics._diallel_cells(p, method)
    entries = []
    truth = RNG.normal(0, 1, p)
    for (i, j) in cells:
        mu = 20 + truth[i] + truth[j] + RNG.normal(0, 0.8)
        entries.append((i + 1, j + 1, list(mu + RNG.normal(0, 1.2, r))))
    res = genetics.diallel(entries, p, method)
    Me = res.raw("me")
    ymean = np.array([np.mean(v) for _, _, v in entries])
    X, XtXi, M, Cg = _ls_reference(cells, p, method, Me)
    beta = XtXi @ X.T @ ymean
    g = Cg @ beta
    # effects: g from LS; engine effects must agree
    assert res.raw("g") == pytest.approx(list(g), abs=1e-9)
    # var(g_i), var(g_i - g_j)  (variance of an estimator c'y is Me * c'c, here via the LS operator)
    G = Cg @ XtXi @ X.T
    se = {r_[0]: r_[1] for r_ in res.raw_rows("Standard errors")}
    assert se["GCA effect ĝᵢ"] == pytest.approx(math.sqrt(Me * (G[0] @ G[0])), abs=1e-10)
    d = G[0] - G[1]
    assert se["ĝᵢ − ĝⱼ"] == pytest.approx(math.sqrt(Me * (d @ d)), abs=1e-10)
    index = {c: k for k, c in enumerate(cells)}

    def var_cells(weights):
        c = np.zeros(len(cells))
        for cell, w in weights:
            c[index[cell]] += w
        return Me * float(c @ M @ c)
    if method in (1, 3):                                  # symmetric part of the residual of (i,j) and (j,i)
        assert se["SCA effect ŝᵢⱼ (i ≠ j)"] == pytest.approx(math.sqrt(var_cells([((0, 1), .5), ((1, 0), .5)])), abs=1e-10)
        assert se["Reciprocal effect r̂ᵢⱼ"] == pytest.approx(math.sqrt(var_cells([((0, 1), .5), ((1, 0), -.5)])), abs=1e-10)
    else:
        assert se["SCA effect ŝᵢⱼ (i ≠ j)"] == pytest.approx(math.sqrt(var_cells([((0, 1), 1.0)])), abs=1e-10)
    if method in (1, 2):
        assert se["SCA effect ŝᵢᵢ (selfs)"] == pytest.approx(math.sqrt(var_cells([((0, 0), 1.0)])), abs=1e-10)
    # closed forms of Griffing (1956), Model I, in units of Me'
    sq = lambda v: math.sqrt(Me * v)
    if method == 1:
        assert se["GCA effect ĝᵢ"] == pytest.approx(sq((p - 1) / (2 * p ** 2)), abs=1e-10)
        assert se["ĝᵢ − ĝⱼ"] == pytest.approx(sq(1 / p), abs=1e-10)
        assert se["SCA effect ŝᵢⱼ (i ≠ j)"] == pytest.approx(sq((p * p - 2 * p + 2) / (2 * p * p)), abs=1e-10)
        assert se["Reciprocal effect r̂ᵢⱼ"] == pytest.approx(sq(0.5), abs=1e-10)
    if method == 2:
        assert se["GCA effect ĝᵢ"] == pytest.approx(sq((p - 1) / (p * (p + 2))), abs=1e-10)
        assert se["ĝᵢ − ĝⱼ"] == pytest.approx(sq(2 / (p + 2)), abs=1e-10)
    if method == 4:
        assert se["GCA effect ĝᵢ"] == pytest.approx(sq((p - 1) / (p * (p - 2))), abs=1e-10)
        assert se["ĝᵢ − ĝⱼ"] == pytest.approx(sq(2 / (p - 2)), abs=1e-10)
    # Model II variance components (methods 2 and 4): E(Mg) = s2e' + s2s + k s2g, E(Ms) = s2e' + s2s
    if method in (2, 4):
        grand = ymean.mean()
        ss_tot_model = float(((X @ beta) - grand) @ ((X @ beta) - grand))
        ss_s = float((ymean - X @ beta) @ (ymean - X @ beta))
        k = p + 2 if method == 2 else p - 2
        comp = {r_[0]: r_[1] for r_ in res.raw_rows("Variance components")}
        ssd = res.raw("ss")
        df_s = p * (p - 1) // 2 if method == 2 else p * (p - 3) // 2
        eMg, eMs = ssd["gca"] / (p - 1), ssd["sca"] / df_s
        assert comp["σ²GCA"] == pytest.approx((eMg - eMs) / k, abs=1e-10)
        assert comp["σ²SCA"] == pytest.approx(eMs - Me, abs=1e-10)
        assert comp["σ²GCA / σ²SCA"] == pytest.approx(((eMg - eMs) / k) / (eMs - Me), abs=1e-8)
        # SS from LS: SS(sca) is the residual SS of the additive fit; SS(gca) is the explained SS about the mean
        assert ssd["sca"] == pytest.approx(ss_s, rel=1e-9)
        if method == 4:                                   # Griffing SS(gca) = LS explained SS about the mean
            assert ssd["gca"] == pytest.approx(ss_tot_model, rel=1e-9)


# ------------------------------------------------------------------ Eberhart & Russell stability
def test_eberhart_russell_b_t_and_deviation_f():
    g, e, r = 7, 5, 3
    mats = [(RNG.normal(30, 2, (g, 1)) + RNG.normal(0, 1, (g, r)) + (j - 2) * 3 * (1 + 0.1 * np.arange(g))[:, None]) for j in range(e)]
    res = breeding.eberhart_russell([m.tolist() for m in mats])
    Y = np.column_stack([m.mean(axis=1) for m in mats])
    I = Y.mean(axis=0) - Y.mean()
    # pooled error from the within-environment RBD analyses (mean basis = / r)
    ess = 0.0
    for m in mats:
        resid = m - m.mean(axis=1, keepdims=True) - m.mean(axis=0, keepdims=True) + m.mean()
        ess += (resid ** 2).sum()
    df_err = e * (g - 1) * (r - 1)
    err_m = ess / df_err / r
    dev_ss, b = [], []
    for i in range(g):
        fit = sm.OLS(Y[i], sm.add_constant(I)).fit()
        b.append(fit.params[1])
        dev_ss.append(fit.ssr)
    ms_pd = sum(dev_ss) / (g * (e - 2))
    se_b = math.sqrt(ms_pd / (I ** 2).sum())
    rows = res.raw_rows("Stability parameters")
    for i, row in enumerate(rows):
        t_b = (b[i] - 1) / se_b
        ms_i = dev_ss[i] / (e - 2)
        F = ms_i / err_m
        assert row[2] == pytest.approx(b[i], abs=1e-10) and row[3] == pytest.approx(se_b, abs=1e-10)
        assert row[4] == pytest.approx(t_b, abs=1e-9)
        assert row[5] == pytest.approx(2 * stats.t.sf(abs(t_b), g * (e - 2)), abs=1e-10)
        assert row[7] == pytest.approx(ms_i - err_m, abs=1e-10)                   # S2di
        assert row[8] == pytest.approx(F, abs=1e-9) and row[9] == pytest.approx(stats.f.sf(F, e - 2, df_err), abs=1e-10)
