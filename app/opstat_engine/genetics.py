"""Plant-breeding / biometrical genetics analyses.

- Genetic parameters (variance components, GCV, PCV, heritability, genetic advance)
- Genotypic and phenotypic correlation coefficients (from RBD ANOVA/ANCOVA)
- Path coefficient analysis (direct & indirect effects, residual)
- Line x Tester analysis (Kempthorne 1957): ANOVA, GCA/SCA effects, variance components
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .common import Result, centred, f_test, labels, sig_mark
from .designs import ANOVA_COLS, _anova_rows, rbd_core

K_SELECTION = {5: 2.06, 10: 1.76, 1: 2.64}  # selection differential (standardised)


# ---------------------------------------------------------------- helpers
def _mean_products(X: np.ndarray, Y: np.ndarray):
    """RBD analysis of covariance between traits X and Y (both t x r). Returns
    (MP_genotype, MP_error)."""
    t, r = X.shape
    X, Y = centred(X), centred(Y)
    CF = X.sum() * Y.sum() / (t * r)
    rsp = (X.sum(axis=0) * Y.sum(axis=0)).sum() / t - CF
    gsp = (X.sum(axis=1) * Y.sum(axis=1)).sum() / r - CF
    tsp = (X * Y).sum() - CF
    esp = tsp - rsp - gsp
    return gsp / (t - 1), esp / ((t - 1) * (r - 1))


def _components(traits: list[np.ndarray]):
    """Return genotypic and phenotypic variance-covariance matrices and error matrix."""
    k = len(traits)
    t, r = traits[0].shape
    G = np.zeros((k, k))
    E = np.zeros((k, k))
    for i in range(k):
        for j in range(i, k):
            mpg, mpe = _mean_products(traits[i], traits[j])
            G[i, j] = G[j, i] = (mpg - mpe) / r
            E[i, j] = E[j, i] = mpe
    P = G + E
    return G, P, E


# ---------------------------------------------------------------- genetic parameters
def genetic_parameters(traits: list[list[list[float]]], names: list[str] | None = None,
                       intensity: int = 5) -> Result:
    """traits: list of t x r matrices (genotypes x replications), one per character."""
    mats = [np.asarray(m, float) for m in traits]
    names = labels("Trait", len(mats), names)
    k_sel = K_SELECTION.get(intensity, 2.06)
    res = Result("Genetic Variability Parameters (RBD)")
    anova_rows, rows, nonpos = [], [], []
    for nm, Y in zip(names, mats):
        c = rbd_core(Y)
        t, r = c["t"], c["r"]
        F, p = f_test(c["mst"], c["mse"], t - 1, c["dfe"])
        anova_rows.append([nm, c["msr"], c["mst"], c["mse"], F, p, sig_mark(p)])
        mean = Y.mean()
        vg = (c["mst"] - c["mse"]) / r
        ve = c["mse"]
        vp = vg + ve
        if vg <= 0:
            # Genotype MS <= error MS: the ANOVA estimate of σ²g is not positive; treat it as zero
            # for GCV, h² and GA (as REML would) instead of reporting negative heritability.
            nonpos.append(nm)
        gcv = math.sqrt(max(vg, 0)) / mean * 100
        pcv = math.sqrt(vp) / mean * 100
        h2 = max(vg, 0) / vp if vp > 0 else float("nan")
        ga = k_sel * math.sqrt(vp) * h2
        rows.append([nm, mean, Y.mean(axis=1).min(), Y.mean(axis=1).max(), vg, ve, vp, gcv, pcv,
                     h2 * 100, ga, ga / mean * 100])
    res.table("ANOVA (Mean squares)", ["Character", f"Replication (df {r - 1})", f"Genotypes (df {t - 1})",
                                       f"Error (df {(t - 1) * (r - 1)})", "F", "p-value", "Sig."], anova_rows)
    res.table("Variability parameters",
              ["Character", "Mean", "Min (genotype mean)", "Max (genotype mean)", "σ²g", "σ²e", "σ²p", "GCV (%)",
               "PCV (%)", "h² (bs) %", f"GA ({intensity}%)", "GA as % of mean"], rows)
    res.note("σ²g = (Mg − Me)/r; σ²p = σ²g + σ²e; h²(bs) = σ²g/σ²p; GA = k·σp·h² with the textbook standardised selection "
             f"differential k = {k_sel} at {intensity}% selection intensity (Johnson et al. 1955 convention used in "
             "Indian theses: k = 2.06 at 5%, 1.76 at 10%, 2.64 at 1%; the exact normal values are 2.0627, 1.7550 and "
             "2.6652). Classification (Sivasubramanian & Menon 1973): "
             "CV <10% low, 10–20% moderate, >20% high; h² (Robinson et al. 1949): <30% low, 30–60% moderate, "
             ">60% high; GAM (Johnson et al. 1955): <10% low, 10–20% moderate, >20% high.")
    if nonpos:
        res.note(f"σ²g is zero or negative for {', '.join(nonpos)} (genotype MS ≤ error MS): no detectable genetic "
                 "variability. The estimate is shown as computed, but GCV, h² and GA are reported as 0.", "Warning")
    res.data("rows", [[float(x) if not isinstance(x, str) else x for x in row] for row in rows])
    return res


# ---------------------------------------------------------------- correlations
def genetic_correlations(traits: list[list[list[float]]], names: list[str] | None = None) -> Result:
    mats = [np.asarray(m, float) for m in traits]
    names = labels("Trait", len(mats), names)
    G, P, E = _components(mats)
    k = len(mats)
    t = mats[0].shape[0]

    def to_r(V):
        # A correlation is undefined when either variance is not positive (σ²g can be negative).
        d = np.diag(V)
        with np.errstate(invalid="ignore", divide="ignore"):
            R = V / np.sqrt(np.outer(d, d))
        bad = d <= 0
        R[bad, :] = np.nan
        R[:, bad] = np.nan
        return R
    Rg, Rp, Re = to_r(G), to_r(P), to_r(E)
    nonpos = [names[i] for i in range(k) if G[i, i] <= 0]

    def show(v):
        return "NA" if np.isnan(v) else v
    res = Result("Genotypic and Phenotypic Correlation Coefficients")
    rows = []
    for i in range(k):
        for j in range(i + 1, k):
            rp = Rp[i, j]
            tval = rp * math.sqrt((t - 2) / max(1e-15, 1 - rp * rp))
            p = 2 * stats.t.sf(abs(tval), t - 2)
            rows.append([f"{names[i]} – {names[j]}", show(Rg[i, j]), rp, sig_mark(p), show(Re[i, j])])
    res.table("Pairwise coefficients", ["Character pair", "r_g (genotypic)", "r_p (phenotypic)", "Sig. of r_p",
                                        "r_e (environmental)"], rows)
    for label, R in (("Genotypic", Rg), ("Phenotypic", Rp)):
        mat_rows = [[names[i]] + [("" if j < i else ("1" if j == i and not np.isnan(R[i, i]) else show(R[i, j])))
                                  for j in range(k)] for i in range(k)]
        res.table(f"{label} correlation matrix (upper triangle)", [""] + names, mat_rows)
    res.note(f"Significance of r_p tested with t on (n − 2) = {t - 2} df, n = number of genotypes. "
             "r_g values beyond ±1 can occur when genotypic variance estimates are small.")
    if nonpos:
        res.note(f"σ²g is zero or negative for {', '.join(nonpos)} (genotype MS ≤ error MS), so genotypic "
                 "correlations involving these characters are undefined (NA).", "Warning")
    res.data("Rg", Rg.tolist())
    res.data("Rp", Rp.tolist())
    return res


# ---------------------------------------------------------------- path analysis
def path_analysis(R: list[list[float]], names: list[str] | None = None, title_kind: str = "") -> Result:
    """R: full correlation matrix of k variables; the LAST variable is the dependent (e.g. yield)."""
    R = np.asarray(R, float)
    k = R.shape[0]
    names = labels("X", k, names)
    if k < 2:
        raise ValueError("Path analysis needs at least one independent character plus the dependent character.")
    if np.isnan(R).any():
        bad = [names[i] for i in range(k) if np.isnan(R[i]).all() or np.isnan(R[i, i])]
        raise ValueError("Correlations are undefined for " + (", ".join(bad) or "some characters") +
                         " (genotypic variance ≤ 0). Drop these characters or use the phenotypic level.")
    Rxx = R[:-1, :-1]
    rxy = R[:-1, -1]
    if np.linalg.matrix_rank(Rxx) < k - 1:
        raise ValueError("Two or more of the independent characters carry the same information (one can be calculated "
                         "exactly from the others), or there are more characters than the genotypes allow. Drop one "
                         "character and try again.")
    cond = np.linalg.cond(Rxx)
    min_eig = float(np.linalg.eigvalsh(Rxx).min())
    P = np.linalg.solve(Rxx, rxy)
    m = k - 1
    res = Result(f"Path Coefficient Analysis {title_kind}".strip())
    rows = []
    for i in range(m):
        row = [names[i]]
        for j in range(m):
            row.append(P[j] * Rxx[i, j])  # diagonal = direct effect
        row.append(rxy[i])
        rows.append(row)
    res.table(f"Direct (diagonal) and indirect effects on {names[-1]}",
              ["Character"] + names[:-1] + [f"r with {names[-1]}"], rows)
    resid2 = 1 - float(P @ rxy)
    resid = math.sqrt(resid2) if resid2 >= 0 else float("nan")
    res.table("Summary", ["Character", "Direct effect", "Total indirect effect", "Correlation"],
              [[names[i], P[i], rxy[i] - P[i], rxy[i]] for i in range(m)])
    res.note(f"Residual effect = √(1 − Σ Pᵢ·rᵢy) = {'undefined' if math.isnan(resid) else f'{resid:.4f}'}. Lenka & Misra (1973) scale for direct/indirect "
             "effects: 0.00–0.09 negligible, 0.10–0.19 low, 0.20–0.29 moderate, 0.30–0.99 high, >1.00 very high.")
    if min_eig <= 0 or cond > 1e3:
        res.note(f"The correlation matrix of independent characters is {'not positive definite' if min_eig <= 0 else 'ill-conditioned'} "
                 f"(condition number {cond:.3g}). Path coefficients are unstable and may exceed ±1; "
                 "consider dropping highly inter-correlated characters." +
                 ("" if resid2 >= 0 else " Σ Pᵢ·rᵢy > 1, so the residual effect is undefined."), "Warning")
    res.data("P", P.tolist())
    res.data("residual", resid)
    return res


# ---------------------------------------------------------------- line x tester
def line_tester(crosses: list[list[float]], l: int, t: int, parents: list[list[float]] | None = None,
                line_names=None, tester_names=None) -> Result:
    """Line x Tester analysis in RBD.
    crosses: (l*t) x r matrix, rows ordered L1xT1, L1xT2, ..., L1xTt, L2xT1, ...
    parents (optional): (l + t) x r matrix, lines first then testers."""
    C = np.asarray(crosses, float)
    if C.shape[0] != l * t:
        raise ValueError(f"The crosses box has {C.shape[0]} rows, but {l} lines × {t} testers make {l * t} crosses. "
                         "Paste one row per cross (L1×T1, L1×T2, …) or correct the numbers of lines and testers.")
    r = C.shape[1]
    LN = labels("L", l, line_names)
    TN = labels("T", t, tester_names)
    arr = C.reshape(l, t, r)
    res = Result("Line x Tester Analysis")

    if parents is not None:
        Pm = np.asarray(parents, float)
        if Pm.shape != (l + t, r):
            raise ValueError(f"The parents box needs {l + t} rows (the {l} lines, then the {t} testers) and {r} "
                             "replication columns, like the crosses box.")
        allG = np.vstack([Pm, C])
        core = rbd_core(allG)
        Pz, Cz = Pm - allG.mean(), C - allG.mean()
        mse, dfe = core["mse"], core["dfe"]
        g = allG.shape[0]
        CFp = Pz.sum() ** 2 / Pm.size
        par_ss = (Pz.sum(axis=1) ** 2).sum() / r - CFp
        CFc = Cz.sum() ** 2 / C.size
        cross_ss = (Cz.sum(axis=1) ** 2).sum() / r - CFc
        pvc_ss = core["trss"] - par_ss - cross_ss
        Lp_ss = (Pz[:l].sum(axis=1) ** 2).sum() / r - Pz[:l].sum() ** 2 / Pm[:l].size if l > 1 else 0.0
        Tp_ss = (Pz[l:].sum(axis=1) ** 2).sum() / r - Pz[l:].sum() ** 2 / Pm[l:].size if t > 1 else 0.0
        LvT_ss = par_ss - Lp_ss - Tp_ss
        rep_ss = core["rss"]
        total_ss, total_df = core["tss"], g * r - 1
    else:
        core = rbd_core(C)
        Cz = centred(C)
        mse, dfe = core["mse"], core["dfe"]
        cross_ss = core["trss"]
        rep_ss = core["rss"]
        total_ss, total_df = core["tss"], l * t * r - 1
        CFc = Cz.sum() ** 2 / C.size

    az = Cz.reshape(l, t, r)
    L_ss = (az.sum(axis=(1, 2)) ** 2).sum() / (t * r) - CFc
    T_ss = (az.sum(axis=(0, 2)) ** 2).sum() / (l * r) - CFc
    LT_ss = cross_ss - L_ss - T_ss
    dfL, dfT, dfLT = l - 1, t - 1, (l - 1) * (t - 1)
    MLT = LT_ss / dfLT
    err = (mse, dfe)
    entries = [("Replications", r - 1, rep_ss, err)]
    if parents is not None:
        entries += [("Genotypes", g - 1, core["trss"], err),
                    ("  Parents", l + t - 1, par_ss, err),
                    ("    Lines (parents)", l - 1, Lp_ss, err),
                    ("    Testers (parents)", t - 1, Tp_ss, err),
                    ("    Lines vs Testers", 1, LvT_ss, err),
                    ("  Parents vs Crosses", 1, pvc_ss, err)]
    entries += [("  Crosses", l * t - 1, cross_ss, err),
                ("    Lines", dfL, L_ss, err),
                ("    Testers", dfT, T_ss, err),
                ("    Lines x Testers", dfLT, LT_ss, err),
                ("Error", dfe, total_ss - rep_ss - (core["trss"]), None),
                ("Total", total_df, total_ss, None)]
    res.table("ANOVA", ANOVA_COLS, _anova_rows(entries))
    FL, pL = f_test(L_ss / dfL, MLT, dfL, dfLT)
    FT, pT = f_test(T_ss / dfT, MLT, dfT, dfLT)
    res.table("Lines and Testers tested against L x T", ["Source", "F", "p-value", "Sig."],
              [["Lines", FL, pL, sig_mark(pL)], ["Testers", FT, pT, sig_mark(pT)]])

    gm = C.mean()
    gl = arr.mean(axis=(1, 2)) - gm
    gt = arr.mean(axis=(0, 2)) - gm
    cell = arr.mean(axis=2)
    sca = cell - arr.mean(axis=(1, 2))[:, None] - arr.mean(axis=(0, 2))[None, :] + gm
    se_gl, se_gt, se_s = math.sqrt(mse / (r * t)), math.sqrt(mse / (r * l)), math.sqrt(mse / r)

    def _gsig(v, se):
        p = 2 * stats.t.sf(abs(v / se), dfe)
        return sig_mark(p)
    res.table("GCA effects of lines", ["Line", "Mean in crosses", "GCA effect", "Sig."],
              [[LN[i], arr[i].mean(), gl[i], _gsig(gl[i], se_gl)] for i in range(l)])
    res.table("GCA effects of testers", ["Tester", "Mean in crosses", "GCA effect", "Sig."],
              [[TN[j], arr[:, j].mean(), gt[j], _gsig(gt[j], se_gt)] for j in range(t)])
    res.table("SCA effects of crosses", ["Cross", "Mean", "SCA effect", "Sig."],
              [[f"{LN[i]} x {TN[j]}", cell[i, j], sca[i, j], _gsig(sca[i, j], se_s)] for i in range(l) for j in range(t)])
    res.table("Standard errors", ["Effect", "SE (effect)", "SE (difference)"],
              [["GCA lines", se_gl, math.sqrt(2 * mse / (r * t))],
               ["GCA testers", se_gt, math.sqrt(2 * mse / (r * l))],
               ["SCA", se_s, math.sqrt(2 * mse / r)]])
    ML, MT = L_ss / dfL, T_ss / dfT
    # Cov H.S. (average) as published by Singh & Chaudhary (1985) and computed by R agricolae::lineXtester:
    # [((l − 1)ML + (t − 1)MT)/(l + t − 2) − MLT] / [r(2lt − l − t)]. Kept on purpose so results match the textbook,
    # agricolae and the software theses are checked against.
    cov_hs = (((l - 1) * ML + (t - 1) * MT) / (l + t - 2) - MLT) / (r * (2 * l * t - l - t))
    var_sca = (MLT - mse) / r
    rows = [["σ²GCA (Cov HS, average)", cov_hs], ["σ²SCA", var_sca],
            ["σ²GCA / σ²SCA", cov_hs / var_sca if var_sca else float("nan")]]
    for F in (0, 1):
        vA = 4 / (1 + F) * cov_hs
        vD = (2 / (1 + F)) ** 2 * var_sca
        rows += [[f"σ²A (F = {F})", vA], [f"σ²D (F = {F})", vD],
                 [f"Degree of dominance √(σ²D/σ²A) (F = {F})", math.sqrt(vD / vA) if vA > 0 and vD >= 0 else float("nan")]]
    res.table("Genetic components of variance", ["Component", "Estimate"], rows)
    res.table("Proportional contribution to total variance of crosses", ["Source", "Contribution (%)"],
              [["Lines", L_ss / cross_ss * 100], ["Testers", T_ss / cross_ss * 100], ["Lines x Testers", LT_ss / cross_ss * 100]])
    res.data("gca_lines", gl.tolist())
    res.data("sca", sca.tolist())
    return res


# ---------------------------------------------------------------- diallel (Griffing 1956)
GRIFFING = {1: "Method 1 (parents, F1s and reciprocals)", 2: "Method 2 (parents and one set of F1s)",
            3: "Method 3 (F1s and reciprocals)", 4: "Method 4 (one set of F1s)"}


def _diallel_cells(p: int, method: int):
    """Ordered (i, j) cells (0-based) that the method requires."""
    if method == 1:
        return [(i, j) for i in range(p) for j in range(p)]
    if method == 2:
        return [(i, j) for i in range(p) for j in range(i, p)]
    if method == 3:
        return [(i, j) for i in range(p) for j in range(p) if i != j]
    if method == 4:
        return [(i, j) for i in range(p) for j in range(i + 1, p)]
    raise ValueError("Griffing method must be 1, 2, 3 or 4.")


def _griffing(y: np.ndarray, p: int, method: int):
    """Combining-ability analysis on the p x p table of entry means (cells outside the method are
    ignored). Returns SS (gca, sca, reciprocal) and effects g (p), s (p x p, symmetric), rec (p x p)."""
    s = np.zeros((p, p))
    rec = np.zeros((p, p))
    ss_r = 0.0
    if method in (2, 4):
        x = np.triu(np.nan_to_num(y))
        x = x + np.triu(x, 1).T                     # symmetric table x_ij = x_ji
        off = x - np.diag(np.diag(x))
        if method == 2:
            T = x.sum(axis=1) + np.diag(x)          # X_i. + x_ii
            X = np.triu(x).sum()
            ss_g = ((T ** 2).sum() - 4 / p * X ** 2) / (p + 2)
            ss_s = (np.triu(x) ** 2).sum() - (T ** 2).sum() / (p + 2) + 2 * X ** 2 / ((p + 1) * (p + 2))
            g = (T - 2 * X / p) / (p + 2)
            s = x - (T[:, None] + T[None, :]) / (p + 2) + 2 * X / ((p + 1) * (p + 2))
        else:
            T = off.sum(axis=1)
            X = np.triu(off, 1).sum()
            ss_g = (T ** 2).sum() / (p - 2) - 4 * X ** 2 / (p * (p - 2))
            ss_s = (np.triu(off, 1) ** 2).sum() - (T ** 2).sum() / (p - 2) + 2 * X ** 2 / ((p - 1) * (p - 2))
            g = (p * T - 2 * X) / (p * (p - 2))
            s = off - (T[:, None] + T[None, :]) / (p - 2) + 2 * X / ((p - 1) * (p - 2))
            np.fill_diagonal(s, 0.0)
    else:
        yy = np.nan_to_num(y)
        if method == 3:
            np.fill_diagonal(yy, 0.0)
        T = yy.sum(axis=1) + yy.sum(axis=0)          # X_i. + X_.i
        X = yy.sum()
        iu = np.triu_indices(p, 1)
        sym, dif = yy + yy.T, yy - yy.T
        ss_r = 0.5 * (dif[iu] ** 2).sum()
        rec = dif / 2
        if method == 1:
            ss_g = (T ** 2).sum() / (2 * p) - 2 * X ** 2 / p ** 2
            ss_s = 0.5 * (yy * sym).sum() - (T ** 2).sum() / (2 * p) + X ** 2 / p ** 2
            g = T / (2 * p) - X / p ** 2
            s = sym / 2 - (T[:, None] + T[None, :]) / (2 * p) + X / p ** 2
        else:
            ss_g = (T ** 2).sum() / (2 * (p - 2)) - 2 * X ** 2 / (p * (p - 2))
            ss_s = 0.5 * (sym[iu] ** 2).sum() - (T ** 2).sum() / (2 * (p - 2)) + X ** 2 / ((p - 1) * (p - 2))
            g = (p * T - 2 * X) / (2 * p * (p - 2))
            s = sym / 2 - (T[:, None] + T[None, :]) / (2 * (p - 2)) + X / ((p - 1) * (p - 2))
            np.fill_diagonal(s, 0.0)
    return dict(ss_g=ss_g, ss_s=ss_s, ss_r=ss_r, g=g, s=s, rec=rec)


def diallel(entries: list[tuple[int, int, list[float]]], p: int, method: int = 2,
            parent_names: list[str] | None = None) -> Result:
    """Griffing's (1956) diallel analysis, Model I (fixed), with entries in an RBD.
    entries: (female, male, [replication values]) with parents numbered 1..p."""
    if method not in GRIFFING:
        raise ValueError("Griffing method must be 1, 2, 3 or 4.")
    min_p = 4 if method in (3, 4) else 3
    if p < min_p:
        raise ValueError(f"Griffing {GRIFFING[method]} needs at least {min_p} parents.")
    need = _diallel_cells(p, method)
    need_set = set(need)
    sym = method in (2, 4)
    vals: dict[tuple[int, int], np.ndarray] = {}
    reps = None
    for f, m, v in entries:
        i, j = int(f) - 1, int(m) - 1
        if not (0 <= i < p and 0 <= j < p):
            raise ValueError(f"Parent numbers must be between 1 and {p}; got {f} x {m}.")
        if sym and i > j:
            i, j = j, i
        if (i, j) not in need_set:
            raise ValueError(f"Entry {f} x {m} does not belong to Griffing {GRIFFING[method]}.")
        if (i, j) in vals:
            raise ValueError(f"Entry {f} x {m} is given more than once.")
        if reps is None:
            reps = len(v)
        elif len(v) != reps:
            raise ValueError("Every entry must have the same number of replications.")
        vals[(i, j)] = np.asarray(v, float)
    missing = [f"{i + 1} x {j + 1}" for i, j in need if (i, j) not in vals]
    if missing:
        raise ValueError(f"Missing entries for Griffing {GRIFFING[method]}: {', '.join(missing[:8])}"
                         + (" ..." if len(missing) > 8 else ""))
    if reps < 2:
        raise ValueError("At least two replications are needed to estimate error.")
    PN = labels("P", p, parent_names)
    Y = np.vstack([vals[c] for c in need])
    core = rbd_core(Y)
    r, mse, dfe = reps, core["mse"], core["dfe"]
    res = Result(f"Diallel Analysis — Griffing {GRIFFING[method]}, Model I")
    err = (mse, dfe)
    res.table("ANOVA (RBD, plot basis)", ANOVA_COLS, _anova_rows([
        ("Replications", r - 1, core["rss"], err), ("Genotypes", len(need) - 1, core["trss"], err),
        ("Error", dfe, core["ess"], None), ("Total", Y.size - 1, core["tss"], None)]))

    ymean = np.full((p, p), np.nan)
    for c in need:
        ymean[c] = vals[c].mean()
    out = _griffing(centred(ymean), p, method)         # effects and SS are the same for centred means
    me = mse / r  # error mean square on the entry-mean basis
    df_g, df_s = p - 1, (p * (p - 1) // 2 if method in (1, 2) else p * (p - 3) // 2)
    rows = [("GCA", df_g, out["ss_g"], (me, dfe)), ("SCA", df_s, out["ss_s"], (me, dfe))]
    if method in (1, 3):
        rows.append(("Reciprocal", p * (p - 1) // 2, out["ss_r"], (me, dfe)))
    rows.append(("Error (Me' = Me / r)", dfe, me * dfe, None))
    res.table("Combining ability ANOVA (entry-mean basis)", ANOVA_COLS, _anova_rows(rows))

    # SEs from the exact linear map entry means -> effects: Var(effect) = Me' * sum of squared weights
    var_g = np.zeros(p)
    var_gd = 0.0
    var_s = np.zeros((p, p))
    var_rec = 0.0
    for c in need:
        e = np.zeros((p, p))
        e[c] = 1.0
        u = _griffing(e, p, method)
        var_g += u["g"] ** 2
        var_gd += (u["g"][0] - u["g"][1]) ** 2
        var_s += u["s"] ** 2
        var_rec += u["rec"][0, 1] ** 2
    se_g, se_gd = math.sqrt(me * var_g[0]), math.sqrt(me * var_gd)
    se_s = np.sqrt(me * var_s)

    def sig(v, se):
        return sig_mark(2 * stats.t.sf(abs(v / se), dfe)) if se > 0 else ""
    g = out["g"]
    if method in (1, 2):
        per_se = [ymean[i, i] for i in range(p)]
    else:
        per_se = [np.nanmean(np.r_[ymean[i, :], ymean[:, i]]) for i in range(p)]
    res.table("GCA effects (ĝᵢ)", ["Parent", "Mean (per se)" if method in (1, 2) else "Array mean (crosses)",
                                   "GCA effect", "Sig."],
              [[PN[i], per_se[i], g[i], sig(g[i], se_g)] for i in range(p)])
    s_rows = []
    for i, j in need:
        if i >= j:                   # selfs of methods 1 and 2 are listed after the crosses
            continue
        s_rows.append([f"{PN[i]} x {PN[j]}", np.nanmean([ymean[i, j], ymean[j, i]]), out["s"][i, j],
                       sig(out["s"][i, j], se_s[i, j])])
    if method in (1, 2):
        s_rows += [[f"{PN[i]} (self)", ymean[i, i], out["s"][i, i], sig(out["s"][i, i], se_s[i, i])] for i in range(p)]
    res.table("SCA effects (ŝᵢⱼ)", ["Cross", "Mean" if sym else "Mean of cross and reciprocal", "SCA effect", "Sig."],
              s_rows)
    se_rows = [["GCA effect ĝᵢ", se_g], ["ĝᵢ − ĝⱼ", se_gd], ["SCA effect ŝᵢⱼ (i ≠ j)", se_s[0, 1]]]
    if method in (1, 2):
        se_rows.append(["SCA effect ŝᵢᵢ (selfs)", se_s[0, 0]])
    if method in (1, 3):
        se_rec = math.sqrt(me * var_rec)
        res.table("Reciprocal effects (r̂ᵢⱼ)", ["Cross", "F1 mean", "Reciprocal mean", "Reciprocal effect", "Sig."],
                  [[f"{PN[i]} x {PN[j]}", ymean[i, j], ymean[j, i], out["rec"][i, j], sig(out["rec"][i, j], se_rec)]
                   for i in range(p) for j in range(i + 1, p)])
        se_rows.append(["Reciprocal effect r̂ᵢⱼ", se_rec])
    res.table("Standard errors", ["Effect", "SE"], se_rows)

    Mg, Ms = out["ss_g"] / df_g, out["ss_s"] / df_s
    if method in (2, 4):
        k = p + 2 if method == 2 else p - 2
        vg, vs = (Mg - Ms) / k, Ms - me
        res.table("Variance components (Griffing Model II expectations)", ["Component", "Estimate"],
                  [["σ²GCA", vg], ["σ²SCA", vs], ["σ²GCA / σ²SCA", vg / vs if vs else float("nan")],
                   ["Predictability ratio 2σ²GCA / (2σ²GCA + σ²SCA) (Baker 1978)",
                    2 * vg / (2 * vg + vs) if (2 * vg + vs) else float("nan")]])
    res.note("Effects are estimated on entry means and tested against Me' = error MS / r with the error df of the "
             "RBD ANOVA. A significant GCA indicates additive gene action; a significant SCA indicates "
             "non-additive (dominance/epistatic) gene action.")
    res.data("ss", {"gca": out["ss_g"], "sca": out["ss_s"], "rec": out["ss_r"]})
    res.data("g", g.tolist())
    res.data("s", out["s"].tolist())
    res.data("se", {"g": se_g, "gd": se_gd, "sij": float(se_s[0, 1]), "sii": float(se_s[0, 0])})
    res.data("me", me)
    return res
