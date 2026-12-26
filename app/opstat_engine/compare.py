"""Multiple comparison of means: LSD (C.D.), Duncan's Multiple Range Test, Tukey HSD.

All methods return a letter grouping (means sharing a letter do not differ
significantly), the convention used in agricultural theses.
"""
from __future__ import annotations

import math
import re
import string
from functools import lru_cache

import numpy as np
from scipy import optimize, special, stats

from .common import CD_NOTE, p_text

METHODS = ("lsd", "dmrt", "tukey")

# ---------------------------------------------------------------- studentized range
# scipy.stats.studentized_range.ppf costs ~60-120 ms per call; DMRT needs one per span p, so a
# 50-entry trial took >4 s. The CDF below uses fixed Gauss-Legendre quadrature (z on [-8.5, 8.5],
# s = sqrt(chi2/df) on its own range) and agrees with scipy to <1e-6 relative for df >= 2 and to
# <1e-4 for df = 1, at ~6 ms per quantile.
_GL_X, _GL_W = np.polynomial.legendre.leggauss(160)
_Z = 8.5 * _GL_X
_ZW = 8.5 * _GL_W * np.exp(-_Z * _Z / 2) / math.sqrt(2 * math.pi)
_PHI_Z = special.ndtr(_Z)


def _range_cdf(w, k):
    """P(range of k iid N(0,1) < w) for an array of w."""
    d = _PHI_Z[None, :] - special.ndtr(_Z[None, :] - np.asarray(w, float)[:, None])
    return k * (np.clip(d, 0, 1) ** (k - 1) * _ZW).sum(axis=1)


@lru_cache(maxsize=256)
def _s_nodes(df: float):
    if df > 1e5:
        return None
    if df < 2:  # heavy lower tail: integrate on the chi probability scale
        return stats.chi.ppf((_GL_X + 1) / 2, df) / math.sqrt(df), _GL_W / 2
    lo, hi = stats.chi.ppf([1e-13, 1 - 1e-13], df) / math.sqrt(df)
    s = (hi - lo) / 2 * _GL_X + (hi + lo) / 2
    return s, (hi - lo) / 2 * _GL_W * stats.chi.pdf(s * math.sqrt(df), df) * math.sqrt(df)


def srange_cdf(q: float, k: int, df: float) -> float:
    nodes = _s_nodes(float(df))
    if nodes is None:
        return float(_range_cdf([q], k)[0])
    s, w = nodes
    return float((_range_cdf(q * s, k) * w).sum())


@lru_cache(maxsize=4096)
def srange_ppf(p: float, k: int, df: float) -> float:
    """Quantile of the studentized range distribution (cached across requests)."""
    f = lambda q: srange_cdf(q, k, df) - p
    hi = 10.0
    while f(hi) < 0:
        hi *= 2
    return optimize.brentq(f, 1e-6, hi, xtol=1e-10, rtol=1e-12)


# ---------------------------------------------------------------- Dunnett (multivariate t)
# Exact two-sided Dunnett: with Z0 the standardised control mean, the k treatment-vs-control statistics are
# conditionally independent, W_i = (Z_i - sqrt(r_i) Z0) / sqrt(1 + r_i), r_i = n_i / n_0. Hence
#   P(max|T_i| < d) = E_s E_z0 prod_i [Phi(sqrt(r_i) z0 + d s sqrt(1+r_i)) - Phi(sqrt(r_i) z0 - d s sqrt(1+r_i))]
# with s = sqrt(chi2_df / df). z0 uses Gauss-Hermite (probabilists') nodes, s the fixed Gauss-Legendre rule of
# _s_nodes. No random numbers are involved, so results are deterministic.
_HZ, _HW = np.polynomial.hermite_e.hermegauss(120)
_HW = _HW / math.sqrt(2 * math.pi)


def dunnett_cdf(d: float, ratios, df: float) -> float:
    """P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and `df` error d.f."""
    r = np.asarray(ratios, float)
    nodes = _s_nodes(float(df))
    s, w = nodes if nodes is not None else (np.array([1.0]), np.array([1.0]))
    a = d * s[:, None, None] * np.sqrt(1 + r)[None, None, :]
    m = np.sqrt(r)[None, None, :] * _HZ[None, :, None]
    prod = (special.ndtr(m + a) - special.ndtr(m - a)).prod(axis=2)
    return float(((prod * _HW[None, :]).sum(axis=1) * w).sum())


def dunnett_pvalue(t: float, ratios, df: float) -> float:
    """Two-sided adjusted p-value for an observed |t| statistic."""
    return float(min(1.0, max(0.0, 1.0 - dunnett_cdf(abs(t), ratios, df))))


@lru_cache(maxsize=1024)
def _dunnett_crit(ratios: tuple, df: float, conf: float) -> float:
    f = lambda d: dunnett_cdf(d, ratios, df) - conf
    hi = 4.0
    while f(hi) < 0:
        hi *= 2
    return optimize.brentq(f, 1e-6, hi, xtol=1e-12, rtol=1e-13)


def dunnett_crit(ratios, df: float, conf: float = 0.95) -> float:
    """Two-sided Dunnett critical value d with P(max|T_i| < d) = conf."""
    return _dunnett_crit(tuple(float(x) for x in ratios), float(df), float(conf))


def _letters_for(n: int) -> list[str]:
    """a ... z, A ... Z, then a1 ... Z1, a2 ...: labels that can still be told apart when a mean carries several."""
    base = list(string.ascii_letters)
    return base + [f"{c}{k}" for k in range(1, (n - 1) // len(base) + 1) for c in base]


def group_labels(text: str) -> set[str]:
    """'yzA' -> {y, z, A}; 'Za1' -> {Z, a1}"""
    return set(re.findall(r"[A-Za-z]\d*", text)) or {text}


def critical_values(method: str, k: int, ms_error: float, df_error: float, r: float, alpha: float = 0.05):
    """Return a function crit(p) giving the critical difference for two means that
    are p steps apart (p = 2 for adjacent) in the ordered list."""
    sem = math.sqrt(ms_error / r)
    if method == "lsd":
        cd = stats.t.ppf(1 - alpha / 2, df_error) * math.sqrt(2) * sem
        return lambda p: cd
    if method == "tukey":
        hsd = srange_ppf(1 - alpha, k, float(df_error)) * sem
        return lambda p: hsd
    if method == "dmrt":
        cache: dict[int, float] = {}

        def crit(p: int) -> float:
            if p not in cache:
                # Duncan protection level: (1 - alpha)^(p - 1)
                q = srange_ppf((1 - alpha) ** (p - 1), p, float(df_error))
                cache[p] = float(q * sem)
            return cache[p]
        return crit
    raise ValueError(f"Unknown method {method}")


def letter_groups(means: list[float], crit) -> list[str]:
    """Contiguous-range letter assignment on means sorted in descending order.
    Returns letters aligned to the ORIGINAL order of `means`."""
    k = len(means)
    order = sorted(range(k), key=lambda i: -means[i])
    sm = [means[i] for i in order]
    groups: list[tuple[int, int]] = []
    for i in range(k):
        # the farthest mean whose range with i is not significant: nothing inside that range is declared different
        # (Duncan's rule; with one critical difference for all spans this is simply the first significant gap)
        j = next(j for j in range(k - 1, i - 1, -1) if j == i or sm[i] - sm[j] < crit(j - i + 1))
        if not groups or j > groups[-1][1]:
            groups.append((i, j))
    letters = _letters_for(len(groups))
    sorted_tags = [""] * k
    for g, (a, b) in enumerate(groups):
        for idx in range(a, b + 1):
            sorted_tags[idx] += letters[g]
    out = [""] * k
    for pos, orig in enumerate(order):
        out[orig] = sorted_tags[pos]
    return out


def _absorb(cols):
    """Drop duplicate columns and columns contained in another column."""
    uniq, seen = [], set()
    for c in cols:
        key = c.tobytes()
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    return [c for i, c in enumerate(uniq)
            if not any(j != i and (c <= d).all() and (c != d).any() for j, d in enumerate(uniq))]


def letters_from_significance(means, sig) -> list[str]:
    """Insert-absorb letter display (Piepho 2004) for an arbitrary significance pattern:
    sig[i][j] is True when means i and j differ. Needed when the critical difference varies by
    pair (unequal replication), where contiguous ranges are not guaranteed. Letters are aligned to
    the input order; 'a' marks the group holding the largest mean."""
    k = len(means)
    cols = [np.ones(k, bool)]
    for i in range(k):
        for j in range(i + 1, k):
            if not sig[i][j]:
                continue
            split = []
            for c in cols:
                if c[i] and c[j]:
                    a, b = c.copy(), c.copy()
                    a[i] = False
                    b[j] = False
                    split += [a, b]
                else:
                    split.append(c)
            cols = _absorb(split)
    rank = {idx: pos for pos, idx in enumerate(sorted(range(k), key=lambda i: -means[i]))}
    cols.sort(key=lambda c: sorted(rank[i] for i in np.flatnonzero(c)))
    out = [""] * k
    for letter, c in zip(_letters_for(len(cols)), cols):
        for i in np.flatnonzero(c):
            out[i] += letter
    return out


def _pairwise_significance(method, means, reps, ms_error, df_error, alpha):
    """Unequal replication: pairwise LSD, Tukey-Kramer, or Duncan with Kramer's (1956) extension.
    Returns (sig matrix, info rows, info columns)."""
    k = len(means)
    order = sorted(range(k), key=lambda i: -means[i])
    pos = {idx: p for p, idx in enumerate(order)}
    sed = lambda i, j: math.sqrt(ms_error * (1 / reps[i] + 1 / reps[j]))
    if method == "lsd":
        t = stats.t.ppf(1 - alpha / 2, df_error)
        crit = lambda i, j: t * sed(i, j)
        info = ([["t (two-tailed)", float(t)]], ["Statistic", "Value"])
    elif method == "tukey":
        q = srange_ppf(1 - alpha, k, float(df_error))
        crit = lambda i, j: q / math.sqrt(2) * sed(i, j)
        info = ([["q(k, df)", q]], ["Statistic", "Value"])
    elif method == "dmrt":
        qp = {p: srange_ppf((1 - alpha) ** (p - 1), p, float(df_error)) for p in range(2, k + 1)}
        crit = lambda i, j: qp[abs(pos[i] - pos[j]) + 1] / math.sqrt(2) * sed(i, j)
        info = ([[p, v] for p, v in qp.items()], ["p (means spanned)", "Studentized range q(p, df)"])
    else:
        raise ValueError(f"Unknown method {method}")
    sig = [[False] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1, k):
            sig[i][j] = sig[j][i] = abs(means[i] - means[j]) >= crit(i, j)
    if method == "dmrt":
        # Duncan's rule: no difference is declared inside a range already found non-significant
        for span in range(k, 1, -1):
            for a in range(k - span + 1):
                hi, lo = order[a], order[a + span - 1]
                if not sig[hi][lo]:
                    for x in range(a, a + span):
                        for y in range(x + 1, a + span):
                            sig[order[x]][order[y]] = sig[order[y]][order[x]] = False
    return sig, info


def compare_means(names, means, ms_error, df_error, r, method="lsd", alpha=0.05, reps=None):
    """Return rows [name, mean, group] in descending order of mean, plus crit info.
    `reps` (per-treatment replication) switches to pairwise critical differences when unequal;
    info is then (rows, columns) describing the test statistic instead of critical ranges."""
    method = method.lower()
    order = sorted(range(len(means)), key=lambda i: -means[i])
    if reps is not None and len(set(reps)) > 1:
        sig, info = _pairwise_significance(method, list(means), list(reps), ms_error, df_error, alpha)
        tags = letters_from_significance(list(means), sig)
        return [[names[i], float(means[i]), tags[i]] for i in order], info
    crit = critical_values(method, len(means), ms_error, df_error, r, alpha)
    tags = letter_groups(list(means), crit)
    rows = [[names[i], float(means[i]), tags[i]] for i in order]
    if method == "dmrt":
        info = [[p, crit(p)] for p in range(2, len(means) + 1)]
    else:
        info = [["all", crit(2)]]
    return rows, info


METHOD_LABEL = {"lsd": "LSD / C.D.", "dmrt": "Duncan's Multiple Range Test", "tukey": "Tukey's HSD"}


NOT_SEPARATED = "—"                      # not separated: shown instead of letters


def protect(rows, p, col=2):
    """Protected comparison: when the treatment F test is not significant at 5% the means are not separated, as in
    Indian agricultural theses (C.D. reported as NS); every group shows a dash instead of unprotected letters.
    col is the position of the letters in each row."""
    if p is None or p < 0.05:
        return rows, False
    return [list(r[:col]) + [NOT_SEPARATED] + list(r[col + 1:]) for r in rows], True


def protect_note(res, p, what="Treatments"):
    res.note(f"{what} do not differ significantly in the ANOVA (F test p = {p:.4f}), so the means are not separated: "
             "report the C.D. as NS. Letters from an LSD, DMRT or Tukey test after a non-significant F would be "
             "unprotected comparisons.", "Note")


def unseparated_note(res, effects):
    """One note naming every effect (name, p) whose F test is not significant, for designs with several F tests."""
    ns = [f"{name} (p = {p_text(p)})" for name, p in effects if p is not None and p >= 0.05]
    if ns:
        res.note(f"Not significant in the ANOVA at 5%: {', '.join(ns)}. The means of these effects are not separated: "
                 "report the C.D. as NS. For an interaction this includes the comparisons within each level of the "
                 "other factors. Letters from an LSD, DMRT or Tukey test after a non-significant F would be "
                 "unprotected comparisons.", "Note")


def cd_note(res):
    """Explain NS under the table just added, when any of its C.D. cells shows it."""
    if any(getattr(c, "ns", False) for row in res.sections[-1]["_raw"] for c in row):
        res.note(CD_NOTE, "NS")
