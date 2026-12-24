"""Non-parametric (distribution-free) tests.

- Mann-Whitney U test (two independent samples)
- Wilcoxon signed-rank test (paired samples)
- Kruskal-Wallis H test (k independent samples, unequal sizes allowed)
- Friedman test (treatments x blocks, i.e. a non-parametric RBD)

Statistics and normal approximations are computed from rank formulas with the usual tie
corrections; exact p-values (small samples without ties) come from the exact permutation
distribution, counted by dynamic programming.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .basic import paired_diff
from .common import Result, labels, sig_mark


# ---------------------------------------------------------------- helpers
def _ties(x: np.ndarray) -> float:
    """Σ (t³ − t) over groups of tied values."""
    _, t = np.unique(x, return_counts=True)
    return float((t ** 3 - t).sum())


def _signed_rank_counts(n: int) -> np.ndarray:
    """Number of subsets of {1..n} with each possible sum (exact null distribution of W+)."""
    c = np.zeros(n * (n + 1) // 2 + 1)
    c[0] = 1
    for k in range(1, n + 1):
        c[k:] = c[k:] + c[:-k].copy()
    return c


def _mann_whitney_counts(n1: int, n2: int) -> np.ndarray:
    """Exact null distribution (counts) of U for sample sizes n1, n2."""
    # f[j] holds the count array for (i, j); recursion f(i, j, u) = f(i-1, j, u-j) + f(i, j-1, u)
    f = [np.ones(1) for _ in range(n2 + 1)]
    for i in range(1, n1 + 1):
        g = [np.ones(1)]
        for j in range(1, n2 + 1):
            a = np.zeros(i * j + 1)
            a[j:j + len(f[j])] += f[j]
            a[:len(g[j - 1])] += g[j - 1]
            g.append(a)
        f = g
    return f[n2]


def _exact_two_sided(counts: np.ndarray, stat_min: float) -> float:
    """Two-sided exact p = 2·P(S ≤ observed smaller statistic), capped at 1 (symmetric null)."""
    k = int(math.floor(stat_min + 1e-9))
    return min(1.0, 2 * counts[:k + 1].sum() / counts.sum())


def _clean(x, what: str, min_n: int = 1) -> np.ndarray:
    a = np.asarray(x, float)
    if len(a) < min_n:
        raise ValueError(f"{what} needs at least {min_n} observations.")
    return a


# ---------------------------------------------------------------- Mann-Whitney
def mann_whitney(x: list[float], y: list[float], names: list[str] | None = None) -> Result:
    x, y = _clean(x, "Group 1", 2), _clean(y, "Group 2", 2)
    names = labels("Group ", 2, names)
    n1, n2 = len(x), len(y)
    N = n1 + n2
    allv = np.r_[x, y]
    rk = stats.rankdata(allv)
    R1, R2 = rk[:n1].sum(), rk[n1:].sum()
    U1 = R1 - n1 * (n1 + 1) / 2
    U2 = n1 * n2 - U1
    U = min(U1, U2)
    tie = _ties(allv)
    var = n1 * n2 / 12 * ((N + 1) - tie / (N * (N - 1)))
    if var <= 0:
        raise ValueError("All observations are identical; the test cannot be computed.")
    mu = n1 * n2 / 2
    z = max(abs(U1 - mu) - 0.5, 0) / math.sqrt(var)
    p_norm = float(2 * stats.norm.sf(z))
    exact = tie == 0 and max(n1, n2) <= 20
    p_exact = _exact_two_sided(_mann_whitney_counts(n1, n2), U) if exact else None
    p = p_exact if exact else p_norm
    res = Result("Mann-Whitney U test (two independent samples)")
    res.table("Groups", ["Group", "N", "Median", "Mean", "Rank sum", "Mean rank"],
              [[names[0], n1, float(np.median(x)), x.mean(), R1, R1 / n1],
               [names[1], n2, float(np.median(y)), y.mean(), R2, R2 / n2]])
    res.table("Result", ["U₁", "U₂", "U (smaller)", "Z (normal approx.)", "p (normal approx.)",
                         "p (exact)", "Sig."],
              [[U1, U2, U, z, p_norm, p_exact if exact else "—", sig_mark(p)]])
    res.note("U₁ = R₁ − n₁(n₁+1)/2. Normal approximation: Z = (|U₁ − n₁n₂/2| − 0.5)/σ_U with the tie "
             "correction σ²_U = n₁n₂/12·[(N+1) − Σ(t³−t)/(N(N−1))]. "
             + ("Sig. uses the exact two-sided p (no ties, n ≤ 20)." if exact else
                "Sig. uses the normal approximation (ties present or n > 20)."))
    res.data("U1", float(U1))
    res.data("z", z)
    res.data("p_norm", p_norm)
    res.data("p_exact", p_exact)
    return res


# ---------------------------------------------------------------- Wilcoxon signed rank
def wilcoxon_signed_rank(x: list[float], y: list[float], names: list[str] | None = None) -> Result:
    x, y = _clean(x, "Column 1", 2), _clean(y, "Column 2", 2)
    if len(x) != len(y):
        raise ValueError("Paired data need the same number of values in both columns.")
    names = labels("Column ", 2, names)
    d = paired_diff(x, y)
    nz = d[d != 0]
    n = len(nz)
    if n == 0:
        raise ValueError("All differences are zero; the test cannot be computed.")
    rk = stats.rankdata(np.abs(nz))
    Wp, Wm = rk[nz > 0].sum(), rk[nz < 0].sum()
    T = min(Wp, Wm)
    tie = _ties(np.abs(nz))
    mu = n * (n + 1) / 4
    var = n * (n + 1) * (2 * n + 1) / 24 - tie / 48
    z = max(abs(Wp - mu) - 0.5, 0) / math.sqrt(var) if var > 0 else 0.0
    p_norm = float(2 * stats.norm.sf(z))
    exact = tie == 0 and n <= 25
    p_exact = _exact_two_sided(_signed_rank_counts(n), T) if exact else None
    p = p_exact if exact else p_norm
    res = Result("Wilcoxon signed-rank test (paired samples)")
    res.table("Samples", ["Sample", "N", "Median", "Mean"],
              [[names[0], len(x), float(np.median(x)), x.mean()], [names[1], len(y), float(np.median(y)), y.mean()],
               ["Difference (1 − 2)", len(d), float(np.median(d)), d.mean()]])
    res.table("Ranks", ["Ranks", "N", "Mean rank", "Sum of ranks"],
              [["Positive differences", int((nz > 0).sum()), Wp / max(1, (nz > 0).sum()), Wp],
               ["Negative differences", int((nz < 0).sum()), Wm / max(1, (nz < 0).sum()), Wm],
               ["Ties (zero differences, dropped)", len(d) - n, None, None]])
    res.table("Result", ["W+", "W−", "T (smaller)", "n (non-zero)", "Z (normal approx.)", "p (normal approx.)",
                         "p (exact)", "Sig."],
              [[Wp, Wm, T, n, z, p_norm, p_exact if exact else "—", sig_mark(p)]])
    res.note("Zero differences are dropped (Wilcoxon's method); tied |differences| receive average ranks. "
             "Z = (|W+ − n(n+1)/4| − 0.5)/σ with σ² = n(n+1)(2n+1)/24 − Σ(t³−t)/48. "
             + ("Sig. uses the exact two-sided p (no ties, n ≤ 25)." if exact else
                "Sig. uses the normal approximation (ties present or n > 25)."))
    res.data("Wp", float(Wp))
    res.data("z", z)
    res.data("p_norm", p_norm)
    res.data("p_exact", p_exact)
    return res


# ---------------------------------------------------------------- Kruskal-Wallis
def kruskal_wallis(groups: list[list[float]], names: list[str] | None = None) -> Result:
    data = [_clean(g, "Each group") for g in groups]
    k = len(data)
    if k < 2:
        raise ValueError("Kruskal-Wallis needs at least two groups (columns).")
    names = labels("G", k, names)
    allv = np.concatenate(data)
    N = len(allv)
    rk = stats.rankdata(allv)
    idx = np.cumsum([0] + [len(g) for g in data])
    R = [rk[idx[i]:idx[i + 1]].sum() for i in range(k)]
    H0 = 12 / (N * (N + 1)) * sum(Ri ** 2 / len(g) for Ri, g in zip(R, data)) - 3 * (N + 1)
    C = 1 - _ties(allv) / (N ** 3 - N)
    if C <= 0:
        raise ValueError("All observations are identical; the test cannot be computed.")
    H = H0 / C
    p = float(stats.chi2.sf(H, k - 1))
    res = Result("Kruskal-Wallis H test (k independent samples)")
    res.table("Groups", ["Group", "N", "Median", "Mean", "Rank sum", "Mean rank"],
              [[nm, len(g), float(np.median(g)), g.mean(), Ri, Ri / len(g)] for nm, g, Ri in zip(names, data, R)])
    res.table("Result", ["H (uncorrected)", "Tie correction C", "H (corrected)", "df", "p-value", "Sig."],
              [[H0, C, H, k - 1, p, sig_mark(p)]])
    res.note("H = [12/(N(N+1))·Σ Rᵢ²/nᵢ − 3(N+1)] / C, C = 1 − Σ(t³−t)/(N³−N); compared with χ² on k − 1 df. "
             "A significant H means at least one group tends to give larger values than the others.")
    if min(len(g) for g in data) < 5:
        res.note("Some groups have fewer than 5 observations; the χ² approximation is rough.", "Warning")
    res.data("H", H)
    res.data("p", p)
    return res


# ---------------------------------------------------------------- Friedman
def friedman(matrix: list[list[float]], names: list[str] | None = None) -> Result:
    """matrix: rows = treatments, columns = blocks (replications)."""
    Y = np.asarray(matrix, float)
    t, b = Y.shape
    if t < 2 or b < 2:
        raise ValueError("Friedman test needs at least 2 treatments (rows) and 2 blocks (columns).")
    names = labels("T", t, names)
    rk = np.column_stack([stats.rankdata(Y[:, j]) for j in range(b)])  # rank within each block
    R = rk.sum(axis=1)
    chi0 = 12 / (b * t * (t + 1)) * (R ** 2).sum() - 3 * b * (t + 1)
    C = 1 - sum(_ties(Y[:, j]) for j in range(b)) / (b * t * (t * t - 1))
    if C <= 0:
        raise ValueError("Every block has all values tied; the test cannot be computed.")
    chi = chi0 / C
    p = float(stats.chi2.sf(chi, t - 1))
    W = chi / (b * (t - 1))
    res = Result("Friedman test (treatments x blocks)")
    res.table("Treatments", ["Treatment", "Median", "Mean", "Rank sum", "Mean rank"],
              [[nm, float(np.median(Y[i])), Y[i].mean(), R[i], R[i] / b] for i, nm in enumerate(names)])
    res.table("Result", ["χ²r (uncorrected)", "Tie correction", "χ²r (corrected)", "df", "p-value", "Sig.",
                         "Kendall's W"], [[chi0, C, chi, t - 1, p, sig_mark(p), W]])
    res.note(f"Values are ranked within each of the {b} blocks. χ²r = 12/(b·t(t+1))·Σ Rᵢ² − 3b(t+1), divided by "
             "the tie correction 1 − Σ(t³−t)/(b·t(t²−1)); compared with χ² on t − 1 df. Kendall's coefficient of "
             "concordance W = χ²r / (b(t − 1)) ranges from 0 (no agreement among blocks) to 1.")
    res.data("chi", chi)
    res.data("p", p)
    return res
