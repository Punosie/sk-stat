"""Validation against real published datasets, run through the HTTP API.

References are independent: statsmodels OLS type-I ANOVA (exact for balanced data), scipy,
MixedLM, statsmodels' Tukey HSD, and published values (Yates 1935 oats split plot).
Datasets: R `datasets` (PlantGrowth, OrchardSprays, npk, sleep, HairEyeColor), nlme (Oats),
agridat (Gomez & Gomez rice trials, omer.sorghum, besag.elbatan, rothamsted.oats, mcleod.barley,
cramer.cucumber, grover.diallel) and agricolae (LxT).
"""
import math
import time

import numpy as np
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

from helpers import cell, groups, letters_consistent, load, table, tsv

approx = lambda v, rel=2e-4: pytest.approx(v, rel=rel, abs=5.1e-5)  # output is rounded to >= 4 significant digits


def anova(formula, df):
    return sm.stats.anova_lm(smf.ols(formula, df).fit(), typ=1)


# ------------------------------------------------------------------ basic statistics
def test_t_tests(analyze):
    pg = load("PlantGrowth")
    g = {k: v.weight.tolist() for k, v in pg.groupby("group")}
    res = analyze("t1", data="\n".join(map(str, g["ctrl"])), mu=5)
    assert table(res, "Result")["rows"][0][5] == approx(stats.ttest_1samp(g["ctrl"], 5).statistic)
    res = analyze("t2", data=tsv(zip(g["ctrl"], g["trt1"])))
    assert cell(res, "t-test", "Equal", "t") == approx(stats.ttest_ind(g["ctrl"], g["trt1"]).statistic)
    assert cell(res, "t-test", "Unequal", "t") == approx(stats.ttest_ind(g["ctrl"], g["trt1"], equal_var=False).statistic)
    sl = load("sleep")
    x, y = sl[sl.group == 1].extra.tolist(), sl[sl.group == 2].extra.tolist()
    res = analyze("tpaired", data=tsv(zip(x, y)))
    assert table(res, "Result")["rows"][0][4] == approx(stats.ttest_rel(x, y).statistic)


def test_regression_correlation_descriptive(analyze):
    mb = load("mcleod.barley")
    cols = ["yield", "plants", "tillers", "heads", "grains", "weight"]
    res = analyze("regression", data=tsv(mb[cols].values), names=", ".join(cols[1:]))
    fit = smf.ols("Q('yield') ~ plants + tillers + heads + grains + weight", mb).fit()
    for nm in cols[1:]:
        assert cell(res, "Coefficients", nm, "Estimate") == approx(fit.params[nm])
    assert table(res, "Fit")["rows"][0][0] == approx(fit.rsquared)
    assert cell(res, "ANOVA", "Regression", "F") == approx(fit.fvalue)
    res = analyze("corr", data=tsv(mb[cols].values), names=", ".join(cols))
    assert float(cell(res, "Correlation coefficients", "yield", "heads")) == pytest.approx(mb[cols].corr().values[0, 3], abs=1e-4)
    res = analyze("descriptive", data=tsv(mb[cols].values), names=", ".join(cols))
    assert cell(res, "Summary", "tillers", "Skewness") == approx(stats.skew(mb.tillers, bias=False))
    assert cell(res, "Summary", "grains", "Kurtosis") == approx(stats.kurtosis(mb.grains, bias=False))


def test_chi_square_contingency(analyze):
    he = load("HairEyeColor")
    tab = he.groupby(["Hair", "Eye"]).Freq.sum().unstack()
    res = analyze("chisq", data=tsv(tab.values), yates="1")
    assert table(res, "Result")["rows"][0][0] == approx(stats.chi2_contingency(tab.values)[0])


# ------------------------------------------------------------------ CRD
PG_NAMES = ["ctrl", "trt1", "trt2"]


def _pg_cols(df):
    return [df[df.group == n].weight.tolist() for n in PG_NAMES]


def test_crd_anova_and_tukey(analyze):
    pg = load("PlantGrowth")
    a = anova("weight ~ C(group)", pg)
    res = analyze("crd", data=tsv(zip(*_pg_cols(pg))), names=", ".join(PG_NAMES), method="tukey")
    assert cell(res, "ANOVA", "Treat", "SS") == approx(a.sum_sq.iloc[0])
    assert cell(res, "ANOVA", "Error", "SS") == approx(a.sum_sq.iloc[1])
    assert cell(res, "ANOVA", "Treat", "F cal.") == approx(a.F.iloc[0])
    tk = pairwise_tukeyhsd(pg.weight, pg.group)
    reject = {(r[0], r[1]): bool(r[-1]) for r in tk.summary().data[1:]}
    assert not letters_consistent(groups(res, "Mean comparison"), reject)


@pytest.mark.parametrize("drop", [[9, 17, 18, 19], [0, 1, 2, 3, 4, 25], [10, 11, 12, 13, 14, 15]])
def test_crd_unequal_tukey_kramer_matches_statsmodels(analyze, drop):
    sub = load("PlantGrowth").drop(index=drop)
    cols = _pg_cols(sub)
    L = max(map(len, cols))
    rows = [[c[i] if i < len(c) else "" for c in cols] for i in range(L)]
    res = analyze("crd", data=tsv(rows), names=", ".join(PG_NAMES), method="tukey")
    a = anova("weight ~ C(group)", sub)
    assert cell(res, "ANOVA", "Treat", "SS") == approx(a.sum_sq.iloc[0])
    assert "Tukey-Kramer" in table(res, "Mean comparison")["heading"]
    tk = pairwise_tukeyhsd(sub.weight, sub.group)          # Tukey-Kramer for unequal n
    reject = {(r[0], r[1]): bool(r[-1]) for r in tk.summary().data[1:]}
    assert not letters_consistent(groups(res, "Mean comparison"), reject)


def test_crd_unequal_lsd_letters_match_pairwise_cd(analyze):
    sub = load("PlantGrowth").drop(index=[0, 1, 2, 3, 4, 25])
    cols = _pg_cols(sub)
    L = max(map(len, cols))
    rows = [[c[i] if i < len(c) else "" for c in cols] for i in range(L)]
    res = analyze("crd", data=tsv(rows), names=", ".join(PG_NAMES), method="lsd")
    mse = anova("weight ~ C(group)", sub).mean_sq.iloc[1]
    dfe = len(sub) - 3
    t = stats.t.ppf(0.975, dfe)
    reject = {}
    for i in range(3):
        for j in range(i + 1, 3):
            cd = t * math.sqrt(mse * (1 / len(cols[i]) + 1 / len(cols[j])))
            reject[(PG_NAMES[i], PG_NAMES[j])] = abs(np.mean(cols[i]) - np.mean(cols[j])) >= cd
    assert not letters_consistent(groups(res, "Mean comparison"), reject)


# ------------------------------------------------------------------ Latin square, factorial
def test_latin_square_orchard_sprays(analyze):
    o = load("OrchardSprays")
    val = o.pivot(index="rowpos", columns="colpos", values="decrease").values
    trt = o.pivot(index="rowpos", columns="colpos", values="treatment").values
    res = analyze("lsd", data=tsv(val), trt=tsv(trt), method="lsd")
    a = anova("decrease ~ C(rowpos) + C(colpos) + C(treatment)", o)
    assert cell(res, "ANOVA", "Rows", "SS") == approx(a.sum_sq.iloc[0])
    assert cell(res, "ANOVA", "Treat", "SS") == approx(a.sum_sq.iloc[2])
    assert cell(res, "ANOVA", "Error", "MSS") == approx(a.mean_sq.iloc[3])


def test_latin_square_labels_sort_naturally(analyze):
    labels = [[f"T{(i + j) % 10 + 1}" for j in range(10)] for i in range(10)]
    vals = [[10 + (i * 3 + j * 7) % 11 for j in range(10)] for i in range(10)]
    res = analyze("lsd", data=tsv(vals), trt=tsv(labels), method="none")
    assert [r[0] for r in table(res, "Treatment means")["rows"]] == [f"T{k}" for k in range(1, 11)]


def test_factorial_npk_crd(analyze):
    n = load("npk").sort_values(["N", "P", "K"])
    rows = [g["yield"].tolist() for _, g in n.groupby(["N", "P", "K"])]
    res = analyze("factorial", data=tsv(rows), levels="2,2,2", names="N, P, K", design="crd", method="lsd")
    a = anova("Q('yield') ~ C(N) * C(P) * C(K)", n)
    anova_rows = {str(r[0]).strip(): r for r in table(res, "ANOVA")["rows"]}
    for src, idx in [("N", "C(N)"), ("P", "C(P)"), ("K", "C(K)"), ("N x P", "C(N):C(P)"), ("N x P x K", "C(N):C(P):C(K)")]:
        assert anova_rows[src][2] == approx(a.loc[idx, "sum_sq"])
    assert anova_rows["Error"][3] == approx(a.loc["Residual", "mean_sq"])


def test_factorial_interaction_letters_match_pairwise_lsd(analyze):
    oa = load("Oats").sort_values(["Variety", "nitro", "Block"])
    rows = [g.sort_values("Block")["yield"].tolist() for _, g in oa.groupby(["Variety", "nitro"])]
    res = analyze("factorial", data=tsv(rows), levels="3,4", names="V, N", design="rbd", method="lsd")
    a = anova("Q('yield') ~ C(Block) + C(Variety) * C(nitro)", oa)
    assert cell(res, "ANOVA", "V x", "SS") == approx(a.loc["C(Variety):C(nitro)", "sum_sq"])
    mse, dfe = a.loc["Residual", "mean_sq"], a.loc["Residual", "df"]
    cd = stats.t.ppf(0.975, dfe) * math.sqrt(2 * mse / 6)
    cells = oa.groupby(["Variety", "nitro"])["yield"].mean()
    names = {k: f"V{i // 4 + 1} N{i % 4 + 1}" for i, k in enumerate(cells.index)}
    reject = {(names[x], names[y]): abs(cells[x] - cells[y]) >= cd
              for i, x in enumerate(cells.index) for y in list(cells.index)[i + 1:]}
    assert not letters_consistent(groups(res, "V x N (combination means)"), reject)


# ------------------------------------------------------------------ split, strip, split-split
OATS_PUBLISHED = {"Replications": 15875.28, "Main plot": 1786.36, "Error (a)": 6013.31,
                  "Sub plot": 20020.50, "Variety x": 321.75, "Error (b)": 7968.75}


def test_split_plot_yates_oats_published(analyze):
    oa = load("Oats").sort_values(["Variety", "nitro", "Block"])
    rows = [g.sort_values("Block")["yield"].tolist() for _, g in oa.groupby(["Variety", "nitro"])]
    res = analyze("split", data=tsv(rows), a=3, b=4, names="Variety, Nitrogen", method="lsd")
    for src, ss in OATS_PUBLISHED.items():
        assert cell(res, "ANOVA", src, "SS") == pytest.approx(ss, abs=0.01)
    assert cell(res, "ANOVA", "Main plot", "F cal.") == approx((1786.36 / 2) / (6013.31 / 10))
    assert cell(res, "ANOVA", "Sub plot", "F cal.") == approx((20020.5 / 3) / (7968.75 / 45))
    # B within each A: letters agree with pairwise LSD on Error (b), r = 6
    eb, dfb = 7968.75 / 45, 45
    cd = stats.t.ppf(0.975, dfb) * math.sqrt(2 * eb / 6)
    for vi, var in enumerate(sorted(oa.Variety.unique())):
        m = oa[oa.Variety == var].groupby("nitro")["yield"].mean().tolist()
        reject = {(f"Nitrogen{i + 1}", f"Nitrogen{j + 1}"): abs(m[i] - m[j]) >= cd
                  for i in range(4) for j in range(i + 1, 4)}
        assert not letters_consistent(groups(res, f"Nitrogen within Variety{vi + 1}"), reject)
    assert table(res, "Variety within Nitrogen1")  # weighted-t comparison present for LSD


def test_strip_plot_gomez(analyze):
    s = load("gomez.stripplot").sort_values(["gen", "nitro", "rep"])
    rows = [g.sort_values("rep")["yield"].tolist() for _, g in s.groupby(["gen", "nitro"])]
    res = analyze("strip", data=tsv(rows), a=6, b=3, names="Genotype, Nitrogen")
    a = anova("Q('yield') ~ C(rep) + C(gen) + C(rep):C(gen) + C(nitro) + C(rep):C(nitro) + C(gen):C(nitro)", s)
    for lab, term in [("Replications", "C(rep)"), ("Horizontal", "C(gen)"), ("Error (a)", "C(rep):C(gen)"),
                      ("Vertical", "C(nitro)"), ("Error (b)", "C(rep):C(nitro)"), ("Genotype x", "C(gen):C(nitro)"),
                      ("Error (c)", "Residual")]:
        assert cell(res, "ANOVA", lab, "SS") == pytest.approx(a.loc[term, "sum_sq"], rel=1e-7)


def test_strip_plot_gomez_mean_comparisons(analyze):
    s = load("gomez.stripplot").sort_values(["gen", "nitro", "rep"])
    rows = [g.sort_values("rep")["yield"].tolist() for _, g in s.groupby(["gen", "nitro"])]
    res = analyze("strip", data=tsv(rows), a=6, b=3, names="G, N", method="lsd")
    a = anova("Q('yield') ~ C(rep) + C(gen) + C(rep):C(gen) + C(nitro) + C(rep):C(nitro) + C(gen):C(nitro)", s)
    (Ea, dfa), (Eb, dfb), (Ec, dfc) = [(a.loc[t, "mean_sq"], a.loc[t, "df"])
                                       for t in ("C(rep):C(gen)", "C(rep):C(nitro)", "Residual")]
    r, na, nb = 3, 6, 3
    t = lambda df: stats.t.ppf(0.975, df)

    def check(heading, means, cd, prefix):
        names = [f"{prefix}{k + 1}" for k in range(len(means))]
        reject = {(names[i], names[j]): abs(means[i] - means[j]) >= cd
                  for i in range(len(means)) for j in range(i + 1, len(means))}
        assert not letters_consistent(groups(res, heading), reject), heading
    cell_m = s.groupby(["gen", "nitro"])["yield"].mean().unstack().values
    check("G (Error a)", cell_m.mean(axis=1), t(dfa) * math.sqrt(2 * Ea / (r * nb)), "G")
    check("N (Error b)", cell_m.mean(axis=0), t(dfb) * math.sqrt(2 * Eb / (r * na)), "N")
    # N within a level of G: SE(d) = sqrt(2[(a-1)Ec + Eb]/(ra)), weighted t over (Ec, Eb)
    w3 = ((na - 1) * Ec * t(dfc) + Eb * t(dfb)) / ((na - 1) * Ec + Eb)
    cd3 = w3 * math.sqrt(2 * ((na - 1) * Ec + Eb) / (r * na))
    for i in range(na):
        check(f"N within G{i + 1}", cell_m[i], cd3, "N")
    w4 = ((nb - 1) * Ec * t(dfc) + Ea * t(dfa)) / ((nb - 1) * Ec + Ea)
    cd4 = w4 * math.sqrt(2 * ((nb - 1) * Ec + Ea) / (r * nb))
    for j in range(nb):
        check(f"G within N{j + 1}", cell_m[:, j], cd4, "G")
    res = analyze("strip", data=tsv(rows), a=6, b=3, names="G, N", method="tukey")
    assert table(res, "Tukey's HSD — G (Error a)") and table(res, "Tukey's HSD — N (Error b)")


def _splitsplit_rows():
    s = load("gomez.splitsplit")
    s["m"] = s.management.map({"Minimum": 0, "Optimum": 1, "Intensive": 2})
    s = s.sort_values(["nitro", "m", "gen", "rep"])
    return s, [g.sort_values("rep")["yield"].tolist() for _, g in s.groupby(["nitro", "m", "gen"])]


def test_split_split_plot_gomez(analyze):
    s, rows = _splitsplit_rows()
    res = analyze("splitsplit", data=tsv(rows), a=5, b=3, c=3, names="N, M, V", method="lsd")
    a = anova("Q('yield') ~ C(rep) + C(nitro) + C(rep):C(nitro) + C(m) + C(nitro):C(m) + C(rep):C(nitro):C(m)"
              " + C(gen) + C(nitro):C(gen) + C(m):C(gen) + C(nitro):C(m):C(gen)", s)
    for lab, term in [("Replications", "C(rep)"), ("Main plot", "C(nitro)"), ("Error (a)", "C(rep):C(nitro)"),
                      ("Sub plot", "C(m)"), ("N x M", "C(nitro):C(m)"), ("Error (b)", "C(rep):C(nitro):C(m)"),
                      ("Sub-sub", "C(gen)"), ("N x V", "C(nitro):C(gen)"), ("M x V", "C(m):C(gen)"),
                      ("N x M x V", "C(nitro):C(m):C(gen)"), ("Error (c)", "Residual")]:
        assert cell(res, "ANOVA", lab, "SS") == approx(a.loc[term, "sum_sq"], rel=1e-6), lab
    ec = a.loc["Residual", "mean_sq"]
    dfc = a.loc["Residual", "df"]
    assert cell(res, "SE and C.D.", "V at same N x M", "C.D. (5%)") == approx(stats.t.ppf(0.975, dfc) * math.sqrt(2 * ec / 3))
    # weighted t lies between the two component t values
    sed_row = [r for r in table(res, "SE and C.D.")["rows"] if r[0] == "N at same M x V"][0]
    tw = sed_row[3] / sed_row[2]
    ts = sorted(stats.t.ppf(0.975, a.loc[t, "df"]) for t in ("C(rep):C(nitro)", "C(rep):C(nitro):C(m)", "Residual"))
    assert ts[0] - 1e-3 <= tw <= ts[-1] + 1e-3


# ------------------------------------------------------------------ RBD with many entries, pooled
def test_rbd_50_entries_letters_and_speed(analyze):
    e = load("besag.elbatan").sort_values(["gen", "col"])
    M = e.pivot(index="gen", columns="col", values="yield")
    names = list(M.index)
    a = anova("Q('yield') ~ C(col) + C(gen)", e)
    res = analyze("rbd", data=tsv(M.values), names=", ".join(names), method="lsd")
    assert cell(res, "ANOVA", "Treat", "SS") == approx(a.sum_sq.iloc[1])
    t0 = time.perf_counter()
    res = analyze("rbd", data=tsv(M.values), names=", ".join(names), method="tukey")
    mse, dfe = a.mean_sq.iloc[2], a.df.iloc[2]
    q = stats.studentized_range.ppf(0.95, 50, dfe) * math.sqrt(mse / 3)
    means = M.mean(axis=1)
    reject = {(x, y): abs(means[x] - means[y]) >= q for i, x in enumerate(names) for y in names[i + 1:]}
    assert not letters_consistent(groups(res, "Mean comparison"), reject)
    res = analyze("rbd", data=tsv(M.values), names=", ".join(names), method="dmrt")
    assert time.perf_counter() - t0 < 5          # was > 4 s for DMRT alone before the fast quantile
    ranges = [float(r[1]) for r in table(res, "DMRT critical ranges")["rows"]]
    assert ranges[0] / math.sqrt(mse / 3) == pytest.approx(2.80, rel=0.01)   # Duncan's table, df ≈ 100
    assert all(b >= x - 1e-9 for x, b in zip(ranges, ranges[1:]))


def test_pooled_rbd_omer_sorghum(analyze):
    o = load("omer.sorghum")
    envs = sorted(o.env.unique())
    blocks = [tsv(o[o.env == ev].pivot(index="gen", columns="rep", values="yield").values) for ev in envs]
    res = analyze("pooled", data="\n\n".join(blocks), method="lsd")
    a = anova("Q('yield') ~ C(env) + C(env):C(rep) + C(gen) + C(gen):C(env)", o)
    for lab, term in [("Environ", "C(env)"), ("Replications", "C(env):C(rep)"), ("Treatments", "C(gen)"),
                      ("Treatments x", "C(gen):C(env)"), ("Pooled error", "Residual")]:
        assert cell(res, "Pooled ANOVA", lab, "SS") == pytest.approx(a.loc[term, "sum_sq"], rel=1e-7)
    mses = [anova("Q('yield') ~ C(rep) + C(gen)", o[o.env == ev]).mean_sq.iloc[2] for ev in envs]
    f, k, sp = 51, len(mses), np.mean(mses)
    chi = (f * k * math.log(sp) - f * sum(map(math.log, mses))) / (1 + (k + 1) / (3 * k * f))
    assert table(res, "Bartlett")["rows"][0][0] == approx(chi)


# ------------------------------------------------------------------ genetics
def test_genetic_parameters_and_correlations_rothamsted(analyze):
    ro = load("rothamsted.oats")
    G = ro.pivot(index="trt", columns="block", values="grain")
    S = ro.pivot(index="trt", columns="block", values="straw")
    data = tsv(G.values) + "\n\n" + tsv(S.values)
    res = analyze("genparam", data=data, names="Grain, Straw", intensity=5)
    a = anova("straw ~ C(block) + C(trt)", ro)
    vg = (a.mean_sq.iloc[1] - a.mean_sq.iloc[2]) / 8
    assert cell(res, "Variability", "straw", "σ²g") == approx(vg)
    ml = smf.mixedlm("straw ~ C(block)", ro, groups=ro.trt).fit(reml=True)
    assert cell(res, "Variability", "straw", "σ²g") == pytest.approx(float(ml.cov_re.iloc[0, 0]), rel=1e-3)
    # grain has genotype MS < error MS: σ²g < 0 is reported, h² clamped to 0, with a warning
    assert cell(res, "Variability", "grain", "σ²g") < 0
    assert cell(res, "Variability", "grain", "h² (bs) %") == 0
    assert any(s["type"] == "note" and "zero or negative" in s["text"] for s in res["sections"])
    res = analyze("gcorr", data=data, names="Grain, Straw")
    assert cell(res, "Pairwise", "Grain", "r_g (genotypic)") == "NA"
    ro["sum"] = ro.grain + ro.straw
    ms = {c: anova(f"{c} ~ C(block) + C(trt)", ro).mean_sq for c in ("grain", "straw", "sum")}
    mpe = (ms["sum"].iloc[2] - ms["grain"].iloc[2] - ms["straw"].iloc[2]) / 2
    mpg = (ms["sum"].iloc[1] - ms["grain"].iloc[1] - ms["straw"].iloc[1]) / 2
    vgg = (ms["grain"].iloc[1] - ms["grain"].iloc[2]) / 8
    vgs = (ms["straw"].iloc[1] - ms["straw"].iloc[2]) / 8
    rp = ((mpg - mpe) / 8 + mpe) / math.sqrt((vgg + ms["grain"].iloc[2]) * (vgs + ms["straw"].iloc[2]))
    assert cell(res, "Pairwise", "Grain", "r_p (phenotypic)") == approx(rp)


def test_path_refuses_undefined_genotypic_correlations(client):
    cc = load("cramer.cucumber")
    traits = ["flowers", "branches", "leaves", "totalfruit"]
    data = "\n\n".join(tsv(cc.pivot(index="cycle", columns="rep", values=t).values) for t in traits)
    r = client.post("/api/analyze/path", json={"fields": {"data": data, "names": ", ".join(traits), "level": "g"}})
    assert r.status_code == 400 and "undefined" in r.json()["detail"]


def _lxt_frames():
    d = load("agricolae.LxT")
    crosses = d.dropna(subset=["line", "tester"]).sort_values(["line", "tester", "replication"])
    lines = d[d.tester.isna()].sort_values(["line", "replication"])
    testers = d[d.line.isna()].sort_values(["tester", "replication"])
    return d, crosses, lines, testers


def test_line_x_tester_agricolae_with_parents(analyze):
    d, crosses, lines, testers = _lxt_frames()
    C = [g["yield"].tolist() for _, g in crosses.groupby(["line", "tester"])]
    P = [g["yield"].tolist() for _, g in lines.groupby("line")] + [g["yield"].tolist() for _, g in testers.groupby("tester")]
    res = analyze("lxt", data=tsv(C), parents=tsv(P), l=5, t=3)
    d = d.assign(geno=d.line.fillna(0).astype(int).astype(str) + "x" + d.tester.fillna(0).astype(int).astype(str))
    full = anova("Q('yield') ~ C(replication) + C(geno)", d)
    within = anova("Q('yield') ~ C(replication) + C(line) * C(tester)", crosses)
    par = d[d.line.isna() | d.tester.isna()]
    par_ss = anova("Q('yield') ~ C(geno)", par).sum_sq.iloc[0]
    rows = {str(r[0]).strip(): r for r in table(res, "ANOVA")["rows"]}
    assert rows["Genotypes"][2] == approx(full.loc["C(geno)", "sum_sq"])
    assert rows["Error"][2] == approx(full.loc["Residual", "sum_sq"])
    assert rows["Parents"][2] == approx(par_ss)
    assert rows["Lines"][2] == approx(within.loc["C(line)", "sum_sq"])
    assert rows["Testers"][2] == approx(within.loc["C(tester)", "sum_sq"])
    assert rows["Lines x Testers"][2] == approx(within.loc["C(line):C(tester)", "sum_sq"])
    cross_ss = anova("Q('yield') ~ C(geno)", crosses.assign(geno=crosses.line * 10 + crosses.tester)).sum_sq.iloc[0]
    assert rows["Parents vs Crosses"][2] == approx(full.loc["C(geno)", "sum_sq"] - par_ss - cross_ss)
    # GCA of lines = line mean in crosses - grand mean of crosses
    gm = crosses["yield"].mean()
    for li, m in crosses.groupby("line")["yield"].mean().items():
        assert cell(res, "GCA effects of lines", f"L{int(li)}", "GCA effect") == approx(m - gm)


# ------------------------------------------------------------------ diallel
def _diallel_entries(method):
    d = load("grover.diallel")
    d["i"] = d.parent1.str[1:].astype(int)
    d["j"] = d.parent2.str[1:].astype(int)
    W = d.pivot_table(index=["i", "j"], columns="rep", values="yield")
    keep = [(i, j) for i, j in W.index
            if method == 1 or (method == 2 and i <= j) or (method == 3 and i != j) or (method == 4 and i < j)]
    return W, keep


def _proj_ss(y, X):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    f = X @ b
    return float(f @ f)


@pytest.mark.parametrize("method", [1, 2, 3, 4])
def test_diallel_griffing_matches_least_squares(analyze, method):
    W, keep = _diallel_entries(method)
    text = "\n".join(f"{i}\t{j}\t" + "\t".join(f"{v:g}" for v in W.loc[(i, j)]) for i, j in keep)
    res = analyze("diallel", data=text, p=6, method=method)
    # error MS from an independent RBD fit on the plot data
    long = W.loc[keep].stack().rename("y").reset_index()
    long["entry"] = long.i.astype(str) + "x" + long.j.astype(str)
    a = anova("y ~ C(rep) + C(entry)", long)
    me = a.loc["Residual", "mean_sq"] / 4
    assert cell(res, "ANOVA (RBD", "Error", "MSS") == approx(a.loc["Residual", "mean_sq"])
    # GCA / SCA / reciprocal SS = successive least-squares projections of the entry means
    y = np.array([W.loc[c].mean() for c in keep])
    one = np.ones((len(y), 1))
    G = np.zeros((len(y), 6))
    for n, (i, j) in enumerate(keep):
        G[n, i - 1] += 1
        G[n, j - 1] += 1
    pairs = sorted({tuple(sorted(c)) for c in keep})
    S = np.array([[float(tuple(sorted(c)) == pr) for pr in pairs] for c in keep])
    base = _proj_ss(y, one)
    gca = _proj_ss(y, np.hstack([one, G])) - base
    sca = _proj_ss(y, np.hstack([one, G, S])) - base - gca
    ca = {str(r[0]): r for r in table(res, "Combining ability ANOVA")["rows"]}
    assert ca["GCA"][2] == approx(gca, rel=1e-6)
    assert ca["SCA"][2] == approx(sca, rel=1e-6)
    assert ca["GCA"][4] == approx(gca / 5 / me)
    if method in (1, 3):
        assert ca["Reciprocal"][2] == approx(float(y @ y) - _proj_ss(y, np.hstack([one, G, S])), rel=1e-6)
    # textbook SE of GCA effects (Singh & Chaudhary 1985)
    p = 6
    k = {1: (p - 1) / (2 * p * p), 2: (p - 1) / (p * (p + 2)), 3: (p - 1) / (2 * p * (p - 2)), 4: (p - 1) / (p * (p - 2))}[method]
    assert cell(res, "Standard errors", "GCA effect", "SE") == approx(math.sqrt(k * me))


def test_diallel_rejects_incomplete_or_foreign_entries(client):
    W, keep = _diallel_entries(4)
    text = "\n".join(f"{i}\t{j}\t" + "\t".join(f"{v:g}" for v in W.loc[(i, j)]) for i, j in keep[:-1])
    r = client.post("/api/analyze/diallel", json={"fields": {"data": text, "p": "6", "method": "4"}})
    assert r.status_code == 400 and "Missing entries" in r.json()["detail"]
    r = client.post("/api/analyze/diallel", json={"fields": {"data": "1\t1\t5\t6\t7\t8\n" + text, "p": "6", "method": "4"}})
    assert r.status_code == 400 and "does not belong" in r.json()["detail"]
