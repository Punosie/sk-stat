"""More plant-breeding analyses.

- Stability analysis: Eberhart & Russell (1966) regression model
- Generation mean analysis: scaling tests (Mather 1949; Hayman & Mather 1955), Cavalli's (1952) joint
  scaling test and Hayman's (1958) six-parameter model
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .common import CD_NOTE, Cd, Result, centred, f_test, labels, p_text, sig_mark
from .designs import ANOVA_COLS, rbd_core


# ---------------------------------------------------------------- Eberhart & Russell
def eberhart_russell(envs: list[list[list[float]]], names: list[str] | None = None,
                     reps: int | None = None, error_ms: float | None = None,
                     env_names: list[str] | None = None) -> Result:
    """envs: either one t x r block per environment (replicated data), or a single genotypes x
    environments matrix of means (then `reps` and the pooled `error_ms` (plot basis) are optional)."""
    mats = [np.asarray(m, float) for m in envs]
    if len(mats) > 1:
        t, r = mats[0].shape
        if any(m.shape != (t, r) for m in mats):
            raise ValueError("All environments must have the same number of genotypes and replications.")
        if r < 2:
            raise ValueError("Each environment block needs at least two replications (columns).")
        Y = np.column_stack([m.mean(axis=1) for m in mats])     # genotype x environment means
        cores = [rbd_core(m) for m in mats]
        df_err = sum(c["dfe"] for c in cores)
        mse = sum(c["ess"] for c in cores) / df_err
        source = f"{len(mats)} environment blocks of {t} genotypes x {r} replications"
    else:
        Y = mats[0]
        t = Y.shape[0]
        r = reps
        mse = error_ms
        df_err = None
        if r is not None and mse is not None:
            if r < 2 or mse <= 0:
                raise ValueError("For a table of means, enter the replications per environment (at least 2) and the "
                                 "pooled error mean square (a positive number).")
            df_err = Y.shape[1] * (r - 1) * (t - 1)
        source = f"matrix of means: {t} genotypes x {Y.shape[1]} environments"
    g, e = Y.shape
    if g < 3:
        raise ValueError("Need at least 3 genotypes (rows).")
    if e < 3:
        raise ValueError("Eberhart & Russell needs at least 3 environments (deviations have e − 2 df).")
    names = labels("G", g, names)
    I = Y.mean(axis=0) - Y.mean()                    # environmental index
    sI2 = float((I ** 2).sum())
    if sI2 <= 0:
        raise ValueError("Every environment has the same mean, so the environments cannot be ranked (the "
                         "environmental index is zero). Check the data.")
    Z = centred(Y)
    CF = Z.sum() ** 2 / (g * e)
    tss = (Z ** 2).sum() - CF
    gss = (Z.sum(axis=1) ** 2).sum() / e - CF
    env_ge = tss - gss
    YI = Z @ I
    b = YI / sI2
    env_lin = (Z.sum(axis=0) @ I) ** 2 / sI2 / g
    ge_lin = (YI ** 2 / sI2).sum() - env_lin
    dev = (Z ** 2).sum(axis=1) - Z.sum(axis=1) ** 2 / e - YI ** 2 / sI2     # Σ δ²ᵢⱼ per genotype
    pooled_dev = dev.sum()
    df_pd = g * (e - 2)
    ms_pd = pooled_dev / df_pd
    err_m = mse / r if df_err else None             # pooled error on the mean basis
    res = Result("Stability Analysis — Eberhart & Russell (1966)")

    def row(src, df, ss, err):
        ms = ss / df
        if err is None:
            return [src, df, ss, ms, None, None, None]
        F, p = f_test(ms, err[0], df, err[1])
        return [src, df, ss, ms, F, p, sig_mark(p)]
    vs_pd = (ms_pd, df_pd)
    vs_err = (err_m, df_err) if df_err else None
    rows = [row("Genotypes", g - 1, gss, vs_pd),
            row("Env. + (G x E)", g * (e - 1), env_ge, None),
            row("  Environments (linear)", 1, env_lin, None),
            row("  G x E (linear)", g - 1, ge_lin, vs_pd),
            row("  Pooled deviation", df_pd, pooled_dev, vs_err)]
    rows += [row(f"    {nm}", e - 2, d, vs_err) for nm, d in zip(names, dev)]
    if df_err:
        rows.append(["Pooled error (mean basis)", df_err, err_m * df_err, err_m, None, None, None])
    rows.append(["Total", g * e - 1, tss, None, None, None, None])
    res.table("Stability ANOVA (on genotype means)", ANOVA_COLS, rows)

    se_b = math.sqrt(ms_pd / sI2)
    df_b = df_pd
    out = []
    for i in range(g):
        tb = (b[i] - 1) / se_b
        pb = float(2 * stats.t.sf(abs(tb), df_b))
        ms_i = dev[i] / (e - 2)
        if df_err:
            s2d = ms_i - err_m
            F, pf = f_test(ms_i, err_m, e - 2, df_err)
            s2_cells = [s2d, F, pf, sig_mark(pf)]
        else:
            s2_cells = [ms_i, None, None, None]
        r2 = YI[i] ** 2 / sI2 / ((Y[i] - Y[i].mean()) ** 2).sum() * 100 if np.ptp(Y[i]) > 0 else float("nan")
        out.append([names[i], Y[i].mean(), b[i], se_b, tb, pb, sig_mark(pb)] + s2_cells
                   + ["NA" if math.isnan(r2) else r2])
    s2_head = ["S²di", "F (S²di)", "p (S²di)", "Sig. (S²di)"] if df_err else \
        ["Deviation MS (S²di + σ²e/r)", "F (S²di)", "p (S²di)", "Sig. (S²di)"]
    res.table("Stability parameters", ["Genotype", "Mean", "bi", "SE(bi)", "t (bi = 1)", "p (bi = 1)", "Sig. (bi ≠ 1)"]
              + s2_head + ["R² (%)"], out)
    res.table("Environmental index", ["Environment", "Mean", "Index Iⱼ"],
              [[env_names[j] if env_names and len(env_names) == e else f"E{j + 1}", Y[:, j].mean(), I[j]]
               for j in range(e)])
    gm = Y.mean()
    se_mean = math.sqrt(ms_pd / e)
    cd = Cd(float(stats.t.ppf(0.975, df_pd)) * math.sqrt(2) * se_mean, rows[0][5], 0.05)
    res.table("Comparison of genotype means (vs pooled deviation)", ["Grand mean", "SE(m) ±", "C.D. (5%)", "df"],
              [[gm, se_mean, cd, df_pd]])
    if cd.ns:
        res.note(CD_NOTE, "NS")
    res.note(f"Data: {source}. Model Yᵢⱼ = μᵢ + bᵢIⱼ + δᵢⱼ, where Iⱼ = (environment mean − grand mean). "
             "bᵢ = ΣYᵢⱼIⱼ/ΣIⱼ²; SE(bᵢ) = √(pooled deviation MS / ΣIⱼ²); t for H₀: bᵢ = 1 on the pooled-deviation df. "
             "S²di = Σδ²ᵢⱼ/(e − 2) − σ²e/r, tested by F = deviation MS / pooled error (mean basis). Genotypes and "
             "G x E (linear) are tested against the pooled deviation; deviations against the pooled error.")
    res.note("A stable genotype has a high mean, bᵢ ≈ 1 (not significantly different from 1) and S²di ≈ 0 "
             "(non-significant). bᵢ > 1: below-average stability, responsive and suited to favourable "
             "environments; bᵢ < 1: above-average stability, suited to poor environments. A significant S²di means "
             "unpredictable performance.", "Interpretation")
    if not df_err:
        res.note("No replications / pooled error MS were given, so S²di cannot be separated from error: the "
                 "deviation MS is shown and the deviations are not tested.", "Note")
    res.data("b", b.tolist())
    res.data("dev", dev.tolist())
    res.data("s2d", [float(d / (e - 2) - err_m) for d in dev] if df_err else None)
    res.data("ss", {"gen": gss, "env_lin": env_lin, "ge_lin": ge_lin, "pooled_dev": pooled_dev, "total": tss})
    res.data("se_b", se_b)
    return res


# ---------------------------------------------------------------- generation mean analysis
GENERATIONS = ["P1", "P2", "F1", "F2", "BC1", "BC2"]
# Cavalli (1952) three-parameter model: m, [d], [h]
CAVALLI_X = np.array([[1, 1, 0], [1, -1, 0], [1, 0, 1], [1, 0, 0.5], [1, 0.5, 0.5], [1, -0.5, 0.5]])
# Hayman (1958) six-parameter estimates (F2 metric): rows m, d, h, i, j, l; columns P1, P2, F1, F2, BC1, BC2
HAYMAN_W = np.array([
    [0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 1, -1],
    [-0.5, -0.5, 1, -4, 2, 2],
    [0, 0, 0, -4, 2, 2],
    [-0.5, 0.5, 0, 0, 1, -1],
    [1, 1, 2, 4, -4, -4],
])
# scaling tests A, B, C, D
SCALING_W = np.array([
    [-1, 0, -1, 0, 2, 0],
    [0, -1, -1, 0, 0, 2],
    [-1, -1, -2, 4, 0, 0],
    [0, 0, 0, 2, -1, -1],
])


def _z_row(label, est, var):
    se = math.sqrt(var)
    z = est / se if se > 0 else float("nan")
    p = float(2 * stats.norm.sf(abs(z))) if se > 0 else float("nan")
    return [label, est, se, "NA" if math.isnan(z) else z, "NA" if math.isnan(p) else p, sig_mark(p)], p


def generation_mean(rows: list[list[float]], spread: str = "var") -> Result:
    """rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean, spread, n.
    spread: 'var' = variance of individual plants (V(mean) = var/n), 'vmean' = variance of the mean,
    'se' = standard error of the mean."""
    D = np.asarray(rows, float)
    if D.shape[0] != 6:
        raise ValueError("Enter exactly six rows in the order P1, P2, F1, F2, BC1, BC2.")
    if D.shape[1] < 2:
        raise ValueError("Each row needs the mean and the variance (or SE), plus n.")
    if spread == "var" and D.shape[1] < 3:
        raise ValueError("Each row needs mean, variance and n (number of plants).")
    y = D[:, 0]
    if spread == "var":
        n = D[:, 2]
        if (n <= 0).any():
            raise ValueError("Number of plants (n) must be positive.")
        vm = D[:, 1] / n
    elif spread == "se":
        vm = D[:, 1] ** 2
    else:
        vm = D[:, 1].copy()
    if (vm <= 0).any():
        raise ValueError("Variances / SEs must be positive.")
    res = Result("Generation Mean Analysis")
    res.table("Generation means", ["Generation", "Mean", "Variance of mean", "SE of mean"],
              [[gname, y[i], vm[i], math.sqrt(vm[i])] for i, gname in enumerate(GENERATIONS)])

    rows_s, sig_any = [], False
    for lab, w in zip(["A = 2BC1 − P1 − F1", "B = 2BC2 − P2 − F1", "C = 4F2 − 2F1 − P1 − P2",
                       "D = 2F2 − BC1 − BC2"], SCALING_W):
        rw, p = _z_row(lab, float(w @ y), float((w ** 2) @ vm))
        rows_s.append(rw)
        sig_any |= p < 0.05
    res.table("Individual scaling tests", ["Scale", "Estimate", "SE", "z", "p-value", "Sig."], rows_s)

    # Cavalli's joint scaling test: weighted least squares with weights 1/V(mean)
    W = 1 / vm
    XtW = CAVALLI_X.T * W
    cov = np.linalg.inv(XtW @ CAVALLI_X)
    est = cov @ XtW @ y
    fit = CAVALLI_X @ est
    chi = float((W * (y - fit) ** 2).sum())
    pchi = float(stats.chi2.sf(chi, 3))
    jrows = [_z_row(lab, est[i], cov[i, i])[0] for i, lab in enumerate(["m", "[d]", "[h]"])]
    res.table("Joint scaling test (Cavalli 1952) — three-parameter model", ["Parameter", "Estimate", "SE", "z",
                                                                             "p-value", "Sig."], jrows)
    res.table("Goodness of fit of the additive-dominance model",
              ["Generation", "Observed", "Expected", "Weight 1/V", "Contribution to χ²"],
              [[gname, y[i], fit[i], W[i], W[i] * (y[i] - fit[i]) ** 2] for i, gname in enumerate(GENERATIONS)]
              + [[f"Total χ² (3 df, p = {p_text(pchi)})", None, None, None, chi]])
    res.note(f"χ² = {chi:.4f} on 3 df, p = {p_text(pchi)}: the additive-dominance model is "
             + ("inadequate — epistasis is present (see the six-parameter model)." if pchi < 0.05 else
                "adequate — no evidence of epistasis."), "Joint scaling test")

    hrows, hp = [], {}
    for lab, w in zip(["m", "d (additive)", "h (dominance)", "i (additive x additive)",
                       "j (additive x dominance)", "l (dominance x dominance)"], HAYMAN_W):
        rw, p = _z_row(lab, float(w @ y), float((w ** 2) @ vm))
        hrows.append(rw)
        hp[lab[0]] = (float(w @ y), p)
    res.table("Six-parameter model (Hayman 1958)", ["Parameter", "Estimate", "SE", "z", "p-value", "Sig."], hrows)
    (h, ph), (l, pl) = hp["h"], hp["l"]
    if ph < 0.05 and pl < 0.05 and h != 0 and l != 0:
        kind = ("duplicate" if h * l < 0 else "complementary") + " epistasis (h and l are both significant and have " \
               + ("opposite" if h * l < 0 else "the same") + " signs)"
    else:
        kind = "not determinable — h and l are not both significant"
    res.note(f"Type of epistasis: {kind}.", "Epistasis")
    res.note("Scaling tests (Mather 1949; Hayman & Mather 1955): A, B, C and D should be zero if the additive-"
             "dominance model is adequate; V(A) = 4V(BC1) + V(P1) + V(F1), etc. Significance of A, B, C, D and of "
             "the parameters uses z = estimate/SE against the normal distribution (1.96 at 5%, 2.58 at 1%). "
             "Six-parameter model (F2 metric): m = F2; d = BC1 − BC2; h = F1 − 4F2 − ½P1 − ½P2 + 2BC1 + 2BC2; "
             "i = 2BC1 + 2BC2 − 4F2; j = BC1 − ½P1 − BC2 + ½P2; l = P1 + P2 + 2F1 + 4F2 − 4BC1 − 4BC2. "
             "BC1 = F1 x P1, BC2 = F1 x P2.")
    if not sig_any:
        res.note("None of the scaling tests is significant: the additive-dominance model is adequate and the "
                 "epistatic parameters are not needed.", "Note")
    res.data("scaling", [float(w @ y) for w in SCALING_W])
    res.data("cavalli", {"est": est.tolist(), "se": np.sqrt(np.diag(cov)).tolist(), "chi": chi})
    res.data("hayman", [float(w @ y) for w in HAYMAN_W])
    res.data("hayman_se", [math.sqrt(float((w ** 2) @ vm)) for w in HAYMAN_W])
    return res
