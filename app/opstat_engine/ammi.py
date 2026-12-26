"""Multi-environment trials: AMMI (additive main effects and multiplicative interaction) with Gollob's F tests and the
AMMI stability value, and the GGE biplot with its which-won-where view.

Both rest on a singular value decomposition (SVD): AMMI of the genotype x environment interaction, GGE of the
environment-centred means. The sign of an axis is arbitrary; here the genotype with the largest score is positive."""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .common import CD_NOTE, Result, centred, f_test, labels, sig_mark
from .designs import ANOVA_COLS, SE_COLS, _anova_rows, _cleaner, _require_error, _se_cd_row, rbd_core

SHOWN_AXES = 5


def _svd(M: np.ndarray):
    """Genotype vectors, singular values, environment vectors (columns), signs fixed so that the largest genotype
    coefficient (the first one, when several are equal) is positive."""
    U, s, Vt = np.linalg.svd(M, full_matrices=False)
    top = np.round(np.abs(U) / np.abs(U).max(axis=0), 9).argmax(axis=0)
    sign = np.where(U[top, range(len(s))] < 0, -1.0, 1.0)
    return U * sign, s, Vt.T * sign


def _env_names(given, e):
    return list(given) if given and len(given) == e else [f"E{j + 1}" for j in range(e)]


def _blocks(envs, what: str) -> list[np.ndarray]:
    mats = [np.asarray(m, float) for m in envs]
    if any(m.shape != mats[0].shape for m in mats):
        raise ValueError(f"{what}: every environment (block of rows) must have the same genotypes and the same number of "
                         "replications. Separate environments with one empty row and check that each block has the same size.")
    return mats


def _enough(g: int, e: int, what: str):
    if e < 3:
        raise ValueError(f"{what} needs at least 3 environments, but the data has {e}: with fewer there is no second axis "
                         "to plot. For two environments use the pooled RBD analysis.")
    if g < 3:
        raise ValueError(f"{what} needs at least 3 genotypes, but the data has {g}.")


# ---------------------------------------------------------------- AMMI
def ammi(envs: list[list[list[float]]], names: list[str] | None = None, env_names: list[str] | None = None) -> Result:
    """envs: one genotypes x replications block per environment (RBD in each)."""
    mats = _blocks(envs, "AMMI")
    if len(mats) == 1:
        raise ValueError("AMMI needs replicated data from several environments: paste one Genotypes x Replications block per "
                         "environment, separated by one empty row, or a sheet with Genotype, Environment and Replication "
                         "columns. For a table of means use the GGE biplot.")
    g, r = mats[0].shape
    e = len(mats)
    if r < 2:
        raise ValueError("Each environment has only one replication, so there is no error to test the interaction against. "
                         "AMMI needs at least two replications; the GGE biplot takes a table of means.")
    _enough(g, e, "AMMI")
    names, enames = labels("G", g, names), _env_names(env_names, e)
    Y = np.stack(mats)                                      # environment x genotype x replication
    Z = centred(Y)
    tss = float((Z ** 2).sum())
    clean = _cleaner(tss, float((Y ** 2).sum()))
    cores = [rbd_core(m) for m in mats]
    rep_ss, err_ss = (clean(sum(c[k] for c in cores)) for k in ("rss", "ess"))
    df_rep, df_err = e * (r - 1), e * (r - 1) * (g - 1)
    mse = err_ss / df_err
    _require_error(mse, df_err, "the pooled error variation")
    M = Z.mean(axis=2).T                                    # genotype x environment means, grand mean taken off
    gen, env = M.mean(axis=1), M.mean(axis=0)
    env_ss = clean(r * g * float((env ** 2).sum()))
    gen_ss = clean(r * e * float((gen ** 2).sum()))
    GE = M - gen[:, None] - env[None, :] + M.mean()
    ge_ss = clean(r * float((GE ** 2).sum()))
    if ge_ss == 0:
        raise ValueError("The genotypes differ by exactly the same amount in every environment (no genotype x environment "
                         "interaction at all), so there is nothing for AMMI to describe. This usually means a block was "
                         "pasted twice; check the data.")
    err = (mse, df_err)
    entries = [("Environments", e - 1, env_ss, (rep_ss / df_rep, df_rep)), ("Replications within Env.", df_rep, rep_ss, err),
               ("Genotypes", g - 1, gen_ss, err), ("Genotypes x Env.", (g - 1) * (e - 1), ge_ss, err),
               ("Pooled error", df_err, err_ss, None), ("Total", Y.size - 1, tss, None)]
    res = Result(f"AMMI Analysis over {e} environments")
    anova = _anova_rows(entries)
    res.table("Combined ANOVA over environments", ANOVA_COLS, anova)
    p_gen, p_ge = anova[2][5], anova[3][5]
    trial = env_ss + gen_ss + ge_ss
    res.table("Share of the variation among the genotype x environment means", ["Source", "SS", "% of E + G + GE"],
              [[n, s, 100 * s / trial] for n, s in (("Environments (E)", env_ss), ("Genotypes (G)", gen_ss), ("Interaction (GE)", ge_ss))])
    k = min(g, e) - 1
    U, lam, V = _svd(GE)
    U, lam, V = U[:, :k], lam[:k], V[:, :k]
    axes = [f"IPCA{i + 1}" for i in range(k)]
    ax_ss = np.array([clean(r * float(v) ** 2) for v in lam])
    share = 100 * ax_ss / ax_ss.sum()
    rows, ps = [], []
    for i in range(k):
        df = g + e - 1 - 2 * (i + 1)
        F, p = f_test(ax_ss[i] / df, mse, df, df_err)
        ps.append(p)
        rows.append([axes[i], float(lam[i]), df, ax_ss[i], ax_ss[i] / df, F, p, sig_mark(p), share[i], share[:i + 1].sum()])
    res.table("Interaction principal components (Gollob's F test)",
              ["Axis", "Singular value", "df", "SS", "MSS", "F cal.", "p-value", "Sig.", "% of GE SS", "Cumulative %"], rows)
    n_sig = next((i for i, p in enumerate(ps) if p >= 0.05), k)
    G, H = U * np.sqrt(lam), V * np.sqrt(lam)
    gm = float(Y.mean())
    show = min(k, SHOWN_AXES)
    res.table("Genotype means and IPCA scores", ["Genotype", "Mean"] + axes[:show],
              [[names[i], gm + gen[i]] + list(G[i, :show]) for i in range(g)])
    res.table("Environment means and IPCA scores", ["Environment", "Mean"] + axes[:show],
              [[enames[j], gm + env[j]] + list(H[j, :show]) for j in range(e)])
    asv = None
    if ax_ss[1] > 0:
        asv = np.hypot(ax_ss[0] / ax_ss[1] * G[:, 0], G[:, 1])
        ra, rm = stats.rankdata(np.round(asv, 10)), stats.rankdata(-np.round(gen, 10))
        res.table("AMMI stability value (ASV) and ranking",
                  ["Genotype", "Mean", "Rank of mean", "ASV", "Rank of ASV", "Yield stability index (sum of ranks)"],
                  [[names[i], gm + gen[i], rm[i], asv[i], ra[i], ra[i] + rm[i]] for i in np.argsort(asv, kind="stable")])
        res.note("ASV = √[(SS IPCA1 / SS IPCA2 × IPCA1 score)² + (IPCA2 score)²]. A small ASV means the genotype keeps its "
                 "rank from place to place. Rank 1 is the most stable (ASV) or the highest mean. A low yield stability "
                 "index marks a genotype that is both high yielding and stable; a stable genotype can still be a poor one.")
    else:
        res.note("The second axis is zero (IPCA1 describes the whole interaction), so the ASV, which divides by the SS of "
                 "IPCA2, cannot be calculated. Compare the size of the IPCA1 scores instead.", "ASV")
    res.table("SE and C.D. of genotype means over environments", SE_COLS,
              [_se_cd_row("Genotypes (vs pooled error)", math.sqrt(2 * mse / (r * e)), df_err, p_gen)])
    if any(c.ns for c in res.sections[-1]["_raw"][0][3:5]):
        res.note(CD_NOTE, "NS")
    res.chart("biplot", "AMMI1 biplot: mean and IPCA1", {
        "xlabel": "Mean", "ylabel": f"IPCA1 ({share[0]:.1f}% of GE)", "x0": gm, "y0": 0,
        "genotypes": [[names[i], gm + float(gen[i]), float(G[i, 0])] for i in range(g)],
        "environments": [[enames[j], gm + float(env[j]), float(H[j, 0])] for j in range(e)]})
    res.chart("biplot", "AMMI2 biplot: IPCA1 and IPCA2", {
        "xlabel": f"IPCA1 ({share[0]:.1f}% of GE)", "ylabel": f"IPCA2 ({share[1]:.1f}% of GE)", "x0": 0, "y0": 0,
        "equal": True, "vectors": True,
        "genotypes": [[names[i], float(G[i, 0]), float(G[i, 1])] for i in range(g)],
        "environments": [[enames[j], float(H[j, 0]), float(H[j, 1])] for j in range(e)]})
    res.note("Model: mean of genotype i in environment j = grand mean + genotype effect + environment effect + Σ λₙ·γᵢₙ·δⱼₙ + "
             "residual. The interaction is split by singular value decomposition; the scores are the vectors multiplied by √λ. "
             "SS of an axis = r·λ², with Gollob's (1968) df = g + e − 1 − 2n, tested against the pooled error. Environments are "
             "tested against replications within environments; genotypes and the interaction against the pooled error "
             "(environments fixed, as in R's agricolae and metan). The pooled RBD analysis tests genotypes against G x E instead, "
             "which suits environments that are a random sample. The sign of an axis is arbitrary.", "Method")
    res.note((f"The interaction is significant and the first {n_sig} ax{'is is' if n_sig == 1 else 'es are'} significant at 5%, "
              f"which suggests the AMMI{n_sig} model. " if p_ge < 0.05 and n_sig else
              "The interaction is not significant at 5%, so compare the genotypes by their overall means and do not read much into "
              "the biplots. " if p_ge >= 0.05 else "The interaction is significant but no single axis is. ")
             + "AMMI1 biplot: genotypes near the horizontal line (IPCA1 near 0) are stable; those to the right yield more. "
               "A genotype and an environment on the same side of the line suit each other. AMMI2 biplot: genotypes near the "
               "centre are stable; long environment lines mark environments that separate the genotypes well.", "Interpretation")
    res.data("ss", {"env": env_ss, "rep": rep_ss, "gen": gen_ss, "ge": ge_ss, "error": err_ss, "total": tss})
    res.data("axis_ss", ax_ss.tolist())
    res.data("genotype_scores", G.tolist())
    res.data("environment_scores", H.tolist())
    res.data("asv", None if asv is None else asv.tolist())
    return res


# ---------------------------------------------------------------- GGE biplot
def _hull(P: np.ndarray) -> list[int]:
    """Corners of the smallest polygon around the points, anticlockwise (Andrew's monotone chain)."""
    order = sorted(range(len(P)), key=lambda i: (P[i, 0], P[i, 1]))
    eps = 1e-12 * float(np.abs(P).max()) ** 2

    def half(idx):
        out: list[int] = []
        for i in idx:
            while len(out) > 1:
                a, b = P[out[-1]] - P[out[-2]], P[i] - P[out[-2]]
                if a[0] * b[1] - a[1] * b[0] > eps:
                    break
                out.pop()
            out.append(i)
        return out[:-1]
    return half(order) + half(order[::-1])


def gge(envs: list[list[list[float]]], names: list[str] | None = None, env_names: list[str] | None = None) -> Result:
    """envs: one genotypes x replications block per environment, or a single genotypes x environments table of means."""
    mats = _blocks(envs, "GGE biplot")
    Y = mats[0] if len(mats) == 1 else np.column_stack([m.mean(axis=1) for m in mats])
    g, e = Y.shape
    _enough(g, e, "The GGE biplot")
    names, enames = labels("G", g, names), _env_names(env_names, e)
    Z = centred(Y)
    P = Z - Z.mean(axis=0)
    U, lam, V = _svd(P)
    k = min(g - 1, e)
    U, lam, V = U[:, :k], lam[:k], V[:, :k]
    clean = _cleaner(float((Z ** 2).sum()), float((Y ** 2).sum()))
    ss = np.array([clean(float(v) ** 2) for v in lam])
    if ss[0] == 0:
        raise ValueError("The genotypes do not differ in any environment, so there is nothing to plot. Check the data.")
    if ss[1] == 0:
        raise ValueError("The genotypes differ in exactly the same pattern in every environment, so there is no second axis to "
                         "plot. This usually means a column or block was pasted twice; check the data.")
    share = 100 * ss / ss.sum()
    G, H = U * np.sqrt(lam), V * np.sqrt(lam)
    axes = [f"PC{i + 1}" for i in range(k)]
    res = Result(f"GGE Biplot Analysis over {e} environments")
    res.table("Principal components of G + GE (environment-centred means)", ["Axis", "Singular value", "SS", "% of G + GE", "Cumulative %"],
              [[axes[i], float(lam[i]), ss[i], share[i], share[:i + 1].sum()] for i in range(k)])
    res.table("Genotype means and scores", ["Genotype", "Mean", "PC1", "PC2"],
              [[names[i], float(Y[i].mean()), G[i, 0], G[i, 1]] for i in range(g)])
    res.table("Environment means and scores", ["Environment", "Mean", "PC1", "PC2"],
              [[enames[j], float(Y[:, j].mean()), H[j, 0], H[j, 1]] for j in range(e)])
    fitted = G[:, :2] @ H[:, :2].T
    hull = _hull(G[:, :2])
    won = [max(hull, key=lambda i, j=j: fitted[i, j]) for j in range(e)]
    best = Y.argmax(axis=0)
    res.table("Which won where", ["Environment", "Winner on the biplot", "Highest observed mean", "Its mean"],
              [[enames[j], names[won[j]], names[best[j]], float(Y[best[j], j])] for j in range(e)])
    res.table("Sectors of the polygon", ["Corner genotype", "Environments won", "Number"],
              [[names[i], ", ".join(enames[j] for j in range(e) if won[j] == i) or "none", won.count(i)]
               for i in sorted(hull, key=lambda i: (-won.count(i), i))])
    rays = []
    for a, b in zip(hull, hull[1:] + hull[:1]):
        d = G[b, :2] - G[a, :2]
        size = math.hypot(*d)
        rays.append([float(d[1] / size), float(-d[0] / size)])      # outward, at a right angle to the side
    res.chart("biplot", "GGE biplot: which won where", {
        "xlabel": f"PC1 ({share[0]:.1f}%)", "ylabel": f"PC2 ({share[1]:.1f}%)", "x0": 0, "y0": 0, "equal": True,
        "hull": [int(i) for i in hull], "rays": rays,
        "genotypes": [[names[i], float(G[i, 0]), float(G[i, 1])] for i in range(g)],
        "environments": [[enames[j], float(H[j, 0]), float(H[j, 1])] for j in range(e)]})
    res.chart("biplot", "GGE biplot: environments as vectors", {
        "xlabel": f"PC1 ({share[0]:.1f}%)", "ylabel": f"PC2 ({share[1]:.1f}%)", "x0": 0, "y0": 0, "equal": True, "vectors": True,
        "genotypes": [[names[i], float(G[i, 0]), float(G[i, 1])] for i in range(g)],
        "environments": [[enames[j], float(H[j, 0]), float(H[j, 1])] for j in range(e)]})
    res.note(f"The mean of each environment is taken off (environment-centred, not scaled) and the table is split by singular value "
             f"decomposition; what is left is the genotype effect plus the interaction (G + GE). Scores are the vectors multiplied by "
             f"√λ (symmetric scaling). The two axes show {share[:2].sum():.1f}% of G + GE"
             + (", less than 60%, so read the biplot with care." if share[:2].sum() < 60 else ".")
             + " The winners do not depend on the scaling, and the sign of an axis is arbitrary.", "Method")
    res.note("Which won where: the polygon joins the outermost genotypes and the lines from the centre divide the plot into sectors. "
             "In each sector the genotype at the corner is the predicted winner of the environments inside it. Environments whose "
             "winners differ may be separate target regions, if the pattern repeats over years. Environments at a small angle to each "
             "other rank the genotypes alike. A biplot is descriptive: use the AMMI or pooled analysis for the F tests.", "Interpretation")
    res.data("ss", ss.tolist())
    res.data("genotype_scores", G.tolist())
    res.data("environment_scores", H.tolist())
    res.data("hull", [names[i] for i in hull])
    res.data("winners", {enames[j]: names[won[j]] for j in range(e)})
    return res
