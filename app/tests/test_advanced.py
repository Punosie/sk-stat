"""Advanced analyses and the quick-paste multi-character module, checked against published results
(R documentation and standard textbook outputs quoted beside each assertion) and statsmodels."""
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.oneway import anova_oneway

from helpers import cell, load, table
from opstat_engine import basic, multichar, prism

PG = ["ctrl", "trt1", "trt2"]


def _pg():
    pg = load("PlantGrowth")
    return [pg[pg.group == g].weight.tolist() for g in PG]


def _rows(res, heading):
    """Unrounded table rows (the browser gets values rounded for display)."""
    return res.raw_rows(heading)


# ------------------------------------------------------------------ one-way ANOVA (R: PlantGrowth)
def test_one_way_anova_plantgrowth_matches_r():
    res = prism.one_way_anova(_pg(), PG, "tukey")
    a = res.raw("anova")
    assert a["F"] == pytest.approx(4.846088, abs=5e-7)        # R: F value 4.846
    assert a["F"] == pytest.approx(stats.f_oneway(*_pg()).statistic, rel=1e-10)
    assert a["p"] == pytest.approx(0.01591, abs=5e-6)          # R: Pr(>F) 0.0159
    # R: TukeyHSD(aov(weight ~ group, PlantGrowth))
    published = {("ctrl", "trt1"): (0.371, 0.3908711, -0.3202161, 1.0622161),
                 ("ctrl", "trt2"): (-0.494, 0.1979960, -1.1852161, 0.1972161),
                 ("trt1", "trt2"): (-0.865, 0.0120064, -1.5562161, -0.1737839)}
    rows = {r[0]: r for r in _rows(res, "Multiple comparisons")}
    for (x, y), (diff, p, lo, hi) in published.items():
        r = rows[f"{x} vs. {y}"]
        assert r[1] == pytest.approx(diff, abs=1e-9)
        assert r[5] == pytest.approx(p, abs=5e-8)
        assert (r[2], r[3]) == (pytest.approx(lo, abs=5e-8), pytest.approx(hi, abs=5e-8))


def test_one_way_welch_bartlett_levene_match_r():
    res = prism.one_way_anova(_pg(), PG, "none")
    w = res.raw("welch")
    ref = anova_oneway(_pg(), use_var="unequal")      # R: oneway.test -> F = 5.181, denom df = 17.128, p = 0.01739
    assert w["df2"] == pytest.approx(ref.df_denom, rel=1e-10) and w["p"] == pytest.approx(ref.pvalue, rel=1e-9)
    assert w["F"] == pytest.approx(ref.statistic, rel=1e-9)
    rows = {r[0]: r for r in _rows(res, "Equal-variance")}
    assert rows["Bartlett's test"][1] == pytest.approx(2.8786, abs=5e-5)     # R: K-squared = 2.8786
    assert rows["Brown-Forsythe test"][1] == pytest.approx(1.1192, abs=5e-5)  # R car::leveneTest: F = 1.1192


def test_one_way_unequal_n_tukey_kramer_matches_statsmodels():
    g = _pg()
    g[0], g[2] = g[0][:7], g[2][:9]
    res = prism.one_way_anova(g, PG, "tukey")
    vals = np.concatenate(g)
    lab = np.repeat(PG, [len(x) for x in g])
    tk = pairwise_tukeyhsd(vals, lab)
    names = tk.groupsunique
    i1, i2 = tk._multicomp.pairindices            # unrounded statsmodels values (summary() prints only 3-4 decimals)
    rows = {r[0]: r for r in _rows(res, "Multiple comparisons")}
    for k_ in range(len(tk.pvalues)):
        x, y = names[i1[k_]], names[i2[k_]]
        assert rows[f"{x} vs. {y}"][5] == pytest.approx(tk.pvalues[k_], abs=5e-6)        # adjusted p
        assert abs(rows[f"{x} vs. {y}"][1]) == pytest.approx(abs(tk.meandiffs[k_]), abs=1e-9)


@pytest.mark.parametrize("method", ["bonferroni", "sidak", "holm", "fisher"])
def test_one_way_p_adjustments_match_statsmodels(method):
    from statsmodels.stats.multitest import multipletests
    g = _pg()
    res = prism.one_way_anova(g, PG, method)
    a = res.raw("anova")
    mse, dfe = a["ssw"] / a["dfw"], a["dfw"]
    from scipy import stats
    raw = []
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        t = (np.mean(g[i]) - np.mean(g[j])) / math.sqrt(mse * (1 / len(g[i]) + 1 / len(g[j])))
        raw.append(2 * stats.t.sf(abs(t), dfe))
    sm_method = {"bonferroni": "bonferroni", "sidak": "sidak", "holm": "holm-sidak", "fisher": None}[method]
    want = raw if sm_method is None else multipletests(raw, method=sm_method)[1]
    got = [r[5] for r in _rows(res, "Multiple comparisons")]
    assert np.allclose(got, want, atol=1e-10)


def test_one_way_dunnett_against_control():
    res = prism.one_way_anova(_pg(), PG, "dunnett", control=1)
    rows = _rows(res, "Multiple comparisons")
    assert [r[0] for r in rows] == ["trt1 vs. ctrl", "trt2 vs. ctrl"]
    for r in rows:
        assert r[2] < r[1] < r[3] and 0 <= r[5] <= 1


# ------------------------------------------------------------------ two-way ANOVA (R: ToothGrowth)
def _tooth_grid(drop=()):
    tg = load("ToothGrowth")
    grid = []
    for s in ("OJ", "VC"):
        row = []
        for dose in (0.5, 1.0, 2.0):
            vals = tg[(tg.supp == s) & (tg.dose == dose)].len.tolist()
            row += [np.nan if (s, dose, i) in drop else v for i, v in enumerate(vals)]
        grid.append(row)
    return np.array(grid, float)


def test_two_way_anova_toothgrowth_matches_r():
    res = prism.two_way_anova(_tooth_grid(), 10, ["OJ", "VC"], ["0.5", "1", "2"], ("supp", "dose"), "tukey")
    a = res.raw("anova")
    # R: summary(aov(len ~ supp * factor(dose), ToothGrowth))
    assert a["supp"]["ss"] == pytest.approx(205.35, abs=5e-3) and a["supp"]["F"] == pytest.approx(15.572, abs=5e-4)
    assert a["dose"]["ss"] == pytest.approx(2426.43, abs=5e-3) and a["dose"]["F"] == pytest.approx(92.000, abs=5e-4)
    assert a["Interaction"]["ss"] == pytest.approx(108.32, abs=5e-3)
    assert a["Interaction"]["F"] == pytest.approx(4.107, abs=5e-4)
    assert a["Interaction"]["p"] == pytest.approx(0.021860, abs=5e-6)
    assert res.raw("mse") * 54 == pytest.approx(712.11, abs=5e-3)


def test_two_way_unbalanced_type3_matches_statsmodels():
    drop = {("OJ", 0.5, 0), ("OJ", 0.5, 3), ("VC", 2.0, 7), ("OJ", 1.0, 2), ("VC", 1.0, 9)}
    res = prism.two_way_anova(_tooth_grid(drop), 10, None, None, ("supp", "dose"), "none")
    tg = load("ToothGrowth")
    tg["i"] = tg.groupby(["supp", "dose"]).cumcount()
    keep = tg[[(s, d, i) not in drop for s, d, i in zip(tg.supp, tg.dose, tg.i)]]
    fit = smf.ols("len ~ C(supp, Sum) * C(dose, Sum)", keep).fit()
    ref = sm.stats.anova_lm(fit, typ=3)
    a = res.raw("anova")
    assert a["supp"]["ss"] == pytest.approx(ref.loc["C(supp, Sum)", "sum_sq"], rel=1e-9)
    assert a["dose"]["ss"] == pytest.approx(ref.loc["C(dose, Sum)", "sum_sq"], rel=1e-9)
    assert a["Interaction"]["ss"] == pytest.approx(ref.loc["C(supp, Sum):C(dose, Sum)", "sum_sq"], rel=1e-9)


def test_two_way_without_replicates_equals_rbd():
    from opstat_engine import designs
    Y = np.array([[25.1, 26.0, 24.8], [28.4, 27.9, 29.1], [22.0, 23.5, 21.8], [30.2, 31.0, 29.6]])
    res = prism.two_way_anova(Y, 1, None, None, ("Treatment", "Block"), "none")
    core = designs.rbd(Y.tolist()).raw("core")
    a = res.raw("anova")
    assert a["Treatment"]["ss"] == pytest.approx(core["trss"]) and a["Block"]["ss"] == pytest.approx(core["rss"])
    assert res.raw("mse") == pytest.approx(core["mse"])


# ------------------------------------------------------------------ column statistics, outliers, contingency
def test_column_stats_and_normality():
    tg = load("ToothGrowth")
    res = prism.column_stats([tg.len.tolist()], ["len"])
    row = _rows(res, "Normality")[0]
    assert row[1] == pytest.approx(0.96743, abs=5e-6)          # R: shapiro.test -> W = 0.96743
    assert row[2] == pytest.approx(0.1091, abs=5e-5)           # p-value = 0.1091
    from statsmodels.stats.diagnostic import normal_ad
    a2, p = normal_ad(tg.len.to_numpy())
    assert row[7] == pytest.approx(a2, rel=1e-9) and row[8] == pytest.approx(p, rel=1e-6)
    d = _rows(res, "Descriptive")[0]
    x = tg.len.to_numpy()
    assert d[8] == pytest.approx(x.mean()) and d[9] == pytest.approx(x.std(ddof=1)) and d[10] == pytest.approx(x.std(ddof=1) / math.sqrt(60))


def test_grubbs_finds_the_planted_outlier():
    x = [4.17, 5.58, 5.18, 6.11, 4.5, 4.61, 5.17, 4.53, 5.33, 9.85]
    res = prism.grubbs(x)
    assert res.raw("removed") == [9.85]
    a = np.array(x)
    G = abs(9.85 - a.mean()) / a.std(ddof=1)
    assert _rows(res, "Steps")[0][5] == pytest.approx(G)


def test_fisher_exact_tea_tasting_matches_r():
    res = prism.fisher_exact([[3, 1], [1, 3]])
    assert res.raw("p") == pytest.approx(0.4857, abs=5e-5)     # R: fisher.test(TeaTasting) p-value = 0.4857
    assert res.raw("or") == pytest.approx(6.408309, rel=1e-5)  # odds ratio 6.408309 (R optimiser tolerance)
    eff = _rows(res, "Effect size")[0]
    # exact conditional limits: each tail of Fisher's noncentral hypergeometric is exactly 0.025 at the bound
    from scipy.stats import nchypergeom_fisher as H
    assert H.sf(2, 8, 4, 4, eff[2]) == pytest.approx(0.025, abs=1e-9)
    assert H.cdf(3, 8, 4, 4, eff[3]) == pytest.approx(0.025, abs=1e-9)
    # R prints 0.2117329 to 621.9337505; its root finder is looser (tail 0.02517 at its upper bound)
    assert eff[2] == pytest.approx(0.2117329, rel=5e-5) and eff[3] == pytest.approx(621.9337505, rel=1e-2)


# ------------------------------------------------------------------ dose-response (R drc: ryegrass, LL.4)
def test_four_parameter_logistic_matches_drc():
    rg = load("ryegrass")
    xs = sorted(rg.conc.unique())
    ys = [rg[rg.conc == c].rootl.tolist() for c in xs]
    res = prism.dose_response(xs, ys)
    bottom, top, logec50, hill = res.raw("params")
    # drc::drm(rootl ~ conc, data = ryegrass, fct = LL.4()): b = 2.98222, c = 0.48141, d = 7.79296, e = 3.05795
    assert bottom == pytest.approx(0.48141, abs=5e-5)
    assert top == pytest.approx(7.79296, abs=5e-5)
    assert 10 ** logec50 == pytest.approx(3.05795, abs=5e-5)
    assert hill == pytest.approx(-2.98222, abs=5e-5)           # Prism Hill slope = -b
    fit = _rows(res, "Goodness of fit")[0]
    assert fit[3] == pytest.approx(0.5196, abs=5e-5)           # residual standard error 0.5196 on 20 df
    assert fit[0] == 20


# ------------------------------------------------------------------ survival (R survival: aml)
def test_kaplan_meier_and_logrank_aml_match_r():
    aml = load("aml")
    rec = [(t, c, "Maintained" if g == 1 else "Nonmaintained") for t, c, g in zip(aml.time, aml.cens, aml.group)]
    res = prism.survival(rec)
    lr = res.raw("logrank")
    assert lr["chi"] == pytest.approx(3.3964, abs=5e-5)        # R: survdiff -> Chisq = 3.4 on 1 df, p = 0.0653
    assert lr["p"] == pytest.approx(0.0653, abs=5e-5)
    assert res.raw("median") == [31.0, 23.0]                   # R: survfit medians 31 and 23
    km = _rows(res, "Kaplan-Meier estimate — Maintained")
    # independent Kaplan-Meier (product limit) and Greenwood SE, computed to full precision
    grp = [(t, c) for t, c, g in rec if g == "Maintained"]
    S, gw, want = 1.0, 0.0, []
    for tt in sorted({t for t, c in grp if c}):
        n_at = sum(1 for t, c in grp if t >= tt)
        d_ = sum(1 for t, c in grp if t == tt and c)
        S *= 1 - d_ / n_at
        gw += d_ / (n_at * (n_at - d_)) if n_at > d_ else 0.0
        want.append((S, S * math.sqrt(gw)))
    got = [(r[4], r[5]) for r in km if r[2] > 0]
    assert len(got) == len(want) == 7
    for (s_got, se_got), (s_ref, se_ref) in zip(got, want):
        assert s_got == pytest.approx(s_ref, abs=1e-12)
        assert se_got == pytest.approx(se_ref, abs=1e-12)
    assert [round(s_, 4) for s_, _ in want] == [0.9091, 0.8182, 0.7159, 0.6136, 0.4909, 0.3682, 0.1841]
    assert want[0][1] == pytest.approx(0.0867, abs=5e-5)       # Greenwood SE at t = 9


# ------------------------------------------------------------------ published basics (R)
def test_basic_statistics_match_published_r_outputs():
    w = load("women")
    reg = basic.regression(w.weight.tolist(), [w.height.tolist()], ["height"])
    assert reg.raw("beta") == [pytest.approx(-87.51667, abs=5e-6), pytest.approx(3.45, abs=1e-9)]   # lm(weight ~ height)
    sl = load("sleep")
    x, y = sl[sl.group == 1].extra.tolist(), sl[sl.group == 2].extra.tolist()
    t2 = basic.t_two_sample(x, y).raw_rows("t-test")
    assert t2[1][1] == pytest.approx(-1.8608, abs=5e-5) and t2[1][2] == pytest.approx(stats.ttest_ind(x, y, equal_var=False).df, rel=1e-9)  # Welch
    assert t2[1][3] == pytest.approx(stats.ttest_ind(x, y, equal_var=False).pvalue, rel=1e-9)
    chi = basic.chi_contingency([[762, 327, 468], [484, 239, 477]], yates=True)
    assert chi.raw("chi2") == pytest.approx(stats.chi2_contingency([[762, 327, 468], [484, 239, 477]])[0], rel=1e-10)  # R: 30.07


# ------------------------------------------------------------------ OPSTAT-style multi-character
def _oats_subset():
    ro = load("rothamsted.oats")
    trts = sorted(ro.trt.unique())[:6]
    return ro[ro.trt.isin(trts)].copy(), trts


def _check_against_statsmodels(res, df, chars, design):
    summ = {r[0]: r for r in res.raw("summary")}
    for ch in chars:
        f = f"{ch} ~ C(block) + C(trt)" if design == "rbd" else f"{ch} ~ C(trt)"
        a = sm.stats.anova_lm(smf.ols(f, df).fit(), typ=1)
        mse = a.loc["Residual", "mean_sq"]
        assert summ[ch][2] == pytest.approx(a.loc["C(trt)", "F"], rel=1e-9)
        r = df.groupby("trt").size().iloc[0]
        assert summ[ch][5] == pytest.approx(math.sqrt(mse / r), rel=1e-9)            # SE(m)
        assert summ[ch][6] == pytest.approx(math.sqrt(2 * mse / r), rel=1e-9)        # SE(d)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_multichar_long_layout_any_row_order(seed):
    df, trts = _oats_subset()
    shuffled = df.sample(frac=1, random_state=seed)
    text = "Treatment\tReplication\tGrain\tStraw\n" + "\n".join(
        f"{t}\t{b}\t{g}\t{s}" for t, b, g, s in zip(shuffled.trt, shuffled.block, shuffled.grain, shuffled.straw))
    res = multichar.multi_character(text, 6, 8, 2, "rbd")
    summ = {r[0]: r for r in res.raw("summary")}
    assert set(summ) == {"Grain", "Straw"}
    df2 = df.rename(columns={"grain": "Grain", "straw": "Straw"})
    _check_against_statsmodels(res, df2, ["Grain", "Straw"], "rbd")
    # per-treatment SD and SE of the raw replications
    rows = _rows(res, "Grain: treatment mean, SD and SE")
    order = list(dict.fromkeys(shuffled.trt))
    for r in rows:
        v = df[df.trt == r[0]].grain
        assert r[2] == pytest.approx(v.mean()) and r[3] == pytest.approx(v.std(ddof=1))
        assert r[4] == pytest.approx(v.std(ddof=1) / math.sqrt(len(v)))
    assert [r[0] for r in rows] == order


def test_multichar_wide_and_stacked_layouts_agree():
    df, trts = _oats_subset()
    df = df.rename(columns={"grain": "Grain", "straw": "Straw"})
    blocks = sorted(df.block.unique())
    G = df.pivot(index="trt", columns="block", values="Grain").loc[trts]
    S = df.pivot(index="trt", columns="block", values="Straw").loc[trts]
    head = "Variety\t" + "\t".join(f"Grain R{i + 1}" for i in range(8)) + "\t" + "\t".join(f"Straw R{i + 1}" for i in range(8))
    wide = head + "\n" + "\n".join(f"{t}\t" + "\t".join(map(str, G.loc[t])) + "\t" + "\t".join(map(str, S.loc[t])) for t in trts)
    r_wide = multichar.multi_character(wide, 6, 8, 2, "rbd")
    stacked = "\n".join("\t".join(map(str, G.loc[t])) for t in trts) + "\n\n" + "\n".join("\t".join(map(str, S.loc[t])) for t in trts)
    r_stack = multichar.multi_character(stacked, 6, 8, 2, "rbd", char_names=["Grain", "Straw"])
    for res in (r_wide, r_stack):
        _check_against_statsmodels(res, df, ["Grain", "Straw"], "rbd")
    assert [r[0] for r in _rows(r_wide, "Grain: treatment mean")] == trts


def test_multichar_crd_plantgrowth_without_labels():
    pg = load("PlantGrowth")
    text = "\n".join(f"{v}" for v in pg.weight)               # treatment-wise order, one character
    res = multichar.multi_character(text, 3, 10, 1, "crd", char_names=["weight"])
    a = sm.stats.anova_lm(smf.ols("weight ~ C(group)", pg).fit(), typ=1)
    s = res.raw("summary")[0]
    assert s[2] == pytest.approx(a.F.iloc[0]) and s[3] == pytest.approx(0.01591, abs=5e-6)


def test_multichar_numeric_codes_and_clear_errors():
    df, trts = _oats_subset()
    code = {t: i + 1 for i, t in enumerate(trts)}
    bcode = {b: i + 1 for i, b in enumerate(sorted(df.block.unique()))}
    text = "\n".join(f"{code[t]}\t{bcode[b]}\t{g}" for t, b, g in zip(df.trt, df.block, df.grain))   # no heading
    res = multichar.multi_character(text, 6, 8, 1, "rbd")
    a = sm.stats.anova_lm(smf.ols("grain ~ C(block) + C(trt)", df).fit(), typ=1)
    assert res.raw("summary")[0][2] == pytest.approx(a.loc["C(trt)", "F"], rel=1e-9)
    with pytest.raises(ValueError, match="does not fit"):
        multichar.multi_character(text, 7, 8, 1, "rbd")


# ------------------------------------------------------------------ Dunnett: exact multivariate-t integration
def _ref_dunnett_cdf(d, ratios, df):
    """Independent reference: nested scipy.integrate.quad over chi(df) and the shared control component."""
    from scipy import integrate, stats as st
    r = np.asarray(ratios, float)

    def inner(s):
        def f(z):
            a = d * s * np.sqrt(1 + r)
            return st.norm.pdf(z) * np.prod(st.norm.cdf(np.sqrt(r) * z + a) - st.norm.cdf(np.sqrt(r) * z - a))
        return integrate.quad(f, -12, 12, epsabs=1e-12, epsrel=1e-12, limit=200)[0]

    fs = lambda s: inner(s) * st.chi.pdf(s * math.sqrt(df), df) * math.sqrt(df)
    return integrate.quad(fs, 0, 6, epsabs=1e-11, epsrel=1e-11, limit=100)[0]


def test_dunnett_plantgrowth_exact_critical_value_and_pvalues():
    from opstat_engine.compare import dunnett_crit, dunnett_pvalue
    crit = dunnett_crit([1, 1], 27)
    ref = crit                                                 # validated below: the reference cdf at crit is 0.95
    assert _ref_dunnett_cdf(crit, [1, 1], 27) == pytest.approx(0.95, abs=1e-8)   # slope ~0.1 => crit good to 1e-7
    assert crit == pytest.approx(2.333412, abs=5e-5)         # exact two-sided 95% Dunnett value, k=2, df=27
    gs = _pg()
    res = prism.one_way_anova(gs, PG, "dunnett", control=1)
    rows = _rows(res, "Multiple comparisons")
    msw = sum(((np.array(g) - np.mean(g)) ** 2).sum() for g in gs) / 27
    se = math.sqrt(2 * msw / 10)
    for row, g in zip(rows, gs[1:]):
        diff = np.mean(g) - np.mean(gs[0])
        assert row[1] == pytest.approx(diff, abs=1e-12)
        assert row[4] == pytest.approx(diff / se, abs=1e-12)
        assert row[5] == pytest.approx(1 - _ref_dunnett_cdf(abs(diff) / se, [1, 1], 27), abs=5e-5)
        assert row[2] == pytest.approx(diff - ref * se, abs=5e-5)
        assert row[3] == pytest.approx(diff + ref * se, abs=5e-5)
    assert dunnett_pvalue(2.5, [1, 1], 27) == pytest.approx(1 - _ref_dunnett_cdf(2.5, [1, 1], 27), abs=5e-5)


def test_dunnett_unequal_n_matches_reference_and_is_deterministic():
    from opstat_engine.compare import dunnett_cdf
    for ratios, df in (([0.5, 1.5, 2.0], 17), ([1, 1, 1, 1], 40), ([0.8], 6)):
        assert dunnett_cdf(2.6, ratios, df) == pytest.approx(_ref_dunnett_cdf(2.6, ratios, df), abs=5e-5)
    gs = _pg()
    a = _rows(prism.one_way_anova(gs, PG, "dunnett", control=1), "Multiple comparisons")
    b = _rows(prism.one_way_anova(gs, PG, "dunnett", control=1), "Multiple comparisons")
    assert [r[1:6] for r in a] == [r[1:6] for r in b]


# ------------------------------------------------------------------ exact normal quantile (not 1.96)
def test_fisher_relative_risk_ci_uses_exact_normal_quantile():
    from scipy import stats as st
    a, b, c, d = 30, 2, 5, 40
    rr = (a / (a + b)) / (c / (c + d))
    se = math.sqrt(1 / a - 1 / (a + b) + 1 / c - 1 / (c + d))
    z = st.norm.ppf(0.975)
    row = _rows(prism.fisher_exact([[a, b], [c, d]]), "Effect size")[1]
    assert row[1] == pytest.approx(rr, abs=1e-12)
    assert row[2] == pytest.approx(rr * math.exp(-z * se), abs=5e-5)
    assert row[3] == pytest.approx(rr * math.exp(z * se), abs=5e-5)
    assert abs(row[3] - rr * math.exp(1.96 * se)) > 5e-5      # the rounded 1.96 would be visibly wrong at 4 dp


def test_survival_hazard_ratio_ci_uses_exact_normal_quantile():
    from scipy import stats as st
    aml = load("aml")
    rec = [(t, c, "Maintained" if g == 1 else "Nonmaintained") for t, c, g in zip(aml.time, aml.cens, aml.group)]
    res = prism.survival(rec)
    obs = {g: 0.0 for g in ("Maintained", "Nonmaintained")}
    for t, c, g in rec:
        obs[g] += c
    # expected events by the log-rank hypergeometric sums, computed directly
    times = sorted({t for t, c, g in rec if c})
    ex = {g: 0.0 for g in obs}
    for tt in times:
        at = [(t, c, g) for t, c, g in rec if t >= tt]
        n = len(at)
        dd = sum(1 for t, c, g in at if t == tt and c)
        for g in obs:
            ng = sum(1 for t, c, gg in at if gg == g)
            ex[g] += dd * ng / n
    hr = (obs["Maintained"] / ex["Maintained"]) / (obs["Nonmaintained"] / ex["Nonmaintained"])
    sl = math.sqrt(1 / ex["Maintained"] + 1 / ex["Nonmaintained"])
    z = st.norm.ppf(0.975)
    row = _rows(res, "Hazard ratio (log-rank, O/E method)")[0]
    assert row[1] == pytest.approx(hr, abs=5e-5)
    assert row[2] == pytest.approx(hr * math.exp(-z * sl), abs=5e-5)
    assert row[3] == pytest.approx(hr * math.exp(z * sl), abs=5e-5)


# ------------------------------------------------------------------ statistics inside text keep 4 decimals
def test_text_embedded_statistics_show_four_decimals():
    from scipy import stats as st
    gs = _pg()
    res = prism.one_way_anova(gs, PG, "tukey")
    F = st.f_oneway(*gs).statistic
    assert _rows(res, "ANOVA table")[0][4] == f"F (2, 27) = {F:.4f}"
    welch = _rows(res, "Equal-variance tests and Welch's ANOVA")[2][2]
    assert re_fullmatch(r"\(2, \d+\.\d{4}\)", welch)


def re_fullmatch(pat, s):
    import re
    return re.fullmatch(pat, s) is not None
