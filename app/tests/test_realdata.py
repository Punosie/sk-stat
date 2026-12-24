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
from helpers import cell, groups, letters_consistent, load, table, tsv
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

approx = lambda v, rel=1e-8: pytest.approx(v, rel=rel, abs=1e-9)   # compared on UNROUNDED engine values (see analyze below)


@pytest.fixture(scope="session")
def analyze():
    """Run a module in-process and return the result with unrounded table values (rows and columns as the engine
    computed them, before display rounding and p-value/significance-mark processing)."""
    from modules import BY_ID

    def _call(mid, **fields):
        d = BY_ID[mid]["run"]({k: str(v) for k, v in fields.items()})
        out = []
        for s in d.sections:
            if s["type"] == "table":
                out.append({**{k: v for k, v in s.items() if k not in ("_raw", "_columns")},
                            "columns": s["_columns"], "rows": s["_raw"]})
            elif s["type"] != "data":
                out.append(s)
        return {"title": d.title, "sections": out}
    return _call


published = lambda v: pytest.approx(v, abs=5e-5)    # references printed with limited digits: 4 decimals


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
    assert float(cell(res, "Correlation coefficients", "yield", "heads")) == pytest.approx(mb[cols].corr().values[0, 3], rel=1e-9, abs=1e-12)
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
    a = anova("Q('yield') ~ C(Block) + C(Variety) * C(nitro)", oa)
    plain = analyze("factorial", data=tsv(rows), levels="3,4", names="V, N", design="rbd", method="lsd")
    assert all(g == {"—"} for g in groups(plain, "V x N (combination means)").values())          # V x N is not significant here
    # raising one cell by a constant leaves the error as it is and makes the interaction significant
    oa.loc[(oa.Variety == sorted(oa.Variety.unique())[0]) & (oa.nitro == oa.nitro.min()), "yield"] += 60
    rows[0] = [v + 60 for v in rows[0]]
    res = analyze("factorial", data=tsv(rows), levels="3,4", names="V, N", design="rbd", method="lsd")
    a2 = anova("Q('yield') ~ C(Block) + C(Variety) * C(nitro)", oa)
    assert a2.loc["Residual", "sum_sq"] == approx(a.loc["Residual", "sum_sq"]) and a2.iloc[2]["PR(>F)"] < 0.05
    a = a2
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
    assert cell(res, "ANOVA", "Main plot", "F cal.") == published((1786.36 / 2) / (6013.31 / 10))
    assert cell(res, "ANOVA", "Sub plot", "F cal.") == approx((20020.5 / 3) / (7968.75 / 45))
    # B within each A: letters agree with pairwise LSD on Error (b), r = 6
    assert all(g == {"—"} for g in groups(res, "Nitrogen within Variety1").values())       # Variety x Nitrogen: F < 1
    oa.loc[(oa.Variety == sorted(oa.Variety.unique())[0]) & (oa.nitro == oa.nitro.min()), "yield"] += 60     # now significant
    rows[0] = [v + 60 for v in rows[0]]
    res = analyze("split", data=tsv(rows), a=3, b=4, names="Variety, Nitrogen", method="lsd")
    assert cell(res, "ANOVA", "Error (b)", "SS") == pytest.approx(7968.75, abs=0.01)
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




# ---- split-split plot: Tukey simple effects (B within each A x C) ---------------------------------
SS_FORMULA = ("Q('yield') ~ C(rep) + C(nitro) + C(rep):C(nitro) + C(m) + C(nitro):C(m) + C(rep):C(nitro):C(m)"
              " + C(gen) + C(nitro):C(gen) + C(m):C(gen) + C(nitro):C(m):C(gen)")
SS_ERR = ("C(rep):C(nitro)", "C(rep):C(nitro):C(m)", "Residual")


def _ss_errors(a):
    """(Ea, Eb, Ec), (dfa, dfb, dfc) from a statsmodels type-I ANOVA of the split-split model."""
    return (tuple(float(a.loc[t, "mean_sq"]) for t in SS_ERR), tuple(float(a.loc[t, "df"]) for t in SS_ERR))


def _ss_gomez(shift=0.0):
    """shift: added to one cell. It leaves every error term as it is and can make N x M x V significant."""
    from opstat_engine import designs
    s, rows = _splitsplit_rows()
    first = (s.nitro == s.nitro.min()) & (s.m == 0) & (s.gen == s.gen.min())
    s.loc[first, "yield"] = s.loc[first, "yield"] + shift
    rows[0] = [v + shift for v in rows[0]]
    res = designs.split_split_plot(rows, 5, 3, 3, ("N", "M", "V"), "tukey")
    return s, rows, res, anova(SS_FORMULA, s)


def _ss_slice(res, label):
    """Unrounded rows of the Tukey letters table and the pairwise table of one slice."""
    letters = [s["_raw"] for s in res.sections if s["type"] == "table" and s["heading"].startswith(f"Tukey's HSD — {label} (")]
    pairs = res.raw_rows(f"Tukey pairwise comparisons — {label}")
    assert len(letters) == 1
    return letters[0], pairs


def test_split_split_tukey_b_within_a_x_c_gomez():
    plain = _ss_slice(_ss_gomez()[2], "M within each N x V")[0]
    assert {x[3] for x in plain} == {"—"}                                      # N x M x V is not significant here
    s, rows, res, a = _ss_gomez(shift=5)
    (Ea, Eb, Ec), (dfa, dfb, dfc) = _ss_errors(a)
    r, c = 3, 3
    tot = (c - 1) * Ec + Eb
    sed = math.sqrt(2 * tot / (r * c))
    nu = tot ** 2 / (((c - 1) * Ec) ** 2 / dfc + Eb ** 2 / dfb)
    qcrit = stats.studentized_range.ppf(0.95, 3, nu)
    hsd = qcrit * sed / math.sqrt(2)
    assert (dfa, dfb, dfc) == (8, 20, 60)
    # cell means from the long data, independent of the engine
    cm = s.groupby(["nitro", "m", "gen"])["yield"].mean()
    letters, pairs = _ss_slice(res, "M within each N x V")
    assert len(pairs) == 5 * 3 * 3            # 5 N x 3 V cells x C(3,2) pairs of M
    nitro = sorted(s.nitro.unique())
    gen = sorted(s.gen.unique())
    for outer, cmp_, d, se, q, p, sig in pairs:
        ni, vi = (int(x[1:]) - 1 for x in outer.split())
        j1, j2 = (int(x[1:]) - 1 for x in cmp_.split(" vs "))
        expect = cm[(nitro[ni], j1, gen[vi])] - cm[(nitro[ni], j2, gen[vi])]
        assert d == pytest.approx(expect, abs=5e-5)
        assert se == pytest.approx(sed, rel=1e-9)
        assert q == pytest.approx(abs(expect) / (sed / math.sqrt(2)), abs=5e-5)
        assert p == pytest.approx(stats.studentized_range.sf(q, 3, nu), abs=5e-5)
        assert (sig != "NS") == (p < 0.05) == (abs(expect) >= hsd)
    # letters: share a letter exactly when |d| < HSD
    for outer in {r_[0] for r_ in letters}:
        grp = {r_[1]: set(r_[3]) for r_ in letters if r_[0] == outer}
        mn = {r_[1]: r_[2] for r_ in letters if r_[0] == outer}
        reject = {(x, y): abs(mn[x] - mn[y]) >= hsd for x in mn for y in mn if x < y}
        assert not letters_consistent(grp, reject), outer
    note = [x["text"] for x in res.sections if x["type"] == "note" and x["text"].startswith("M within each N x V")][0]
    assert f"df = {nu:.4f}" in note and f"HSD = {hsd:.4f}" in note and f"SE(d) = {sed:.4f}" in note
    assert f"q(0.05; 3, df) = {qcrit:.4f}" in note


def _simulate_split_split(seed, a=5, b=3, c=3, r=3):
    rng = np.random.default_rng(seed)
    rep_e = rng.normal(0, 0.8, r)
    ra = rng.normal(0, 1.5, (r, a))
    rab = rng.normal(0, 1.0, (r, a, b))
    eff = rng.normal(0, 2.0, (a, b, c))
    recs = []
    for i in range(a):
        for j in range(b):
            for k in range(c):
                for l in range(r):
                    recs.append((f"R{l + 1}", f"A{i + 1}", f"B{j + 1}", f"C{k + 1}",
                                 20 + eff[i, j, k] + rep_e[l] + ra[l, i] + rab[l, i, j] + rng.normal(0, 0.7)))
    import pandas as pd
    return pd.DataFrame(recs, columns=["rep", "fa", "fb", "fc", "y"])


def test_split_split_tukey_se_matches_reml_mixed_model():
    """Balanced data with Ea > Eb > Ec: REML variance components equal the ANOVA estimators, so the
    SE(d) of B within A x C = sqrt(2(s2_RAB + s2_e)/r) must agree with the engine."""
    import warnings

    from opstat_engine import designs
    d = _simulate_split_split(seed=11)
    a = anova("y ~ C(rep) + C(fa) + C(rep):C(fa) + C(fb) + C(fa):C(fb) + C(rep):C(fa):C(fb) + C(fc) + C(fa):C(fc)"
              " + C(fb):C(fc) + C(fa):C(fb):C(fc)", d)
    Ea, Eb, Ec = (float(a.loc[t, "mean_sq"]) for t in ("C(rep):C(fa)", "C(rep):C(fa):C(fb)", "Residual"))
    assert Ea > Eb > Ec, (Ea, Eb, Ec)            # ANOVA components all positive: REML is interior
    c, r = 3, 3
    d["ra"] = d.rep + d.fa
    d["rab"] = d.rep + d.fa + d.fb
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        md = smf.mixedlm("y ~ C(rep) + C(fa)*C(fb)*C(fc)", d, groups="rep", re_formula="0",
                         vc_formula={"RA": "0 + C(ra)", "RAB": "0 + C(rab)"}).fit(reml=True)
    assert md.converged
    s2_ra, s2_rab = (float(v) for v in md.vcomp)     # vcomp is ordered by name: RA, RAB
    assert md.scale == pytest.approx(Ec, rel=1e-4)
    assert s2_rab == pytest.approx((Eb - Ec) / c, rel=1e-4)
    assert s2_ra == pytest.approx((Ea - Eb) / (3 * c), rel=1e-4)
    sed_reml = math.sqrt(2 * (s2_rab + md.scale) / r)
    mat = [d[(d.fa == f"A{i + 1}") & (d.fb == f"B{j + 1}") & (d.fc == f"C{k + 1}")].sort_values("rep").y.tolist()
           for i in range(5) for j in range(3) for k in range(3)]
    res = designs.split_split_plot(mat, 5, 3, 3, ("A", "B", "C"), "tukey")
    _, pairs = _ss_slice(res, "B within each A x C")
    assert all(p_[3] == pytest.approx(sed_reml, rel=1e-4) for p_ in pairs)
    assert pairs[0][3] == pytest.approx(math.sqrt(2 * ((c - 1) * Ec + Eb) / (r * c)), rel=1e-9)


def test_split_split_gomez_reml_boundary():
    """Gomez data have Eb < Ec, i.e. a negative ANOVA estimate of the sub-plot variance component.
    REML then sits on the boundary (s2_RAB = 0, error = pooled (SSb + SSc)/(dfb + dfc)); this is why the
    positive-components comparison above uses simulated data."""
    import warnings
    s, _, _, a = _ss_gomez()
    (Ea, Eb, Ec), (dfa, dfb, dfc) = _ss_errors(a)
    assert Eb < Ec
    s["rep"] = s["rep"].astype(str)
    s["ra"] = s.rep + s.nitro.astype(str)
    s["rab"] = s.ra + s.m.astype(str)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        md = smf.mixedlm("Q('yield') ~ C(rep) + C(nitro)*C(m)*C(gen)", s, groups="rep", re_formula="0",
                         vc_formula={"RA": "0 + C(ra)", "RAB": "0 + C(rab)"}).fit(reml=True, method="powell")
    assert md.converged
    assert float(md.vcomp[1]) == pytest.approx(0, abs=1e-6)
    assert md.scale == pytest.approx((Eb * dfb + Ec * dfc) / (dfb + dfc), rel=1e-3)


def test_split_split_tukey_sed_equals_se_table_row():
    _, _, res, _ = _ss_gomez()
    _, pairs = _ss_slice(res, "M within each N x V")
    se_row = [x for x in res.raw_rows("SE and C.D.") if x[0] == "M at same N x V"][0]
    assert all(p_[3] == pytest.approx(se_row[2], rel=1e-9) for p_ in pairs)


def test_split_split_slice_single_error_reduces_to_compare_means():
    from opstat_engine import designs
    from opstat_engine.common import Result
    from opstat_engine.compare import compare_means, srange_ppf
    rng = np.random.default_rng(5)
    means = [list(rng.normal(10, 1.2, 5)) for _ in range(4)]
    E, df, D = 0.83, 37, 6
    names = [f"L{i + 1}" for i in range(5)]
    res = Result("t")
    assert designs._slice_comparison(res, "tukey", "X within each O", "O", [f"O{o + 1}" for o in range(4)], "X", names,
                                     means, [(1, E, df)], D, "e")
    assert designs._satterthwaite_df([(1, E, df)]) == df
    letters, pairs = _ss_slice(res, "X within each O")
    hsd = srange_ppf(0.95, 5, float(df)) * math.sqrt(E / D)
    for o in range(4):
        rows, _ = compare_means(names, means[o], E, df, D, "tukey")
        mine = [(x[1], x[2], x[3]) for x in letters if x[0] == f"O{o + 1}"]
        assert mine == [tuple(x) for x in rows]
    note = [x["text"] for x in res.sections if x["type"] == "note"][0]
    assert f"HSD = {hsd:.4f}" in note
    sig = {(p_[0], p_[1]): p_[6] != "NS" for p_ in pairs}
    for o in range(4):
        for i in range(5):
            for j in range(i + 1, 5):
                assert sig[(f"O{o + 1}", f"L{i + 1} vs L{j + 1}")] == (abs(means[o][i] - means[o][j]) >= hsd)


def test_split_split_simple_all_slices_and_lsd_cd():
    from opstat_engine import designs
    s, rows = _splitsplit_rows()
    res = designs.split_split_plot(rows, 5, 3, 3, ("N", "M", "V"), "tukey", simple="all")
    for lab in ["N within each M x V", "N within each M", "N within each V", "M within each V", "M within each N x V",
                "M within each N", "V within each N", "V within each M"]:
        letters, pairs = _ss_slice(res, lab)
        assert letters and pairs, lab
    res0 = designs.split_split_plot(rows, 5, 3, 3, ("N", "M", "V"), "tukey", simple="none")
    assert not any("M within each N x V" in x["heading"] for x in res0.sections if x["type"] == "table")
    resd = designs.split_split_plot(rows, 5, 3, 3, ("N", "M", "V"), "tukey")     # default = "bac"
    assert any("M within each N x V" in x["heading"] for x in resd.sections if x["type"] == "table")
    assert not any(x["heading"].startswith(("Tukey's HSD — N within", "Tukey's HSD — V within N"))
                   for x in resd.sections if x["type"] == "table")
    # LSD: C.D. equals the weighted-t C.D. of the SE table
    rows[0] = [v + 5 for v in rows[0]]            # one cell raised: N x M x V significant, errors unchanged
    lsd = designs.split_split_plot(rows, 5, 3, 3, ("N", "M", "V"), "lsd")
    cd = [x for x in lsd.raw_rows("SE and C.D.") if x[0] == "M at same N x V"][0][3]
    tbl = [x for x in lsd.sections if x["type"] == "table" and x["heading"].startswith("LSD — M within each N x V")]
    assert len(tbl) == 1 and f"C.D. = {cd:.4f}" in tbl[0]["heading"]
    for o in {x[0] for x in tbl[0]["_raw"]}:
        mn = {x[1]: x[2] for x in tbl[0]["_raw"] if x[0] == o}
        grp = {x[1]: set(x[3]) for x in tbl[0]["_raw"] if x[0] == o}
        reject = {(x, y): abs(mn[x] - mn[y]) >= cd for x in mn for y in mn if x < y}
        assert not letters_consistent(grp, reject), o
    # DMRT: only single-error slices, plus one note
    dm = designs.split_split_plot(rows, 5, 3, 3, ("N", "M", "V"), "dmrt", simple="all")
    assert any(x["type"] == "note" and "Duncan" in x["text"] for x in dm.sections)
    assert not any("M within each N x V" in x["heading"] for x in dm.sections if x["type"] == "table")
    assert any("M within each N (Error b)" in x["heading"] for x in dm.sections if x["type"] == "table")


def test_split_split_api_default_includes_tukey_simple_effects(analyze):
    s, rows = _splitsplit_rows()
    res = analyze("splitsplit", data=tsv(rows), a=5, b=3, c=3, names="N, M, V", method="tukey")
    t = table(res, "Tukey pairwise comparisons — M within each N x V")
    assert t["columns"] == ["N x V", "Comparison", "Mean diff.", "SE(d)", "q", "Adjusted p", "Sig."]   # raw table; the page folds Sig. into p
    assert len(t["rows"]) == 45
    table(res, "Tukey's HSD — M within each N x V (Errors b + c, Satterthwaite df = 79.2881)")
    res = analyze("splitsplit", data=tsv(rows), a=5, b=3, c=3, names="N, M, V", method="tukey", simple="none")
    with pytest.raises(KeyError):
        table(res, "within each N x V (Errors")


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
    rows = table(res, "DMRT critical ranges")["rows"]
    ranges = [float(r[1]) for r in rows]
    for r in rows:        # Duncan: r_p = q(0.95^(p-1); p, df) * sqrt(MSE/r), q = studentized-range quantile (scipy)
        p = int(r[0])
        assert float(r[1]) / math.sqrt(mse / 3) == pytest.approx(stats.studentized_range.ppf(0.95 ** (p - 1), p, dfe), abs=5e-5)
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


# ---- several characters pasted as grid blocks (one block per character, blank line between) -------------------
def _block(name, rows):
    return name + "\n" + tsv(rows)


def test_split_split_two_characters_gomez(analyze):
    """Gomez & Gomez rice yield (t/ha) and its log, pasted as two blocks: each character's ANOVA, C.V. and C.D.
    match an independent statsmodels fit of that character alone."""
    s, rows = _splitsplit_rows()
    s["logy"] = np.log(s["yield"]).round(4)          # as pasted from a sheet
    log_rows = [g.sort_values("rep")["logy"].tolist() for _, g in s.groupby(["nitro", "m", "gen"])]
    data = _block("Grain yield", rows) + "\n\n" + _block("Log yield", log_rows)
    res = analyze("splitsplit", data=data, a=5, b=3, c=3, names="N, M, V", method="lsd")
    assert res["title"].endswith("2 characters")
    terms = [("Replications", "C(rep)"), ("Main plot", "C(nitro)"), ("Error (a)", "C(rep):C(nitro)"),
             ("Sub plot", "C(m)"), ("N x M", "C(nitro):C(m)"), ("Error (b)", "C(rep):C(nitro):C(m)"),
             ("Sub-sub", "C(gen)"), ("N x V", "C(nitro):C(gen)"), ("M x V", "C(m):C(gen)"),
             ("N x M x V", "C(nitro):C(m):C(gen)"), ("Error (c)", "Residual")]
    for name, y in (("Grain yield", "yield"), ("Log yield", "logy")):
        a = anova(SS_FORMULA.replace("Q('yield')", f"Q('{y}')"), s)
        for lab, term in terms:
            assert cell(res, f"{name}: ANOVA", lab, "SS") == approx(a.loc[term, "sum_sq"], rel=1e-9), (name, lab)
            assert cell(res, f"{name}: ANOVA", lab, "df") == a.loc[term, "df"], (name, lab)
        ec, dfc = a.loc["Residual", "mean_sq"], a.loc["Residual", "df"]
        assert cell(res, f"{name}: ANOVA", "Sub-sub", "F cal.") == approx(a.loc["C(gen)", "mean_sq"] / ec)
        assert cell(res, f"{name}: SE and C.D.", "V at same N x M", "C.D. (5%)") == \
            approx(stats.t.ppf(0.975, dfc) * math.sqrt(2 * ec / 3))
        gm = table(res, f"{name}: General")["rows"][0][0]
        assert gm == approx(s[y].mean())
        assert table(res, f"{name}: General")["rows"][0][3] == approx(100 * math.sqrt(ec) / s[y].mean())


def test_split_plot_two_characters_yates_oats(analyze):
    """Yates (1935) oats yield (published SS) and its square root, pasted as two blocks."""
    oa = load("Oats").sort_values(["Variety", "nitro", "Block"])
    oa["sqrty"] = np.sqrt(oa["yield"]).round(4)
    rows = lambda col: [g.sort_values("Block")[col].tolist() for _, g in oa.groupby(["Variety", "nitro"])]
    data = _block("Yield", rows("yield")) + "\n\n" + _block("Root yield", rows("sqrty"))
    res = analyze("split", data=data, a=3, b=4, names="Variety, Nitrogen", method="lsd")
    for src, ss in OATS_PUBLISHED.items():
        assert cell(res, "Yield: ANOVA", src, "SS") == pytest.approx(ss, abs=0.01)
    a = anova("sqrty ~ C(Block) + C(Variety) + C(Block):C(Variety) + C(nitro) + C(Variety):C(nitro)", oa)
    for lab, term in [("Replications", "C(Block)"), ("Main plot", "C(Variety)"), ("Error (a)", "C(Block):C(Variety)"),
                      ("Sub plot", "C(nitro)"), ("Variety x", "C(Variety):C(nitro)"), ("Error (b)", "Residual")]:
        assert cell(res, "Root yield: ANOVA", lab, "SS") == approx(a.loc[term, "sum_sq"], rel=1e-9), lab


def test_latin_square_two_characters_orchard_sprays(analyze):
    """OrchardSprays decrease and its log (as pasted, 4 dp) in one go; one shared treatment-letter grid."""
    o = load("OrchardSprays")
    o["logd"] = np.log(o["decrease"]).round(4)
    trt = o.pivot(index="rowpos", columns="colpos", values="treatment").values
    grid = lambda c: tsv(o.pivot(index="rowpos", columns="colpos", values=c).values)
    res = analyze("lsd", data="Decrease\n" + grid("decrease") + "\n\nLog decrease\n"
                  + grid("logd"), trt=tsv(trt), method="lsd")
    assert res["title"].endswith("2 characters")
    for name, y in (("Decrease", "decrease"), ("Log decrease", "logd")):
        a = anova(f"{y} ~ C(rowpos) + C(colpos) + C(treatment)", o)
        for lab, k in (("Rows", 0), ("Columns", 1), ("Treat", 2), ("Error", 3)):
            assert cell(res, f"{name}: ANOVA", lab, "SS") == approx(a.sum_sq.iloc[k], rel=1e-9), (name, lab)
        assert cell(res, f"{name}: ANOVA", "Error", "MSS") == approx(a.mean_sq.iloc[3], rel=1e-9)


def test_line_x_tester_two_characters_agricolae(analyze):
    """agricolae LxT yield and its square root (4 dp): crosses and parents boxes each with one block per character."""
    d, crosses, lines, testers = _lxt_frames()
    for f in (d, crosses, lines, testers):
        f["sq"] = np.sqrt(f["yield"]).round(4)
    C = lambda c: tsv([g[c].tolist() for _, g in crosses.groupby(["line", "tester"])])
    P = lambda c: tsv([g[c].tolist() for _, g in lines.groupby("line")] + [g[c].tolist() for _, g in testers.groupby("tester")])
    res = analyze("lxt", data=f"Yield\n{C('yield')}\n\nRoot yield\n{C('sq')}",
                  parents=f"Yield\n{P('yield')}\n\nRoot yield\n{P('sq')}", l=5, t=3)
    d = d.assign(geno=d.line.fillna(0).astype(int).astype(str) + "x" + d.tester.fillna(0).astype(int).astype(str))
    for name, y in (("Yield", "yield"), ("Root yield", "sq")):
        full = anova(f"Q('{y}') ~ C(replication) + C(geno)", d)
        within = anova(f"Q('{y}') ~ C(replication) + C(line) * C(tester)", crosses)
        rows = {str(r[0]).strip(): r for r in table(res, f"{name}: ANOVA")["rows"]}
        assert rows["Genotypes"][2] == approx(full.loc["C(geno)", "sum_sq"], rel=1e-9), name
        assert rows["Error"][2] == approx(full.loc["Residual", "sum_sq"], rel=1e-9), name
        assert rows["Lines"][2] == approx(within.loc["C(line)", "sum_sq"], rel=1e-9), name
        assert rows["Testers"][2] == approx(within.loc["C(tester)", "sum_sq"], rel=1e-9), name
        assert rows["Lines x Testers"][2] == approx(within.loc["C(line):C(tester)", "sum_sq"], rel=1e-9), name
        gm = crosses[y].mean()
        for li, m in crosses.groupby("line")[y].mean().items():
            assert cell(res, f"{name}: GCA effects of lines", f"L{int(li)}", "GCA effect") == approx(m - gm)


def test_diallel_two_characters_grover(analyze):
    """Grover diallel yield and its log (4 dp), Griffing method 2: GCA and SCA SS by least squares per character."""
    W, keep = _diallel_entries(2)
    L = np.log(W).round(4)
    text = lambda M: "\n".join(f"{i}\t{j}\t" + "\t".join(f"{v:g}" for v in M.loc[(i, j)]) for i, j in keep)
    res = analyze("diallel", data=f"Yield\n{text(W)}\n\nLog yield\n{text(L)}", p=6, method=2)
    one = np.ones((len(keep), 1))
    G = np.zeros((len(keep), 6))
    for n, (i, j) in enumerate(keep):
        G[n, i - 1] += 1
        G[n, j - 1] += 1
    for name, M in (("Yield", W), ("Log yield", L)):
        y = np.array([M.loc[c].mean() for c in keep])
        gca = _proj_ss(y, np.hstack([one, G])) - _proj_ss(y, one)
        long = M.loc[keep].stack().rename("y").reset_index()
        long["entry"] = long.i.astype(str) + "x" + long.j.astype(str)
        a = anova("y ~ C(rep) + C(entry)", long)
        assert cell(res, f"{name}: ANOVA (RBD", "Error", "MSS") == approx(a.loc["Residual", "mean_sq"], rel=1e-9)
        ca = {str(r[0]): r for r in table(res, f"{name}: Combining ability ANOVA")["rows"]}
        assert ca["GCA"][2] == approx(gca, rel=1e-6), name


def test_augmented_two_characters_kling(analyze):
    """Kling augmented design: thousand-seed weight and its log (4 dp) as two value columns, headings naming them."""
    k = load("kling.augmented")
    k["logtsw"] = np.log(k["tsw"]).round(4)
    text = "Block\tEntry\tTSW\tLog TSW\n" + "\n".join(f"{b}\t{g}\t{v:g}\t{w:g}" for b, g, v, w in
                                                      zip(k.block, k.gen, k.tsw, k.logtsw))
    res = analyze("augmented", data=text)
    assert res["title"].endswith("2 characters")
    from modules import BY_ID
    raw = BY_ID["augmented"]["run"]({"data": text})
    for name, y in (("TSW", "tsw"), ("Log TSW", "logtsw")):
        a = anova(f"{y} ~ C(block) + C(gen)", k)
        ss = raw.raw(f"{name}:ss")
        assert ss["blk"] == approx(a.loc["C(block)", "sum_sq"], rel=1e-9), name
        assert ss["ent_adj"] == approx(a.loc["C(gen)", "sum_sq"], rel=1e-9), name
