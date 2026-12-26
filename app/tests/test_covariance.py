"""ANCOVA and repeated measures against independent references: statsmodels OLS and AnovaRM, and the reference output that
R ships for mauchly.test and anova.mlm (tests/Examples/stats-Ex.Rout.save in the R sources; examples ?SSD, ?mauchly.test and
?anova.mlm; data: Maxwell and Delaney, p. 497)."""
import itertools
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf
from helpers import table
from modules import BY_ID
from opstat_engine import covariance as cov
from scipy import stats
from statsmodels.stats.anova import AnovaRM, anova_lm

TOL = dict(abs=5e-5, rel=1e-7)
RNG = np.random.default_rng(412)


def close(v):
    return pytest.approx(v, **TOL)


# ------------------------------------------------------------------ ANCOVA
def cov_data(reps, slope=0.6, effect=1.0):
    rows = []
    for i, r in enumerate(reps):
        for j in range(r):
            x = round(40 + RNG.normal(0, 4), 1)
            rows.append((f"T{i + 1}", f"R{j + 1}", x, round(10 + effect * i + slope * x + 0.5 * j + RNG.normal(0, 1), 2)))
    return pd.DataFrame(rows, columns=["T", "R", "x", "y"])


def plots(d, **kw):
    return cov.read_plots("\n".join("\t".join(map(str, r)) for r in d.itertuples(index=False)), "ANCOVA", 2, **kw)


CASES = {"rbd": cov_data((4, 4, 4, 4, 4)), "crd": cov_data((5, 5, 5)), "crd-unequal": cov_data((6, 4, 5, 3))}


@pytest.mark.parametrize("name", CASES)
def test_ancova_matches_ols(name):
    d, design = CASES[name].copy(), name[:3]
    block = " + C(R)" if design == "rbd" else ""
    fit = smf.ols(f"y ~ C(T) + x{block}", d).fit()
    ref = anova_lm(fit, typ=2)
    res = cov.ancova(plots(d), design)
    a = {r[0]: r for r in res.raw_rows("Analysis of covariance")}
    for mine, theirs in [("Treatments (adjusted)", "C(T)"), ("Regression on X", "x")] + ([("Replications (adjusted)", "C(R)")] if block else []):
        assert a[mine][1:3] == [ref.loc[theirs, "df"], close(ref.loc[theirs, "sum_sq"])]
        assert a[mine][4:6] == [close(ref.loc[theirs, "F"]), close(ref.loc[theirs, "PR(>F)"])]
    assert a["Error"][1:4] == [fit.df_resid, close(fit.ssr), close(fit.mse_resid)]
    assert res.raw_rows("Regression coefficient")[0][1:] == [close(v["x"]) for v in (fit.params, fit.bse, fit.tvalues, fit.pvalues)]

    # equal slopes: extra SS of the treatment x covariate interaction
    sl = anova_lm(fit, smf.ols(f"y ~ C(T) * x{block}", d).fit()).iloc[1]
    s = res.raw_rows("Test for equal slopes")
    assert s[0][1:3] == [sl["df_diff"], close(sl["ss_diff"])] and s[0][4:6] == [close(sl["F"]), close(sl["Pr(>F)"])]
    assert s[1][1:3] == [sl["df_resid"], close(sl["ssr"])]

    # adjusted means: the model's estimates at the overall mean of x, averaged over the replications
    names, ts = list(fit.params.index), sorted(d["T"].unique())

    def at(t):
        v = np.zeros(len(names))
        v[names.index("Intercept")], v[names.index("x")] = 1, d["x"].mean()
        if t != ts[0]:
            v[names.index(f"C(T)[T.{t}]")] = 1
        for k, n in enumerate(names):
            if n.startswith("C(R)"):
                v[k] = 1 / d["R"].nunique()
        return v
    for r, t in zip(res.raw_rows("Adjusted means"), ts):
        e = fit.t_test(at(t))
        assert r[:2] == [t, (d["T"] == t).sum()] and r[4:6] == [close(e.effect[0]), close(e.sd[0, 0])]
        assert r[2:4] == [close(d.loc[d["T"] == t, c].mean()) for c in "xy"]
    var, q5, q1 = [], *(stats.t.ppf(q, fit.df_resid) for q in (0.975, 0.995))
    for r, (i, j) in zip(res.raw_rows("each pair"), itertools.combinations(ts, 2)):
        e = fit.t_test(at(i) - at(j))
        assert r[0] == f"{i} vs {j}"
        assert [float(v) for v in r[1:]] == [close(e.effect[0]), close(e.sd[0, 0]), close(q5 * e.sd[0, 0]), close(q1 * e.sd[0, 0]), close(e.pvalue)]
        var.append(e.sd[0, 0] ** 2)
    sed = math.sqrt(np.mean(var))
    assert [float(v) for v in res.raw_rows("(average)")[0][1:4]] == [close(sed), close(q5 * sed), close(q1 * sed)]

    # sums of squares and products, and the test of the covariate itself
    x = anova_lm(smf.ols(f"x ~ C(T){block}", d).fit(), typ=2)
    assert res.raw_rows("differ in X")[0][3:] == [close(x.loc["C(T)", "F"]), close(x.loc["C(T)", "PR(>F)"])]
    ssp = {r[0]: r for r in res.raw_rows("Sums of squares and products")}
    rx, ry = (smf.ols(f"{v} ~ C(T){block}", d).fit().resid for v in "xy")
    assert ssp["Error"][2:] == [close(rx @ rx), close(rx @ ry), close(ry @ ry)]
    dev = d[["x", "y"]] - d[["x", "y"]].mean()
    assert ssp["Total"][2:] == [close(dev.x @ dev.x), close(dev.x @ dev.y), close(dev.y @ dev.y)]
    assert sum(ssp[k][3] for k in ssp if k != "Total") == pytest.approx(ssp["Total"][3], abs=1e-9)


@pytest.mark.parametrize("dx,dy", [(1e6, 0), (0, 1e6), (1e6, 1e6)])
@pytest.mark.parametrize("name", ["rbd", "crd-unequal"])
def test_ancova_ignores_a_constant(name, dx, dy):
    d = CASES[name]
    moved = d.assign(x=d.x + dx, y=d.y + dy)
    a, b = cov.ancova(plots(d), name[:3]), cov.ancova(plots(moved), name[:3])
    for h, cols in (("Analysis of covariance", (2, 4, 5)), ("equal slopes", (2, 4, 5)), ("Regression coefficient", (1, 2, 3, 4)), ("each pair", (1, 2, 3, 5)),
                    ("Sums of squares", (2, 3, 4))):
        for r, s in zip(a.raw_rows(h), b.raw_rows(h)):
            assert [float(s[j]) for j in cols if s[j] is not None] == pytest.approx([float(r[j]) for j in cols if r[j] is not None], abs=5e-6, rel=1e-6)


def test_ancova_ns_and_no_letters():
    d = CASES["crd"].copy()
    d["y"] = 0.5 * d["x"] + np.tile([0.4, -0.3, 0.1, -0.5, 0.3], 3)
    out = cov.ancova(plots(d), "crd").to_dict()
    assert table(out, "(average)")["rows"][0][2:4] == ["NS", "NS"]
    assert {r[-1] for r in table(out, "Adjusted means")["rows"]} == {"—"}


def ancova(data, design="crd"):
    return BY_ID["ancova"]["run"]({"data": data, "design": design})


@pytest.mark.parametrize("data,design,message", [
    ("T1\tR1\t5\t4\nT1\tR2\t5\t5\nT1\tR3\t5\t7\nT2\tR1\t5\t4\nT2\tR2\t5\t7\nT2\tR3\t5\t9", "crd", "same value on every plot"),
    ("T1\tR1\t5\t4\nT1\tR2\t5\t5\nT1\tR3\t5\t7\nT2\tR1\t6\t4\nT2\tR2\t6\t7\nT2\tR3\t6\t9", "crd", "does not vary among the plots of a treatment"),
    ("T1\tR1\t5\t4\nT2\tR1\t6\t5\nT3\tR1\t7\t5", "crd", "only one replication"),
    ("T1\tR1\t5\t4\nT1\tR2\t\t5\nT2\tR1\t6\t5\nT2\tR2\t7\t5", "crd", r"Row 2 \(T1, replication R2\) has no value in column 3"),
    ("T1\tR1\t5\t4\nT1\tR2\t6\t5\nT2\tR1\t6\t5\nT2\tR3\t7\t5", "rbd", "No row was found for T1 in replication R3"),
    ("T1\tR1\t5\t4\nT1\tR1\t6\t5\nT2\tR1\t6\t5\nT2\tR3\t7\t5", "crd", "occurs twice"),
    ("T1\tR1\t5\t4\t8\nT1\tR2\t6\t5\t8", "crd", "The data has 5 columns"),
    ("T1\tR1\t5\t4\nT1\tR2\t6\tx\nT2\tR1\t6\t5", "crd", "'x' is not a number"),
])
def test_ancova_input_errors(data, design, message):
    with pytest.raises(ValueError, match=message):
        ancova(data, design)


def test_crd_without_a_replication_column():
    d = CASES["crd"]
    short = "Treatment\tStand\tYield\n" + "\n".join(f"{r.T if i % 5 == 0 else ''}\t{r.x}\t{r.y}" for i, r in enumerate(d.itertuples()))
    assert ancova(short).raw_rows("Adjusted means") == cov.ancova(plots(d), "crd").raw_rows("Adjusted means")


# ------------------------------------------------------------------ repeated measures
REACT = np.array([[420, 420, 480, 480, 600, 780], [420, 480, 480, 360, 480, 600], [480, 480, 540, 660, 780, 780],
                  [420, 540, 540, 480, 780, 900], [540, 660, 540, 480, 660, 720], [360, 420, 360, 360, 480, 540],
                  [480, 480, 600, 540, 720, 840], [480, 600, 660, 540, 720, 900], [540, 600, 540, 480, 720, 780],
                  [480, 420, 540, 540, 660, 780]], float)


def wide(Y, trt, rep):
    q = Y.shape[1]
    return cov.read_plots("Treatment\tPlot\t" + "\t".join(f"{30 * (j + 1)}" for j in range(q)) + "\n"
                        + "\n".join(f"{t}\t{r}\t" + "\t".join(map(repr, map(float, y))) for t, r, y in zip(trt, rep, Y)), "Repeated measures")


def test_reaction_times_match_r():
    # R: anova(mlmfit2, X = ~1, test = "Spherical") with f <- factor(rep(1:2, 5)):
    #   Greenhouse-Geisser epsilon: 0.4691   Huynh-Feldt epsilon: 0.6758
    #   (Intercept) F 34.9615 on 5, 40 df;  f  F 0.2743, Pr(>F) 0.92452, G-G Pr 0.79608, H-F Pr 0.86456
    res = cov.repeated_measures(wide(REACT, ["f1", "f2"] * 5, [i // 2 for i in range(10)]))
    w = {r[0]: r for r in res.raw_rows("Within plots")}
    assert w["Time"][1] == 5 and w["Error (b)"][1] == 40
    assert w["Time"][4] == pytest.approx(34.9615, abs=5e-5)
    assert w["Treatments x Time"][4] == pytest.approx(0.2743, abs=5e-5)
    assert res.raw_rows("Sphericity corrections")[0][1:] == [pytest.approx(0.4691, abs=5e-5), pytest.approx(0.6758, abs=5e-5)]
    assert res.raw_rows("Corrected p values")[1][2:] == [pytest.approx(v, abs=5e-6) for v in (0.92452, 0.79608, 0.86456)]


def one_group(Y):
    H = np.linalg.qr(np.column_stack([np.ones(Y.shape[1]), np.eye(Y.shape[1])[:, 1:]]))[0][:, 1:]
    R = (Y - Y.mean(axis=0)) @ H
    return cov.sphericity(R.T @ R, len(Y) - 1)


def test_mauchly_and_epsilons_match_r_for_one_group():
    # R: mauchly.test(mlmfit, X = ~1): W = 0.031084, p-value = 0.04765
    # R: anova(mlmfit, mlmfit0, X = ~1, test = "Spherical"): G-G epsilon 0.4855, H-F epsilon 0.6778
    s = one_group(REACT)
    assert s["W"] == pytest.approx(0.031084, abs=5e-7) and s["p"] == pytest.approx(0.04765, abs=5e-6)
    assert s["gg"] == pytest.approx(0.4855, abs=5e-5) and s["hf"] == pytest.approx(0.6778, abs=5e-5)
    # the two main-effect contrasts of deg: X = ~noise -> W = 0.96011, p = 0.8497, G-G 0.9616, H-F 1.2176 (used as 1)
    s = one_group((REACT[:, :3] + REACT[:, 3:]) / math.sqrt(2))
    assert s["W"] == pytest.approx(0.96011, abs=5e-6) and s["p"] == pytest.approx(0.8497, abs=5e-5)
    assert s["gg"] == pytest.approx(0.9616, abs=5e-5) and s["hf"] == 1
    # the interaction: X = ~deg + noise -> W = 0.89378, p = 0.6381, G-G 0.904
    s = one_group((REACT[:, :3] - REACT[:, 3:]) / math.sqrt(2))
    assert s["W"] == pytest.approx(0.89378, abs=5e-6) and s["p"] == pytest.approx(0.6381, abs=5e-5)
    assert s["gg"] == pytest.approx(0.904, abs=5e-5) and s["hf"] == 1


def simulate(reps, q=4, effect=1.5):
    rows, trt, rep = [], [], []
    walk = np.tril(np.ones((q, q)))
    for i, r in enumerate(reps):
        for j in range(r):
            rows.append((50 + effect * i * np.arange(q) / q + 8 * np.arange(q) + 0.8 * j + RNG.normal(0, 1) + walk @ RNG.normal(0, 1, q)).round(2))
            trt.append(f"T{i + 1}")
            rep.append(f"R{j + 1}")
    return np.array(rows), trt, rep


RM = {"crd": simulate((5, 5, 5)), "rbd": simulate((5, 5, 5, 5)), "crd-unequal": simulate((6, 4, 5), effect=0.8)}


@pytest.mark.parametrize("name", RM)
def test_repeated_measures_match_ols(name):
    Y, trt, rep = RM[name]
    q, k, design = Y.shape[1], Y.shape[1] - 1, name[:3]
    res = cov.repeated_measures(wide(Y, trt, rep), design)
    a = {r[0]: r for h in ("Between plots", "Within plots") for r in res.raw_rows(h)}
    d = pd.DataFrame({"T": trt, "R": rep, "m": Y.mean(axis=1)})
    block = " + C(R)" if design == "rbd" else ""
    fit = smf.ols(f"m ~ C(T){block}", d).fit()                            # between plots: ANOVA of the plot means
    ref = anova_lm(fit, typ=2)
    for mine, theirs in [("Treatments", "C(T)")] + ([("Replications", "C(R)")] if block else []):
        assert a[mine][1:3] == [ref.loc[theirs, "df"], close(q * ref.loc[theirs, "sum_sq"])]
        assert a[mine][4:6] == [close(ref.loc[theirs, "F"]), close(ref.loc[theirs, "PR(>F)"])]
    assert a["Error (a)"][1:3] == [fit.df_resid, close(q * fit.ssr)]

    # within plots: one OLS per orthonormal contrast among the times (from a QR, not the engine's Helmert contrasts)
    H = np.linalg.qr(np.vander(np.arange(q), q, increasing=True).astype(float))[0][:, 1:]
    ss, resid = {"Time": 0.0, "Treatments x Time": 0.0, "Replications x Time": 0.0}, []
    for j in range(k):
        d["z"] = Y @ H[:, j]
        f = smf.ols("z ~ C(T, Sum)" + (" + C(R, Sum)" if block else ""), d).fit()
        t3 = anova_lm(f, typ=3)["sum_sq"]
        ss["Time"] += t3["Intercept"]
        ss["Treatments x Time"] += t3["C(T, Sum)"]
        ss["Replications x Time"] += t3["C(R, Sum)"] if block else 0
        resid.append(f.resid)
    R = np.array(resid)
    S, dfe = R @ R.T, fit.df_resid
    msb = np.trace(S) / (dfe * k)
    assert a["Error (b)"][1:4] == [dfe * k, close(np.trace(S)), close(msb)]
    lam = np.linalg.eigvalsh(S)
    gg = lam.sum() ** 2 / (k * (lam ** 2).sum())
    hf = min(1, ((dfe + 1) * k * gg - 2) / (k * (dfe - k * gg)))
    assert res.raw_rows("Sphericity corrections")[0][1:] == [close(gg), close(hf)]
    W = np.prod(lam) / lam.mean() ** k
    assert res.raw_rows("Mauchly")[0][0] == close(W)
    corrected = {r[0]: r for r in res.raw_rows("Corrected p")}
    for src, v in ss.items():
        if src in a:
            F = v / a[src][1] / msb
            assert a[src][2] == close(v) and a[src][4:6] == [close(F), close(stats.f.sf(F, a[src][1], dfe * k))]
            if src in corrected:
                assert corrected[src][3:] == [close(stats.f.sf(F, a[src][1] * e, dfe * k * e)) for e in (gg, hf)]


def test_one_treatment_part_matches_anovarm():
    """Error (b) and Time pooled over groups: for each group alone they are AnovaRM's one-way within-subject table."""
    Y, trt, _ = RM["crd-unequal"]
    pooled = 0.0
    for t in ("T1", "T2", "T3"):
        y = Y[[x == t for x in trt]]
        long = pd.DataFrame([(i, j, v) for i, row in enumerate(y) for j, v in enumerate(row)], columns=["s", "time", "y"])
        F, _, df2, _ = AnovaRM(long, "y", "s", within=["time"]).fit().anova_table.iloc[0]
        ms_time = len(y) * y.mean(axis=0).var(ddof=1)
        pooled += ms_time / F * df2
    assert {r[0]: r for r in cov.repeated_measures(wide(*RM["crd-unequal"])).raw_rows("Within plots")}["Error (b)"][2] == close(pooled)


def test_repeated_measures_se_and_cd():
    """SE(d) from the residual covariance matrix of the times, which does not use errors (a) and (b)."""
    for name in ("crd", "rbd"):
        Y, trt, rep = RM[name]
        r, t, q = 5, len(set(trt)), Y.shape[1]
        d = pd.DataFrame({"T": trt, "R": rep})
        E = []
        for j in range(q):
            f = smf.ols("y ~ C(T)" + (" + C(R)" if name == "rbd" else ""), d.assign(y=Y[:, j])).fit()
            E.append(f.resid)
        dfe = f.df_resid
        V = np.array(E) @ np.array(E).T / dfe
        pair = np.mean([V[i, i] + V[j, j] - 2 * V[i, j] for i, j in itertools.combinations(range(q), 2)])   # mean variance of a time difference
        rows = {x[0]: x for x in cov.repeated_measures(wide(Y, trt, rep), name).raw_rows("SE and C.D.")}
        sed = {"Treatments": 2 * V.sum() / q ** 2 / r, "Time": pair / (r * t), "Times within one treatment": pair / r,
               "Treatments at one time": 2 * np.trace(V) / q / r}
        ea, eb = V.sum() / q, pair / 2
        for k, v in sed.items():
            assert rows[k][2] == close(math.sqrt(v)) and rows[k][1] == close(math.sqrt(v / 2))
            for col, al in ((3, 0.05), (4, 0.01)):
                ta, tb = stats.t.ppf(1 - al / 2, dfe), stats.t.ppf(1 - al / 2, dfe * (q - 1))
                tt = {"Treatments": ta, "Treatments at one time": (ea * ta + (q - 1) * eb * tb) / (ea + (q - 1) * eb)}.get(k, tb)
                assert float(rows[k][col]) == close(tt * math.sqrt(v))


@pytest.mark.parametrize("name", RM)
def test_repeated_measures_ignore_a_constant(name):
    Y, trt, rep = RM[name]
    a, b = (cov.repeated_measures(wide(Y + s, trt, rep), name[:3]) for s in (0, 1e6))
    for h in ("Between", "Within", "Mauchly", "Sphericity corrections", "Corrected p"):
        for r, s in zip(a.raw_rows(h), b.raw_rows(h)):
            assert [v for v in s if isinstance(v, float)] == pytest.approx([v for v in r if isinstance(v, float)], abs=1e-6, rel=1e-6)


def test_two_times_need_no_correction():
    Y, trt, rep = RM["crd"]
    res = cov.repeated_measures(wide(Y[:, :2], trt, rep))
    d = pd.DataFrame({"T": trt, "z": Y[:, 1] - Y[:, 0]})
    f = anova_lm(smf.ols("z ~ C(T)", d).fit())
    assert {r[0]: r for r in res.raw_rows("Within")}["Treatments x Time"][4:6] == [close(f.loc["C(T)", "F"]), close(f.loc["C(T)", "PR(>F)"])]
    assert not any("Mauchly" in (s.get("heading") or "") for s in res.sections)


def test_few_plots_leave_out_mauchly_but_not_greenhouse_geisser():
    res = cov.repeated_measures(wide(REACT[:4], ["a", "a", "b", "b"], [1, 2, 1, 2]))
    with pytest.raises(KeyError):
        res.raw_rows("Mauchly")
    assert 0.2 <= res.raw_rows("Sphericity corrections")[0][1] <= 1
    assert "could not be tested" in next(s for s in res.sections if s.get("heading") == "Sphericity")["text"]


def test_ns_cells_of_repeated_measures():
    rng = np.random.default_rng(3)
    Y = np.array([[10, 14, 19.0]]) + rng.normal(0, 1, (8, 3)).round(2)
    res = cov.repeated_measures(wide(Y, ["a", "b"] * 4, [i // 2 for i in range(8)]))
    p = {r[0]: r[5] for h in ("Between", "Within") for r in res.raw_rows(h)}
    assert p["Treatments"] > 0.05 and p["Treatments x Time"] > 0.05 and p["Time"] < 0.01
    shown = {r[0]: r[3] for r in table(res.to_dict(), "SE and C.D.")["rows"]}
    assert shown["Treatments"] == shown["Times within one treatment"] == shown["Treatments at one time"] == "NS" and shown["Time"] != "NS"


@pytest.mark.parametrize("data,design,message", [
    ("T\tRep\t30\t60\nT1\tR1\t3\t4\nT1\tR2\t\t5\nT2\tR1\t3\t4", "crd", r"Row 3 \(T1, replication R2\) has no value in column 3 \(30\)"),
    ("T1\tR1\t3\t4\nT2\tR1\t3\t5", "crd", "only one replication"),
    ("T1\tR1\t3\t4\nT1\tR2\t3\t5", "crd", "only one treatment"),
    ("T1\tR1\t3\nT2\tR1\t3", "crd", "one column for each time"),
    ("T1\tR1\t3\t4\nT1\tR2\t3\t5\nT2\tR1\t3\t5", "rbd", "No row was found for T2 in replication R2"),
])
def test_repeated_measures_input_errors(data, design, message):
    with pytest.raises(ValueError, match=message):
        BY_ID["repeated"]["run"]({"data": data, "design": design})


@pytest.mark.parametrize("mid,heading", [("ancova", "Adjusted means"), ("repeated", "Within plots")])
def test_examples_through_the_api(analyze, mid, heading):
    assert len(table(analyze(mid, **{f["name"]: f.get("default", "") for f in BY_ID[mid]["fields"]}), heading)["rows"]) >= 4
