"""Multivariate analyses.

- Partial correlation matrix (each pair controlling for all other variables)
- Principal component analysis on the correlation matrix
- Mahalanobis D² with Tocher's clustering (Rao 1952; Singh & Chaudhary 1985) from replicated data
"""
from __future__ import annotations

import itertools
import math

import numpy as np
from scipy import stats

from .common import Result, centred, clean_ss, fmt_p, labels, sig_mark


def _check_columns(X: np.ndarray, names: list[str], min_n: int):
    k, n = X.shape
    if k < 2:
        raise ValueError("Paste at least two variables (columns).")
    if n < min_n:
        raise ValueError(f"Need at least {min_n} observations (rows) for {k} variables.")
    const = [names[i] for i in range(k) if np.ptp(X[i]) == 0]
    if const:
        raise ValueError(f"{', '.join(const)} {'has' if len(const) == 1 else 'have'} the same value in every row, so "
                         "it carries no information. Remove that column.")




# ---------------------------------------------------------------- partial correlation
def partial_correlation(columns: list[list[float]], names: list[str] | None = None) -> Result:
    X = np.asarray(columns, float)
    k, n = X.shape
    names = labels("X", k, names)
    _check_columns(X, names, k + 1)
    R = np.corrcoef(X)
    if np.linalg.matrix_rank(R) < k:
        raise ValueError("One variable can be calculated exactly from the others (for example a total of other "
                         "columns), so partial correlations are not defined. Drop that variable and try again.")
    Pinv = np.linalg.inv(R)
    d = np.sqrt(np.diag(Pinv))
    PR = -Pinv / np.outer(d, d)
    np.fill_diagonal(PR, 1.0)
    df = n - 2 - (k - 2)
    res = Result("Partial Correlation Matrix")
    pairs, mat = [], [[names[i]] + [""] * k for i in range(k)]
    pmat = [[names[i]] + [""] * k for i in range(k)]
    for i in range(k):
        mat[i][i + 1] = "1"
        for j in range(i + 1, k):
            r = float(np.clip(PR[i, j], -1, 1))
            t = r * math.sqrt(df / max(1e-15, 1 - r * r))
            p = float(2 * stats.t.sf(abs(t), df))
            mat[i][j + 1] = mat[j][i + 1] = r
            pmat[i][j + 1] = pmat[j][i + 1] = fmt_p(p)
            rs = R[i, j]
            ps = float(2 * stats.t.sf(abs(rs * math.sqrt((n - 2) / max(1e-15, 1 - rs * rs))), n - 2))
            pairs.append([f"{names[i]} – {names[j]}", rs, sig_mark(ps), r, t, p, sig_mark(p)])
    res.table("Partial correlation coefficients", [""] + names, mat)
    res.table("p values of the partial correlations", [""] + names, pmat)
    res.table("Pairwise: simple vs partial correlation",
              ["Pair", "Simple r", "Sig.", "Partial r", "t", "p-value", "Sig. (partial)"], pairs)
    res.note(f"Each partial r measures the association of a pair after removing the linear effect of the other "
             f"{k - 2} variable(s): r_ij·rest = −Pᵢⱼ/√(PᵢᵢPⱼⱼ), where P is the inverse of the correlation matrix. "
             f"t = r√(df/(1 − r²)) with df = n − 2 − (k − 2) = {df} (n = {n}, k = {k}).")
    res.data("PR", PR.tolist())
    res.data("df", df)
    return res


# ---------------------------------------------------------------- PCA
def pca(columns: list[list[float]], names: list[str] | None = None, scores: bool = False) -> Result:
    X = np.asarray(columns, float)
    k, n = X.shape
    names = labels("X", k, names)
    _check_columns(X, names, 3)
    R = np.corrcoef(X)
    vals, vecs = np.linalg.eigh(R)
    order = np.argsort(vals)[::-1]
    vals, vecs = np.clip(vals[order], 0, None), vecs[:, order]
    # sign convention: the largest |coefficient| of each eigenvector is positive
    flip = np.sign(vecs[np.abs(vecs).argmax(axis=0), range(k)])
    vecs = vecs * np.where(flip == 0, 1, flip)
    m = min(k, n - 1)                     # components with non-trivial variance
    vals, vecs = vals[:m], vecs[:, :m]
    pcs = [f"PC{i + 1}" for i in range(m)]
    pct = vals / k * 100
    res = Result("Principal Component Analysis (correlation matrix)")
    res.table("Eigenvalues and variance explained",
              ["Component", "Eigenvalue", "Variance (%)", "Cumulative (%)", "Retained (λ > 1)"],
              [[pcs[i], vals[i], pct[i], pct[:i + 1].sum(), bool(vals[i] > 1)] for i in range(m)])
    res.table("Eigenvectors (coefficients of standardised variables)", ["Variable"] + pcs,
              [[names[j]] + list(vecs[j]) for j in range(k)])
    load = vecs * np.sqrt(vals)
    keep = max(1, int((vals > 1).sum()))
    res.table("Loadings (correlation of each variable with the component)",
              ["Variable"] + pcs + [f"Communality (first {keep} PC{'s' if keep > 1 else ''})"],
              [[names[j]] + list(load[j]) + [float((load[j, :keep] ** 2).sum())] for j in range(k)])
    res.note(f"Kaiser criterion: retain components with eigenvalue > 1 — here {int((vals > 1).sum())} "
             f"component(s), explaining {pct[vals > 1].sum():.4f}% of the total variance. The analysis uses the "
             "correlation matrix (variables standardised to mean 0, SD 1), so variables measured in different "
             "units contribute equally; the eigenvalues sum to the number of variables. A variable with a large "
             "absolute loading (≈ |0.6| or more) is strongly represented by that component. The sign of a "
             "component is arbitrary.")
    Z = (X - X.mean(axis=1, keepdims=True)) / X.std(axis=1, ddof=1, keepdims=True)
    S = Z.T @ vecs
    if scores:
        res.table("Principal component scores (standardised data × eigenvectors)", ["Observation"] + pcs,
                  [[f"Obs {i + 1}"] + list(S[i]) for i in range(n)])
        res.data("scores", S.tolist())
    if m >= 3:
        res.chart("scatter3d", "Observations on the first three components (drag to rotate)", {
            "xlabel": f"PC1 ({pct[0]:.1f}%)", "ylabel": f"PC2 ({pct[1]:.1f}%)", "zlabel": f"PC3 ({pct[2]:.1f}%)",
            "points": [{"x": float(S[i, 0]), "y": float(S[i, 1]), "z": float(S[i, 2]), "label": f"Obs {i + 1}"}
                       for i in range(n)],
            "vectors": [{"label": names[j], "x": float(load[j, 0]), "y": float(load[j, 1]), "z": float(load[j, 2])}
                        for j in range(k)]})
    res.data("eigenvalues", vals.tolist())
    res.data("vectors", vecs.tolist())
    return res


# ---------------------------------------------------------------- Mahalanobis D² + Tocher
def tocher(D2: np.ndarray):
    """Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ).
    θ = maximum over genotypes of the smallest D² to any other genotype. A cluster starts from the closest
    remaining pair; the genotype with the smallest average D² to the current members is added while that average
    (the increase in total D² per new pair) does not exceed θ. Checked against the worked example of Vasconcelos et
    al. (2007), Pesq. agropec. bras. 42: 1421-1428; same rule as R biotools::tocher."""
    n = D2.shape[0]
    off = D2 + np.diag(np.full(n, np.inf))
    theta = float(off.min(axis=1).max())
    left = list(range(n))
    clusters = []
    while left:
        if len(left) == 1:
            clusters.append([left.pop()])
            break
        sub = off[np.ix_(left, left)]
        a, b = np.unravel_index(np.argmin(sub), sub.shape)
        if sub[a, b] > theta * (1 + 1e-12):     # no pair can start a cluster: the rest are solitary
            clusters += [[g] for g in left]
            break
        cl = [left[a], left[b]]
        rest = [g for g in left if g not in cl]
        while rest:
            avg = [D2[g, cl].mean() for g in rest]
            g = rest[int(np.argmin(avg))]
            if min(avg) > theta * (1 + 1e-12):
                break
            cl.append(g)
            rest.remove(g)
        clusters.append(sorted(cl))
        left = [g for g in left if g not in cl]
    return clusters, theta


def mahalanobis_d2(traits: list[list[list[float]]], names: list[str] | None = None,
                   genotype_names: list[str] | None = None) -> Result:
    """traits: one genotypes x replications matrix per character (RBD)."""
    mats = [np.asarray(m, float) for m in traits]
    k = len(mats)
    if k < 2:
        raise ValueError("D² analysis needs at least two characters (one block per character).")
    t, r = mats[0].shape
    if any(m.shape != (t, r) for m in mats):
        raise ValueError("Every character block must have the same number of genotypes (rows) and replications.")
    if t < 3 or r < 2:
        raise ValueError("Need at least 3 genotypes and 2 replications.")
    dfe = (t - 1) * (r - 1)
    if dfe <= k:
        raise ValueError(f"Too few genotypes or replications for {k} characters: D² needs (genotypes − 1) × "
                         f"(replications − 1) = {dfe} to be larger than the number of characters. Add genotypes or "
                         "replications, or use fewer characters.")
    names = labels("X", k, names)
    gnames = labels("G", t, genotype_names)
    # Work on centred data, each character divided by its error SD: neither the origin nor the units of a character
    # can then change D², Wilks' Λ or the check for characters that carry no information of their own.
    cen = [centred(m) for m in mats]
    R = [c - c.mean(axis=1, keepdims=True) - c.mean(axis=0) + c.mean() for c in cen]        # RBD residuals
    ess = [clean_ss((e ** 2).sum(), (c ** 2).sum(), (m ** 2).sum()) for e, c, m in zip(R, cen, mats)]
    sd = np.sqrt(np.array(ess) / dfe)
    if sd.min() > 0:
        Rs = np.column_stack([e.ravel() / s for e, s in zip(R, sd)])
        Es = Rs.T @ Rs / dfe                                   # error correlation matrix
    if sd.min() == 0 or np.linalg.eigvalsh(Es).min() <= 1e-12:
        raise ValueError("A character has no variation between replications, or can be calculated exactly from the "
                         "other characters. Drop that character and try again.")
    E = Es * np.outer(sd, sd)
    M = np.column_stack([m.mean(axis=1) for m in mats])       # t x k genotype means
    Ms = np.column_stack([c.mean(axis=1) for c in cen]) / sd  # centred, in error SD units
    L = np.linalg.cholesky(Es)                                 # pivotal condensation: E = L L'
    Y = np.linalg.solve(L, Ms.T).T                             # uncorrelated (transformed) means
    diff = Y[:, None, :] - Y[None, :, :]
    D2 = (diff ** 2).sum(axis=2)
    res = Result("Mahalanobis D² Analysis with Tocher's Clustering")

    # Wilks' Λ test of the genotype differences on all characters jointly
    Mc = Ms - Ms.mean(axis=0)
    Mg = r * Mc.T @ Mc
    Se = Es * dfe
    lam = float(np.linalg.det(Se) / np.linalg.det(Se + Mg))
    v = (t - 1)
    chi = -(dfe + v - (k + v + 1) / 2) * math.log(lam)
    pw = float(stats.chi2.sf(chi, k * v))
    res.table("Test of significance of genotype differences (Wilks' Λ, Bartlett's V)",
              ["Wilks' Λ", "V (χ²)", "df", "p-value", "Sig."], [[lam, chi, k * v, pw, sig_mark(pw)]])

    clusters, theta = tocher(D2)
    order = [g for c in clusters for g in c]
    res.table("Composition of Tocher clusters", ["Cluster", "Number of genotypes", "Genotypes"],
              [[f"Cluster {i + 1}", len(c), ", ".join(gnames[g] for g in c)] for i, c in enumerate(clusters)])
    nc = len(clusters)
    avg = np.zeros((nc, nc))
    for a in range(nc):
        for b in range(a, nc):
            if a == b:
                ca = clusters[a]
                avg[a, a] = D2[np.ix_(ca, ca)][np.triu_indices(len(ca), 1)].mean() if len(ca) > 1 else 0.0
            else:
                avg[a, b] = avg[b, a] = D2[np.ix_(clusters[a], clusters[b])].mean()
    cl = [f"Cluster {i + 1}" for i in range(nc)]
    res.table("Average intra- (diagonal) and inter-cluster D² values", ["Cluster"] + cl,
              [[cl[a]] + [avg[a, b] if b >= a else "" for b in range(nc)] for a in range(nc)])
    res.table("Average intra- (diagonal) and inter-cluster distances D = √D²", ["Cluster"] + cl,
              [[cl[a]] + [math.sqrt(avg[a, b]) if b >= a else "" for b in range(nc)] for a in range(nc)])
    res.table("Cluster means", ["Cluster"] + names,
              [[cl[a]] + list(M[clusters[a]].mean(axis=0)) for a in range(nc)]
              + [["Grand mean"] + list(M.mean(axis=0))])

    # contribution of each character: how often it ranks first among the D² components of a pair
    first = np.zeros(k, int)
    for i, j in itertools.combinations(range(t), 2):
        first[int(np.argmax(diff[i, j] ** 2))] += 1
    npairs = t * (t - 1) // 2
    res.table("Contribution of each character towards divergence",
              ["Character", "Times ranked 1st", "Contribution (%)"],
              [[names[c], int(first[c]), first[c] / npairs * 100] for c in range(k)])
    res.table("D² values between genotypes", ["Genotype"] + [gnames[g] for g in order],
              [[gnames[a]] + [D2[a, b] if order.index(b) > order.index(a) else "" for b in order] for a in order])
    res.note(f"D²ᵢⱼ = (x̄ᵢ − x̄ⱼ)' E⁻¹ (x̄ᵢ − x̄ⱼ), where x̄ are genotype mean vectors and E is the pooled error "
             f"variance-covariance matrix (plot basis) from the RBD analysis of covariance on {dfe} df. The "
             "computation uses pivotal condensation (Cholesky factor of E, characters in the order given) to "
             "obtain uncorrelated variables, so D² is a simple sum of squared differences. Tocher's method "
             f"(Rao 1952): threshold θ = largest of the minimum D² values of each genotype = {theta:.4f}; a "
             "genotype joins a cluster while its average D² to the genotypes already in it is ≤ θ. Contribution (Singh & "
             "Chaudhary 1985): for each of the "
             f"{npairs} genotype pairs, the character with the largest transformed squared difference is ranked 1st.")
    res.data("D2", D2.tolist())
    res.data("clusters", clusters)
    res.data("theta", theta)
    res.data("E", E.tolist())
    res.data("first", first.tolist())
    return res
