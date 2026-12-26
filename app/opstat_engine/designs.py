"""Analysis of experimental designs used in agricultural field research.

Implemented: CRD (equal/unequal replication), RBD, Latin Square, factorial RBD/CRD
(any number of factors, balanced), Split Plot (RBD main plots), Strip Plot,
pooled RBD over environments, augmented RBD (Federer 1956), missing plot technique for RBD and
Latin square (Yates).

Every analysis reports ANOVA, means, SE(m), SE(d), C.D. at 5% and 1%, and C.V.(%),
in the style of Indian agricultural theses.
"""
from __future__ import annotations

import itertools
import math
import re

import numpy as np
from scipy import stats

from .assumptions import add_assumption_checks, tukey_nonadditivity
from .common import Cd, Result, centred, clean_ss, f_test, fmt, labels, sig_mark, t_crit
from .compare import (
    METHOD_LABEL,
    cd_note,
    compare_means,
    letter_groups,
    protect,
    protect_note,
    srange_cdf,
    srange_ppf,
    unseparated_note,
)


# ---------------------------------------------------------------- helpers
def natural_key(s: str):
    """Sort 'T2' before 'T10'."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def _require_error(mse, dfe, which="the error variation"):
    """F, SE and C.D. need a positive error mean square. `which` names the error term in designs with several."""
    if dfe < 1:
        raise ValueError("There is nothing left to estimate the experimental error from: each treatment has only one "
                         "value. At least one treatment needs two or more replications.")
    if mse <= 0:
        raise ValueError(f"The replications agree perfectly ({which} is zero), so F, SE and C.D. cannot "
                         "be calculated. This usually means the same numbers were pasted twice or a column was copied; "
                         "check the data.")


def _require_layout(levels, reps):
    if min(levels) < 2 or reps < 2:
        raise ValueError("Each factor needs at least 2 levels, and the data needs at least 2 replications (columns).")


def _cleaner(tss, raw):
    """clean_ss for every sum of squares of one table: tss = total SS, raw = the uncorrected sum of y²."""
    return lambda ss: clean_ss(ss, tss, raw)


def _p_of(ss, df, err):
    """The p value of an effect tested against err = (error MS, error df)."""
    return f_test(ss / df, err[0], df, err[1])[1] if df > 0 else float("nan")


def _anova_rows(entries, error_key="Error"):
    """entries: list of (source, df, ss, error_tuple|None) where error_tuple=(ms_err, df_err)."""
    rows = []
    for src, df, ss, err in entries:
        ms = ss / df if df > 0 else float("nan")
        if err is not None:
            F, p = f_test(ms, err[0], df, err[1])
            rows.append([src, df, ss, ms, F, p, sig_mark(p)])
        else:
            rows.append([src, df, ss, ms if src != "Total" else None, None, None, None])
    return rows


ANOVA_COLS = ["Source of variation", "df", "SS", "MSS", "F cal.", "p-value", "Sig."]


def _cd_cells(sed, df, p):
    """C.D. at 5% and 1%; each shows NS when the F test it belongs to (p) is not significant at that level."""
    return [Cd(t_crit(0.05, df) * sed, p, 0.05), Cd(t_crit(0.01, df) * sed, p, 0.01)]


def _se_cd_row(label, sed, df, p):
    return [label, sed / math.sqrt(2), sed] + _cd_cells(sed, df, p) + [df]


def _weighted_row(label, sed, terms, p):
    """A comparison that mixes error terms: the C.D. uses the weighted t of (weight, error MS, error df) terms."""
    return [label, sed / math.sqrt(2), sed, Cd(_weighted_t_n(0.05, terms) * sed, p, 0.05),
            Cd(_weighted_t_n(0.01, terms) * sed, p, 0.01), "weighted t"]


SE_COLS = ["Comparison", "SE(m) ±", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"]


def treatment_p(res) -> float | None:
    """The p value of the Treatments row of the latest ANOVA table in res (None when there is none)."""
    for sec in reversed(res.sections):
        if sec.get("type") == "table" and "ANOVA" in sec.get("heading", ""):
            for row in sec["_raw"]:                          # unrounded: 0.04996 is significant
                if str(row[0]).strip() == "Treatments" and len(row) > 5:
                    try:
                        p = float(row[5])
                    except (TypeError, ValueError):
                        return None
                    return None if math.isnan(p) else p
            return None
    return None


def _add_comparison(res, names, means, mse, dfe, r, method, reps=None, label="Treatment"):
    if not method or method == "none":
        return
    rows, info = compare_means(names, means, mse, dfe, r, method, reps=reps)
    p = treatment_p(res)
    rows, ns = protect(rows, p)
    unequal = reps is not None and len(set(reps)) > 1
    title = {"tukey": "Tukey-Kramer", "dmrt": "DMRT (Kramer's extension)", "lsd": "pairwise LSD"}[method] if unequal \
        else METHOD_LABEL[method]
    res.table(f"Mean comparison — {title} (α = 0.05)", [label, "Mean", "Group"], rows)
    if unequal:
        res.table("Test statistic (critical difference = statistic × SE(d) of each pair"
                  + (" / √2" if method != "lsd" else "") + ")", info[1], info[0])
    elif method == "dmrt":
        res.table("DMRT critical ranges", ["p (means spanned)", "Critical range"], info)
    if ns:
        protect_note(res, p)
    else:
        res.note("Means sharing a common letter do not differ significantly at 5%.")


# ---------------------------------------------------------------- CRD
def crd(groups: list[list[float]], names: list[str] | None = None, method: str = "lsd") -> Result:
    """groups: one list of observations per treatment (unequal replication allowed)."""
    names = labels("T", len(groups), names)
    data = [np.asarray(g, float) for g in groups]
    t = len(data)
    if t < 2:
        raise ValueError("There is only one treatment; at least 2 are needed for a comparison.")
    n_i = np.array([len(g) for g in data])
    N = n_i.sum()
    GT = sum(g.sum() for g in data)
    shift = GT / N
    zd = [g - shift for g in data]                 # centred values: see common.centred
    CF = sum(z.sum() for z in zd) ** 2 / N
    raw = sum((g ** 2).sum() for g in data)
    tss = sum((z ** 2).sum() for z in zd) - CF
    clean = _cleaner(tss, raw)
    trss = clean(sum(z.sum() ** 2 / len(z) for z in zd) - CF)
    ess = clean(tss - trss)
    dft, dfe = t - 1, N - t
    _require_error(ess, dfe)
    mse = ess / dfe
    p = _p_of(trss, dft, (mse, dfe))
    res = Result("Completely Randomized Design (CRD)")
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Treatments", dft, trss, (mse, dfe)),
        ("Error", dfe, ess, None),
        ("Total", N - 1, tss, None),
    ]))
    means = [g.mean() for g in data]
    res.table("Treatment means", ["Treatment", "Replications", "Mean", "SE(m)"],
              [[nm, int(k), m, math.sqrt(mse / k)] for nm, k, m in zip(names, n_i, means)])
    gm = GT / N
    equal = len(set(n_i)) == 1
    if equal:
        r = n_i[0]
        sed = math.sqrt(2 * mse / r)
        res.table("SE and C.D.", SE_COLS, [_se_cd_row("Treatments", sed, dfe, p)])
        r_eff = r
    else:
        rows = []
        for i, j in itertools.combinations(range(t), 2):
            sed = math.sqrt(mse * (1 / n_i[i] + 1 / n_i[j]))
            rows.append([f"{names[i]} vs {names[j]}", sed] + _cd_cells(sed, dfe, p) + [abs(means[i] - means[j])])
        res.table("Pairwise SE(d) and C.D. (unequal replication)",
                  ["Pair", "SE(d)", "C.D. (5%)", "C.D. (1%)", "|Difference|"], rows)
        r_eff = t / (1 / n_i).sum()
    cd_note(res)
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    add_assumption_checks(res, np.concatenate([g - g.mean() for g in data]), data)
    _add_comparison(res, names, means, mse, dfe, r_eff, method, reps=[int(k) for k in n_i])
    res.data("mse", mse)
    res.data("F", trss / dft / mse)
    return res


# ---------------------------------------------------------------- RBD
def rbd_core(Y: np.ndarray):
    t, r = Y.shape
    if t < 2:
        raise ValueError("There is only one treatment; at least 2 are needed for a comparison.")
    _require_error(1.0, r - 1)
    GT = Y.sum()
    Z = centred(Y)
    CF = Z.sum() ** 2 / (t * r)
    raw = (Y ** 2).sum()
    tss = (Z ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    rss = clean((Z.sum(axis=0) ** 2).sum() / t - CF)
    trss = clean((Z.sum(axis=1) ** 2).sum() / r - CF)
    ess = clean(tss - rss - trss)
    dfe = (t - 1) * (r - 1)
    return dict(t=t, r=r, GT=GT, CF=GT ** 2 / (t * r), tss=tss, rss=rss, trss=trss, ess=ess, dfe=dfe, mse=ess / dfe,
                mst=trss / (t - 1), msr=rss / (r - 1))


def rbd(matrix: list[list[float]], names: list[str] | None = None, method: str = "lsd") -> Result:
    """matrix: rows = treatments, columns = replications (blocks)."""
    Y = np.asarray(matrix, float)
    c = rbd_core(Y)
    t, r = c["t"], c["r"]
    _require_error(c["mse"], c["dfe"])
    names = labels("T", t, names)
    res = Result("Randomized Block Design (RBD)")
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Replications", r - 1, c["rss"], (c["mse"], c["dfe"])),
        ("Treatments", t - 1, c["trss"], (c["mse"], c["dfe"])),
        ("Error", c["dfe"], c["ess"], None),
        ("Total", t * r - 1, c["tss"], None),
    ]))
    means = Y.mean(axis=1)
    res.table("Treatment means", ["Treatment", "Total", "Mean"], [[nm, s, m] for nm, s, m in zip(names, Y.sum(axis=1), means)])
    sed = math.sqrt(2 * c["mse"] / r)
    p = _p_of(c["trss"], t - 1, (c["mse"], c["dfe"]))
    res.table("SE and C.D.", SE_COLS, [_se_cd_row("Treatments", sed, c["dfe"], p)])
    cd_note(res)
    gm = c["GT"] / (t * r)
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS", "Treatment effect"],
              [[gm, math.sqrt(c["mse"]) / gm * 100, c["mse"], "Significant" if p < 0.05 else "Non-significant"]])
    # relative efficiency of RBD over CRD
    re = ((r - 1) * c["msr"] + r * (t - 1) * c["mse"]) / ((t * r - 1) * c["mse"]) * 100
    res.note(f"Relative efficiency of RBD over CRD = {re:.4f} %")
    fitted = means[:, None] + Y.mean(axis=0)[None, :] - Y.mean()
    add_assumption_checks(res, Y - fitted, list(Y), tukey_nonadditivity(Y))
    _add_comparison(res, names, list(means), c["mse"], c["dfe"], r, method)
    res.data("core", {k: float(v) for k, v in c.items()})
    return res


# ---------------------------------------------------------------- Latin square
def _latin_layout(Y, treatments):
    """(labels, grid of label numbers) of a Latin square, checked: m x m, each treatment once per row and column."""
    m = Y.shape[0]
    if Y.shape != (m, m) or len(treatments) != m or any(len(row) != m for row in treatments):
        raise ValueError("A Latin square has as many rows as columns (e.g. 4 × 4). Paste a square grid of values, and "
                         "a grid of treatment letters of the same size in the second box.")
    if m < 3:
        raise ValueError(f"A {m} × {m} Latin square leaves nothing to estimate the error from; at least 3 × 3 is needed.")
    grid = [[str(x).strip() for x in row] for row in treatments]
    labs = sorted({x for row in grid for x in row}, key=natural_key)
    if len(labs) != m:
        raise ValueError(f"A {m} × {m} Latin square has {m} treatments, but the treatment grid has {len(labs)} "
                         f"different letters ({', '.join(labs[:8])}). Check the treatment letters.")
    for what, lines in (("row", grid), ("column", list(zip(*grid)))):
        for i, line in enumerate(lines, 1):
            twice = next((x for x in line if line.count(x) > 1), None)
            if twice is not None:
                raise ValueError("Each treatment label must occur exactly once in every row and every column, but "
                                 f"'{twice}' occurs more than once in {what} {i}. Correct the treatment grid, or use "
                                 "another design if the field layout was not a Latin square.")
    return labs, np.array([[labs.index(x) for x in row] for row in grid])


def latin_square(values: list[list[float]], treatments: list[list[str]], method: str = "lsd") -> Result:
    Y = np.asarray(values, float)
    m = Y.shape[0]
    labs, T = _latin_layout(Y, treatments)
    GT = Y.sum()
    Z = centred(Y)
    CF = Z.sum() ** 2 / m ** 2
    raw = (Y ** 2).sum()
    tss = (Z ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    rowss = clean((Z.sum(axis=1) ** 2).sum() / m - CF)
    colss = clean((Z.sum(axis=0) ** 2).sum() / m - CF)
    ttot = np.array([Y[T == lv].sum() for lv in range(m)])
    trss = clean(sum(Z[T == lv].sum() ** 2 for lv in range(m)) / m - CF)
    ess = clean(tss - rowss - colss - trss)
    dfe = (m - 1) * (m - 2)
    _require_error(ess, dfe)
    mse = ess / dfe
    res = Result("Latin Square Design (LSD)")
    e = (mse, dfe)
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Rows", m - 1, rowss, e), ("Columns", m - 1, colss, e), ("Treatments", m - 1, trss, e),
        ("Error", dfe, ess, None), ("Total", m * m - 1, tss, None)]))
    means = list(ttot / m)
    res.table("Treatment means", ["Treatment", "Mean"], [[l, mm] for l, mm in zip(labs, means)])
    res.table("SE and C.D.", SE_COLS, [_se_cd_row("Treatments", math.sqrt(2 * mse / m), dfe, _p_of(trss, m - 1, e))])
    cd_note(res)
    gm = GT / m ** 2
    res.table("General", ["Grand mean", "C.V. (%)"], [[gm, math.sqrt(mse) / gm * 100]])
    tm = ttot[T] / m
    fitted = Y.mean(axis=1)[:, None] + Y.mean(axis=0)[None, :] + tm - 2 * gm
    add_assumption_checks(res, Y - fitted, [list(Y[T == lv]) for lv in range(m)])
    _add_comparison(res, labs, means, mse, dfe, m, method)
    res.data("mse", mse)
    return res


# ---------------------------------------------------------------- factorial
def _factorial_ss(arr: np.ndarray, nfac: int):
    """arr shape: levels... x reps. Returns dict effect(tuple of factor idx) -> SS (balanced)."""
    N = arr.size
    raw_sq = (arr ** 2).sum()
    arr = centred(arr)
    CF = arr.sum() ** 2 / N
    clean = _cleaner((arr ** 2).sum() - CF, raw_sq)
    raw = {}
    ss = {}
    for k in range(1, nfac + 1):
        for S in itertools.combinations(range(nfac), k):
            other = tuple(i for i in range(arr.ndim) if i not in S)
            tot = arr.sum(axis=other)
            n_cell = N / tot.size
            raw[S] = (tot ** 2).sum() / n_cell - CF
            val = raw[S]
            for j in range(1, k):
                for sub in itertools.combinations(S, j):
                    val -= ss[sub]
            ss[S] = clean(val)
    return ss, CF


def factorial(matrix: list[list[float]], levels: list[int], factor_names: list[str] | None = None,
              design: str = "rbd", method: str = "lsd", level_names: list[list[str]] | None = None) -> Result:
    """matrix rows = treatment combinations with the FIRST factor varying slowest
    (A1B1, A1B2, ..., A2B1, ...); columns = replications. level_names labels each factor's levels."""
    Y = np.asarray(matrix, float)
    nfac = len(levels)
    if nfac < 2:
        raise ValueError("A factorial needs at least two factors. Enter the levels of each factor separated by a "
                         "comma, e.g. 3, 4 for 3 levels of the first factor and 4 of the second.")
    if int(np.prod(levels)) != Y.shape[0]:
        raise ValueError(f"The data has {Y.shape[0]} rows, but {' × '.join(map(str, levels))} levels give "
                         f"{int(np.prod(levels))} treatment combinations. Paste one row per combination (first factor "
                         "changing slowest), or correct the levels entered.")
    fn = factor_names if factor_names and len(factor_names) == nfac else [chr(65 + i) for i in range(nfac)]
    lv = (lambda i, k: level_names[i][k]) if level_names else (lambda i, k: f"{fn[i]}{k + 1}")
    r = Y.shape[1]
    arr = Y.reshape(*levels, r)
    ss, CF = _factorial_ss(arr, nfac)
    raw = (Y ** 2).sum()
    Z = centred(Y)
    tss = (Z ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    N = Y.size
    design = design.lower()
    entries = []
    rep_ss = 0.0
    if design == "rbd":
        rep_ss = clean((Z.sum(axis=0) ** 2).sum() / Y.shape[0] - CF)
    treat_ss = sum(ss.values())
    ess = clean(tss - treat_ss - rep_ss)
    t = Y.shape[0]
    dfe = (t - 1) * (r - 1) if design == "rbd" else t * (r - 1)
    _require_error(ess, dfe)
    mse = ess / dfe
    err = (mse, dfe)
    if design == "rbd":
        entries.append(("Replications", r - 1, rep_ss, err))
    entries.append(("Treatment combinations", t - 1, treat_ss, err))
    p_of = {}
    for S, v in ss.items():
        name = " x ".join(fn[i] for i in S)
        df = int(np.prod([levels[i] - 1 for i in S]))
        p_of[S] = _p_of(v, df, err)
        entries.append(("   " + name, df, v, err))
    entries += [("Error", dfe, ess, None), ("Total", N - 1, tss, None)]
    res = Result(f"{nfac}-Factor Factorial in {'RBD' if design == 'rbd' else 'CRD'}")
    res.table("ANOVA", ANOVA_COLS, _anova_rows(entries))
    se_rows = []
    for S in ss:
        name = " x ".join(fn[i] for i in S)
        n_mean = N / int(np.prod([levels[i] for i in S]))
        sed = math.sqrt(2 * mse / n_mean)
        se_rows.append(_se_cd_row(name, sed, dfe, p_of[S]))
    res.table("SE and C.D.", SE_COLS, se_rows)
    cd_note(res)
    # main-effect means and two-way tables
    for i in range(nfac):
        other = tuple(a for a in range(arr.ndim) if a != i)
        m = arr.mean(axis=other)
        res.table(f"Means of {fn[i]}", [fn[i], "Mean"], [[lv(i, k), v] for k, v in enumerate(m)])
    for i, j in itertools.combinations(range(nfac), 2):
        other = tuple(a for a in range(arr.ndim) if a not in (i, j))
        m = arr.mean(axis=other)
        res.table(f"Two-way means {fn[i]} x {fn[j]}", [f"{fn[i]} \\ {fn[j]}"] + [lv(j, k) for k in range(levels[j])],
                  [[lv(i, a)] + list(m[a]) for a in range(levels[i])])
    gm = Y.mean()
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    fitted = Y.mean(axis=1, keepdims=True) + (Y.mean(axis=0, keepdims=True) - gm if design == "rbd" else 0.0)
    add_assumption_checks(res, Y - fitted, list(Y), note="Groups for the variance tests are the treatment combinations.")
    if method and method != "none":
        for i in range(nfac):
            other = tuple(a for a in range(arr.ndim) if a != i)
            m = arr.mean(axis=other)
            rows, _ = compare_means([lv(i, k) for k in range(levels[i])], list(m), mse, dfe, N / levels[i], method)
            res.table(f"{METHOD_LABEL[method]} — {fn[i]}", [fn[i], "Mean", "Group"], protect(rows, p_of[(i,)])[0])
        # interaction (cell) means: every combination compared against the common error
        for k in range(2, nfac + 1):
            for S in itertools.combinations(range(nfac), k):
                other = tuple(a for a in range(arr.ndim) if a not in S)
                m = arr.mean(axis=other)
                cells = list(itertools.product(*[range(levels[i]) for i in S]))
                labels_ = [" ".join(lv(i, c[n]) for n, i in enumerate(S)) for c in cells]
                n_cell = N / int(np.prod([levels[i] for i in S]))
                rows, _ = compare_means(labels_, [m[c] for c in cells], mse, dfe, n_cell, method)
                res.table(f"{METHOD_LABEL[method]} — {' x '.join(fn[i] for i in S)} (combination means)",
                          ["Combination", "Mean", "Group"], protect(rows, p_of[S])[0])
        unseparated_note(res, [(" x ".join(fn[i] for i in S), p) for S, p in p_of.items()])
    res.data("ss", {"x".join(map(str, k)): float(v) for k, v in ss.items()})
    res.data("mse", mse)
    return res


# ---------------------------------------------------------------- split plot
def _weighted_t_n(alpha, terms):
    """Cochran-Cox weighted t for comparisons involving several error terms, each (weight, error MS, error df):
    t' = (w1*E1*t1 + w2*E2*t2 + ...) / (w1*E1 + w2*E2 + ...)."""
    num = sum(w * e * t_crit(alpha, df) for w, e, df in terms)
    return num / sum(w * e for w, e, _ in terms)


def _satterthwaite_df(terms):
    """Satterthwaite degrees of freedom of sum(w*E) over (weight, error MS, error df) terms.
    A single term returns its own df exactly."""
    tot = sum(w * e for w, e, _ in terms)
    return tot ** 2 / sum((w * e) ** 2 / df for w, e, df in terms)


def _slice_comparison(res, method, title, outer_label, outer_names, level_label, level_names, means,
                      terms, divisor, errors, p_f=None):
    """Simple-effect comparison of the levels of one factor inside each 'outer' cell.
    means[o][l] = mean of level l in outer cell o; Var(difference) = 2*sum(w*E)/divisor.
    Tukey adds a letters table and a pairwise table (Satterthwaite df when several errors are
    combined); LSD uses the weighted-t C.D.; DMRT is defined only for a single error term. p_f is the p value of the
    interaction F test the comparison belongs to: no letters when it is not significant."""
    if not method or method == "none":
        return False
    k = len(level_names)
    tot = sum(w * e for w, e, _ in terms)
    s = math.sqrt(tot / divisor)
    sed = math.sqrt(2) * s
    nu = _satterthwaite_df(terms)
    single = len(terms) == 1
    if method == "dmrt":
        if not single:
            return False
        E, df = terms[0][1], terms[0][2]
        rows = []
        for o, oname in enumerate(outer_names):
            cr, _ = compare_means(level_names, list(means[o]), E, df, divisor, "dmrt")
            rows += [[oname, nm, mv, g] for nm, mv, g in cr]
        res.table(f"{METHOD_LABEL['dmrt']} — {title} (Error {errors})", [outer_label, level_label, "Mean", "Group"],
                  protect(rows, p_f, 3)[0])
        return True
    if method == "lsd":
        cd = _weighted_t_n(0.05, terms) * sed
        head = f"LSD — {title} ({'Error ' + errors if single else 'weighted t'}{_cd_text(cd, p_f)})"
        crit = lambda p: cd
    elif method == "tukey":
        hsd = srange_ppf(0.95, k, float(nu)) * s
        head = (f"{METHOD_LABEL['tukey']} — {title} (Error{'' if single else 's'} {errors}"
                f"{'' if single else f', Satterthwaite df = {nu:.4f}'})")
        crit = lambda p: hsd
    else:
        raise ValueError(f"Unknown method {method}")
    rows, prow = [], []
    for o, oname in enumerate(outer_names):
        mv = [float(x) for x in means[o]]
        tags = letter_groups(mv, crit)
        rows += [[oname, level_names[i], mv[i], tags[i]] for i in sorted(range(k), key=lambda i: -mv[i])]
        if method == "tukey":
            for i in range(k):
                for j in range(i + 1, k):
                    d = mv[i] - mv[j]
                    q = abs(d) / s
                    p = min(1.0, max(0.0, 1 - srange_cdf(q, k, float(nu))))
                    prow.append([oname, f"{level_names[i]} vs {level_names[j]}", d, sed, q, p, sig_mark(p)])
    res.table(head, [outer_label, level_label, "Mean", "Group"], protect(rows, p_f, 3)[0])
    if method == "tukey":
        res.table(f"Tukey pairwise comparisons — {title}",
                  [outer_label, "Comparison", "Mean diff.", "SE(d)", "q", "Adjusted p", "Sig."], prow)
        res.note(f"{title}: SE(d) = {_num(sed)}, df = {nu:.4f}"
                 f"{'' if single else ' (Satterthwaite)'}, q(0.05; {k}, df) = {hsd / s:.4f}, HSD = {_num(hsd)}.")
    return True


def _num(v: float) -> str:
    """A number inside running text: four decimals, or at least 4 significant digits below 1, as in the tables."""
    s = str(fmt(float(v)))
    return s if abs(v) < 1 else f"{v:.4f}"


def _cd_text(cd, p):
    """The C.D. in the heading of a mean comparison; left out when the F test is not significant."""
    return f", C.D. = {_num(cd)}" if p is None or p < 0.05 else ""


def _level_labels(level_names, names, dims):
    """Labels of each factor's levels: the names read from the sheet when given, else A1, A2, ... ."""
    if level_names and len(level_names) == len(dims) and all(len(l) == n for l, n in zip(level_names, dims)):
        return [[str(x) for x in l] for l in level_names]
    return [[f"{nm}{k + 1}" for k in range(n)] for nm, n in zip(names, dims)]


def split_plot(matrix: list[list[float]], a: int, b: int, names=("A", "B"), method: str = "lsd",
               level_names: list[list[str]] | None = None) -> Result:
    """Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowest
    (A1B1, A1B2, ..., A1Bb, A2B1, ...); columns = replications. level_names labels each factor's levels."""
    Y = np.asarray(matrix, float)
    if Y.shape[0] != a * b:
        raise ValueError(f"The data has {Y.shape[0]} rows, but {a} × {b} levels need {a * b} rows (one row per "
                         "combination: A1B1, A1B2, …, A2B1 …). Correct the levels or the data.")
    r = Y.shape[1]
    _require_layout((a, b), r)
    arr = Y.reshape(a, b, r)
    N = Y.size
    z = centred(arr)
    CF = z.sum() ** 2 / N
    raw = (Y ** 2).sum()
    tss = (z ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    rep_ss = clean((z.sum(axis=(0, 1)) ** 2).sum() / (a * b) - CF)
    A_ss = clean((z.sum(axis=(1, 2)) ** 2).sum() / (b * r) - CF)
    AR = z.sum(axis=1)  # a x r
    main_ss = (AR ** 2).sum() / b - CF
    ea_ss = clean(main_ss - rep_ss - A_ss)
    B_ss = clean((z.sum(axis=(0, 2)) ** 2).sum() / (a * r) - CF)
    AB_ss = clean((z.sum(axis=2) ** 2).sum() / r - CF - A_ss - B_ss)
    eb_ss = clean(tss - main_ss - B_ss - AB_ss)
    df_ea, df_eb = (r - 1) * (a - 1), a * (b - 1) * (r - 1)
    Ea, Eb = ea_ss / df_ea, eb_ss / df_eb
    _require_error(Ea, df_ea, "Error (a), the main-plot error,")
    _require_error(Eb, df_eb, "Error (b), the sub-plot error,")
    pA, pB = _p_of(A_ss, a - 1, (Ea, df_ea)), _p_of(B_ss, b - 1, (Eb, df_eb))
    pAB = _p_of(AB_ss, (a - 1) * (b - 1), (Eb, df_eb))
    A, B = names
    la, lb = _level_labels(level_names, names, (a, b))
    res = Result("Split Plot Design (main plots in RBD)")
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Replications", r - 1, rep_ss, (Ea, df_ea)),
        (f"Main plot factor {A}", a - 1, A_ss, (Ea, df_ea)),
        ("Error (a)", df_ea, ea_ss, None),
        (f"Sub plot factor {B}", b - 1, B_ss, (Eb, df_eb)),
        (f"{A} x {B}", (a - 1) * (b - 1), AB_ss, (Eb, df_eb)),
        ("Error (b)", df_eb, eb_ss, None),
        ("Total", N - 1, tss, None),
    ]))
    gm = Y.mean()
    mixed = [(b - 1, Eb, df_eb), (1, Ea, df_ea)]
    sed_ab = math.sqrt(2 * ((b - 1) * Eb + Ea) / (r * b))
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row(f"{A} (main plot means)", math.sqrt(2 * Ea / (r * b)), df_ea, pA),
        _se_cd_row(f"{B} (sub plot means)", math.sqrt(2 * Eb / (r * a)), df_eb, pB),
        _se_cd_row(f"{B} at same level of {A}", math.sqrt(2 * Eb / r), df_eb, pAB),
        _weighted_row(f"{A} at same or different {B}", sed_ab, mixed, pAB),
    ])
    cd_note(res)
    res.table("General", ["Grand mean", "C.V.(a) %", "C.V.(b) %"],
              [[gm, math.sqrt(Ea) / gm * 100, math.sqrt(Eb) / gm * 100]])
    mAB = arr.mean(axis=2)
    # residuals of the sub-plot stratum (Error b): y - mean(A,B) - mean(A, rep) + mean(A)
    fitted = mAB[:, :, None] + arr.mean(axis=1)[:, None, :] - arr.mean(axis=(1, 2))[:, None, None]
    add_assumption_checks(res, arr - fitted, list(Y),
                          note="Residuals are those of Error (b), the sub-plot stratum; groups for the variance "
                               "tests are the main x sub combinations.")
    res.table(f"Means {A} x {B}", [f"{A} \\ {B}"] + list(lb) + [f"Mean {A}"],
              [[la[i]] + list(mAB[i]) + [mAB[i].mean()] for i in range(a)] +
              [[f"Mean {B}"] + list(mAB.mean(axis=0)) + [gm]])
    if method and method != "none":
        rows, _ = compare_means(list(la), list(mAB.mean(axis=1)), Ea, df_ea, r * b, method)
        res.table(f"{METHOD_LABEL[method]} — {A} (Error a)", [A, "Mean", "Group"], protect(rows, pA)[0])
        rows, _ = compare_means(list(lb), list(mAB.mean(axis=0)), Eb, df_eb, r * a, method)
        res.table(f"{METHOD_LABEL[method]} — {B} (Error b)", [B, "Mean", "Group"], protect(rows, pB)[0])
        # interaction: B compared within each level of A uses Error (b) with r replications
        for i in range(a):
            rows, _ = compare_means(list(lb), list(mAB[i]), Eb, df_eb, r, method)
            res.table(f"{METHOD_LABEL[method]} — {B} within {la[i]} (Error b)", [B, "Mean", "Group"],
                      protect(rows, pAB)[0])
        # A within each level of B mixes both errors; only the weighted-t C.D. (LSD) is defined
        if method == "lsd":
            cd = _weighted_t_n(0.05, mixed) * sed_ab
            for j in range(b):
                tags = letter_groups(list(mAB[:, j]), lambda p: cd)
                rows = sorted([[la[i], mAB[i, j], tags[i]] for i in range(a)], key=lambda x: -x[1])
                res.table(f"LSD — {A} within {lb[j]} (weighted t{_cd_text(cd, pAB)})", [A, "Mean", "Group"],
                          protect(rows, pAB)[0])
        unseparated_note(res, [(A, pA), (B, pB), (f"{A} x {B}", pAB)])
    res.data("Ea", Ea)
    res.data("Eb", Eb)
    return res


# ---------------------------------------------------------------- strip plot
def strip_plot(matrix: list[list[float]], a: int, b: int, names=("A", "B"), method: str = "lsd",
               level_names: list[list[str]] | None = None) -> Result:
    """Strip plot (split block) in RBD. Same layout as split plot: rows A1B1..A1Bb, A2B1...; cols reps.
    level_names labels each factor's levels."""
    Y = np.asarray(matrix, float)
    if Y.shape[0] != a * b:
        raise ValueError(f"The data has {Y.shape[0]} rows, but {a} × {b} levels need {a * b} rows (one row per "
                         "combination: A1B1, A1B2, …, A2B1 …). Correct the levels or the data.")
    r = Y.shape[1]
    _require_layout((a, b), r)
    arr = Y.reshape(a, b, r)
    N = Y.size
    z = centred(arr)
    CF = z.sum() ** 2 / N
    raw = (Y ** 2).sum()
    tss = (z ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    R_ss = clean((z.sum(axis=(0, 1)) ** 2).sum() / (a * b) - CF)
    A_ss = clean((z.sum(axis=(1, 2)) ** 2).sum() / (b * r) - CF)
    B_ss = clean((z.sum(axis=(0, 2)) ** 2).sum() / (a * r) - CF)
    ea_ss = clean((z.sum(axis=1) ** 2).sum() / b - CF - R_ss - A_ss)
    eb_ss = clean((z.sum(axis=0) ** 2).sum() / a - CF - R_ss - B_ss)
    AB_ss = clean((z.sum(axis=2) ** 2).sum() / r - CF - A_ss - B_ss)
    ec_ss = clean(tss - R_ss - A_ss - B_ss - ea_ss - eb_ss - AB_ss)
    dfa, dfb, dfc = (r - 1) * (a - 1), (r - 1) * (b - 1), (r - 1) * (a - 1) * (b - 1)
    Ea, Eb, Ec = ea_ss / dfa, eb_ss / dfb, ec_ss / dfc
    for E, df, nm in ((Ea, dfa, "a"), (Eb, dfb, "b"), (Ec, dfc, "c")):
        _require_error(E, df, f"Error ({nm})")
    pA, pB = _p_of(A_ss, a - 1, (Ea, dfa)), _p_of(B_ss, b - 1, (Eb, dfb))
    pAB = _p_of(AB_ss, (a - 1) * (b - 1), (Ec, dfc))
    A, B = names
    la, lb = _level_labels(level_names, names, (a, b))
    res = Result("Strip Plot (Split Block) Design")
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Replications", r - 1, R_ss, (Ea, dfa)),
        (f"Horizontal factor {A}", a - 1, A_ss, (Ea, dfa)),
        ("Error (a)", dfa, ea_ss, None),
        (f"Vertical factor {B}", b - 1, B_ss, (Eb, dfb)),
        ("Error (b)", dfb, eb_ss, None),
        (f"{A} x {B}", (a - 1) * (b - 1), AB_ss, (Ec, dfc)),
        ("Error (c)", dfc, ec_ss, None),
        ("Total", N - 1, tss, None),
    ]))
    sed3 = math.sqrt(2 * ((a - 1) * Ec + Eb) / (r * a))
    sed4 = math.sqrt(2 * ((b - 1) * Ec + Ea) / (r * b))
    terms3, terms4 = [(a - 1, Ec, dfc), (1, Eb, dfb)], [(b - 1, Ec, dfc), (1, Ea, dfa)]
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row(f"{A} means", math.sqrt(2 * Ea / (r * b)), dfa, pA),
        _se_cd_row(f"{B} means", math.sqrt(2 * Eb / (r * a)), dfb, pB),
        _weighted_row(f"{B} at same {A}", sed3, terms3, pAB),
        _weighted_row(f"{A} at same {B}", sed4, terms4, pAB),
    ])
    cd_note(res)
    gm = Y.mean()
    res.table("General", ["Grand mean", "C.V.(a) %", "C.V.(b) %", "C.V.(c) %"],
              [[gm] + [math.sqrt(e) / gm * 100 for e in (Ea, Eb, Ec)]])
    mAB = arr.mean(axis=2)
    # residuals of the last stratum (Error c): what is left after A x B, A x replication and B x replication
    resid = (arr - mAB[:, :, None] - arr.mean(axis=1)[:, None, :] - arr.mean(axis=0)[None, :, :]
             + arr.mean(axis=(1, 2))[:, None, None] + arr.mean(axis=(0, 2))[None, :, None]
             + arr.mean(axis=(0, 1))[None, None, :] - gm)
    add_assumption_checks(res, resid, list(Y), note="Residuals are those of Error (c), the interaction stratum; groups "
                                                    "for the variance tests are the A x B combinations.")
    res.table(f"Means {A} x {B}", [f"{A} \\ {B}"] + list(lb) + [f"Mean {A}"],
              [[la[i]] + list(mAB[i]) + [mAB[i].mean()] for i in range(a)] +
              [[f"Mean {B}"] + list(mAB.mean(axis=0)) + [gm]])
    if method and method != "none":
        rows, _ = compare_means(list(la), list(mAB.mean(axis=1)), Ea, dfa, r * b, method)
        res.table(f"{METHOD_LABEL[method]} — {A} (Error a)", [A, "Mean", "Group"], protect(rows, pA)[0])
        rows, _ = compare_means(list(lb), list(mAB.mean(axis=0)), Eb, dfb, r * a, method)
        res.table(f"{METHOD_LABEL[method]} — {B} (Error b)", [B, "Mean", "Group"], protect(rows, pB)[0])
        # Within-level comparisons mix Error (c) with Error (a) or (b); only the weighted-t C.D. is defined
        if method == "lsd":
            cd3, cd4 = _weighted_t_n(0.05, terms3) * sed3, _weighted_t_n(0.05, terms4) * sed4
            for i in range(a):
                tags = letter_groups(list(mAB[i]), lambda p: cd3)
                rows = sorted([[lb[j], mAB[i, j], tags[j]] for j in range(b)], key=lambda x: -x[1])
                res.table(f"LSD — {B} within {la[i]} (weighted t{_cd_text(cd3, pAB)})", [B, "Mean", "Group"],
                          protect(rows, pAB)[0])
            for j in range(b):
                tags = letter_groups(list(mAB[:, j]), lambda p: cd4)
                rows = sorted([[la[i], mAB[i, j], tags[i]] for i in range(a)], key=lambda x: -x[1])
                res.table(f"LSD — {A} within {lb[j]} (weighted t{_cd_text(cd4, pAB)})", [A, "Mean", "Group"],
                          protect(rows, pAB)[0])
        else:
            res.note(f"Comparisons of {B} within {A} and {A} within {B} involve two error terms; use the "
                     "weighted-t C.D. in the SE table (or choose LSD) for those.")
        unseparated_note(res, [(A, pA), (B, pB), (f"{A} x {B}", pAB)])
    res.data("E", [Ea, Eb, Ec])
    return res


# ---------------------------------------------------------------- split-split plot
def split_split_plot(matrix: list[list[float]], a: int, b: int, c: int, names=("A", "B", "C"),
                     method: str = "lsd", simple: str = "bac", level_names: list[list[str]] | None = None) -> Result:
    """Split-split plot with main plots in RBD (Gomez & Gomez 1984, ch. 3).
    Rows = A x B x C combinations with A slowest and C fastest (A1B1C1, A1B1C2, ..., A1B2C1, ...);
    columns = replications. level_names labels each factor's levels."""
    if simple not in ("none", "bac", "all"):
        raise ValueError("simple must be 'none', 'bac' or 'all'.")
    Y = np.asarray(matrix, float)
    if Y.shape[0] != a * b * c:
        raise ValueError(f"The data has {Y.shape[0]} rows, but {a} × {b} × {c} levels need {a * b * c} rows (one row "
                         "per combination, first factor changing slowest). Correct the levels or the data.")
    _require_layout((a, b, c), Y.shape[1])
    r = Y.shape[1]
    arr = Y.reshape(a, b, c, r)
    N = Y.size
    z = centred(arr)
    CF = z.sum() ** 2 / N
    raw = (Y ** 2).sum()
    tss = (z ** 2).sum() - CF
    clean = _cleaner(tss, raw)

    def ss(axes_kept):
        tot = z.sum(axis=tuple(x for x in range(4) if x not in axes_kept))
        return clean((tot ** 2).sum() / (N / tot.size) - CF)
    R_ss, A_ss, B_ss, C_ss = ss((3,)), ss((0,)), ss((1,)), ss((2,))
    main_ss = ss((0, 3))
    Ea_ss = clean(main_ss - R_ss - A_ss)
    AB_ss = clean(ss((0, 1)) - A_ss - B_ss)
    sub_ss = ss((0, 1, 3))
    Eb_ss = clean(sub_ss - main_ss - B_ss - AB_ss)
    AC_ss = clean(ss((0, 2)) - A_ss - C_ss)
    BC_ss = clean(ss((1, 2)) - B_ss - C_ss)
    ABC_ss = clean(ss((0, 1, 2)) - A_ss - B_ss - C_ss - AB_ss - AC_ss - BC_ss)
    Ec_ss = clean(tss - sub_ss - C_ss - AC_ss - BC_ss - ABC_ss)
    dfa, dfb, dfc = (r - 1) * (a - 1), a * (r - 1) * (b - 1), a * b * (r - 1) * (c - 1)
    Ea, Eb, Ec = Ea_ss / dfa, Eb_ss / dfb, Ec_ss / dfc
    for E, df, nm in ((Ea, dfa, "a"), (Eb, dfb, "b"), (Ec, dfc, "c")):
        _require_error(E, df, f"Error ({nm})")
    A, B, C = names
    la, lb, lc = _level_labels(level_names, names, (a, b, c))
    res = Result("Split-Split Plot Design (main plots in RBD)")
    ea, eb, ec = (Ea, dfa), (Eb, dfb), (Ec, dfc)
    pA, pB, pC = _p_of(A_ss, a - 1, ea), _p_of(B_ss, b - 1, eb), _p_of(C_ss, c - 1, ec)
    pAB, pAC = _p_of(AB_ss, (a - 1) * (b - 1), eb), _p_of(AC_ss, (a - 1) * (c - 1), ec)
    pBC, pABC = _p_of(BC_ss, (b - 1) * (c - 1), ec), _p_of(ABC_ss, (a - 1) * (b - 1) * (c - 1), ec)
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Replications", r - 1, R_ss, ea),
        (f"Main plot factor {A}", a - 1, A_ss, ea),
        ("Error (a)", dfa, Ea_ss, None),
        (f"Sub plot factor {B}", b - 1, B_ss, eb),
        (f"{A} x {B}", (a - 1) * (b - 1), AB_ss, eb),
        ("Error (b)", dfb, Eb_ss, None),
        (f"Sub-sub plot factor {C}", c - 1, C_ss, ec),
        (f"{A} x {C}", (a - 1) * (c - 1), AC_ss, ec),
        (f"{B} x {C}", (b - 1) * (c - 1), BC_ss, ec),
        (f"{A} x {B} x {C}", (a - 1) * (b - 1) * (c - 1), ABC_ss, ec),
        ("Error (c)", dfc, Ec_ss, None),
        ("Total", N - 1, tss, None),
    ]))

    def weighted(label, terms, denom, p):
        """terms: (weight, E, df); SE(d) = sqrt(2 * sum(w*E) / denom)."""
        return _weighted_row(label, math.sqrt(2 * sum(w * e for w, e, _ in terms) / denom), terms, p)
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row(f"{A} means", math.sqrt(2 * Ea / (r * b * c)), dfa, pA),
        _se_cd_row(f"{B} means", math.sqrt(2 * Eb / (r * a * c)), dfb, pB),
        _se_cd_row(f"{C} means", math.sqrt(2 * Ec / (r * a * b)), dfc, pC),
        _se_cd_row(f"{B} at same {A}", math.sqrt(2 * Eb / (r * c)), dfb, pAB),
        weighted(f"{A} at same {B}", [(b - 1, Eb, dfb), (1, Ea, dfa)], r * b * c, pAB),
        _se_cd_row(f"{C} at same {A}", math.sqrt(2 * Ec / (r * b)), dfc, pAC),
        weighted(f"{A} at same {C}", [(c - 1, Ec, dfc), (1, Ea, dfa)], r * b * c, pAC),
        _se_cd_row(f"{C} at same {B}", math.sqrt(2 * Ec / (r * a)), dfc, pBC),
        weighted(f"{B} at same {C}", [(c - 1, Ec, dfc), (1, Eb, dfb)], r * a * c, pBC),
        _se_cd_row(f"{C} at same {A} x {B}", math.sqrt(2 * Ec / r), dfc, pABC),
        weighted(f"{B} at same {A} x {C}", [(c - 1, Ec, dfc), (1, Eb, dfb)], r * c, pABC),
        weighted(f"{A} at same {B} x {C}", [(b * (c - 1), Ec, dfc), (b - 1, Eb, dfb), (1, Ea, dfa)], r * b * c, pABC),
    ])
    cd_note(res)
    gm = Y.mean()
    res.table("General", ["Grand mean", "C.V.(a) %", "C.V.(b) %", "C.V.(c) %"],
              [[gm] + [math.sqrt(e) / gm * 100 for e in (Ea, Eb, Ec)]])
    m = arr.mean(axis=3)  # a x b x c
    # residuals of the sub-sub-plot stratum (Error c): y - mean(A,B,C) - mean(A,B,rep) + mean(A,B)
    resid = arr - m[..., None] - arr.mean(axis=2)[:, :, None, :] + arr.mean(axis=(2, 3))[:, :, None, None]
    add_assumption_checks(res, resid, list(Y), note="Residuals are those of Error (c), the sub-sub-plot stratum; groups "
                                                    "for the variance tests are the A x B x C combinations.")
    res.table(f"Means {A} x {B} x {C}", [f"{A} {B} \\ {C}"] + list(lc) + [f"Mean {A}x{B}"],
              [[f"{la[i]} {lb[j]}"] + list(m[i, j]) + [m[i, j].mean()] for i in range(a) for j in range(b)])
    for (x, y, ax, lx, ly) in ((A, B, 2, la, lb), (A, C, 1, la, lc), (B, C, 0, lb, lc)):
        mm = m.mean(axis=ax)
        res.table(f"Two-way means {x} x {y}", [f"{x} \\ {y}"] + list(ly) + [f"Mean {x}"],
                  [[lx[i]] + list(mm[i]) + [mm[i].mean()] for i in range(len(lx))] +
                  [[f"Mean {y}"] + list(mm.mean(axis=0)) + [gm]])
    if method and method != "none":
        for lab, lv, mean_, E, df, n, err, p in ((A, la, m.mean(axis=(1, 2)), Ea, dfa, r * b * c, "a", pA),
                                                 (B, lb, m.mean(axis=(0, 2)), Eb, dfb, r * a * c, "b", pB),
                                                 (C, lc, m.mean(axis=(0, 1)), Ec, dfc, r * a * b, "c", pC)):
            rows, _ = compare_means(list(lv), list(mean_), E, df, n, method)
            res.table(f"{METHOD_LABEL[method]} — {lab} (Error {err})", [lab, "Mean", "Group"], protect(rows, p)[0])
        rows = []
        for i in range(a):
            for j in range(b):
                cr, _ = compare_means(list(lc), list(m[i, j]), Ec, dfc, r, method)
                rows += [[f"{la[i]} {lb[j]}", nm, mv, g] for nm, mv, g in cr]
        res.table(f"{METHOD_LABEL[method]} — {C} within each {A} x {B} (Error c)",
                  [f"{A} x {B}", C, "Mean", "Group"], protect(rows, pABC, 3)[0])
        if simple != "none":
            _split_split_simple(res, method, simple, m, (a, b, c), r, (Ea, Eb, Ec), (dfa, dfb, dfc), names, (la, lb, lc),
                                (pAB, pAC, pBC, pABC))
        unseparated_note(res, [(A, pA), (B, pB), (C, pC), (f"{A} x {B}", pAB), (f"{A} x {C}", pAC),
                               (f"{B} x {C}", pBC), (f"{A} x {B} x {C}", pABC)])
    res.data("E", [Ea, Eb, Ec])
    return res


def _split_split_simple(res, method, simple, m, dims, r, Es, dfs, names, labels, ps):
    """Simple-effect comparisons for the split-split plot; m = cell means (a x b x c)."""
    a, b, c = dims
    Ea, Eb, Ec = Es
    dfa, dfb, dfc = dfs
    A, B, C = names
    pAB, pAC, pBC, pABC = ps
    na, nb, nc = (list(lab) for lab in labels)
    ea, eb, ec = (Ea, dfa), (Eb, dfb), (Ec, dfc)
    T = lambda w, e: (w, e[0], e[1])
    # (p of the interaction F, title, outer label, outer names, level label, level names, means[outer][level], terms, divisor, errors)
    bac = (pABC, f"{B} within each {A} x {C}", f"{A} x {C}", [f"{x} {z}" for x in na for z in nc], B, nb,
           [m[i, :, k] for i in range(a) for k in range(c)], [T(c - 1, ec), T(1, eb)], r * c, "b + c")
    slices = [bac]
    if simple == "all":
        slices += [
            (pABC, f"{A} within each {B} x {C}", f"{B} x {C}", [f"{y} {z}" for y in nb for z in nc], A, na,
             [m[:, j, k] for j in range(b) for k in range(c)],
             [T(b * (c - 1), ec), T(b - 1, eb), T(1, ea)], r * b * c, "a + b + c"),
            (pAB, f"{A} within each {B}", B, nb, A, na, [m[:, j, :].mean(axis=1) for j in range(b)],
             [T(b - 1, eb), T(1, ea)], r * b * c, "a + b"),
            (pAC, f"{A} within each {C}", C, nc, A, na, [m[:, :, k].mean(axis=1) for k in range(c)],
             [T(c - 1, ec), T(1, ea)], r * b * c, "a + c"),
            (pBC, f"{B} within each {C}", C, nc, B, nb, [m[:, :, k].mean(axis=0) for k in range(c)],
             [T(c - 1, ec), T(1, eb)], r * a * c, "b + c"),
            (pAB, f"{B} within each {A}", A, na, B, nb, [m[i].mean(axis=1) for i in range(a)],
             [T(1, eb)], r * c, "b"),
            (pAC, f"{C} within each {A}", A, na, C, nc, [m[i].mean(axis=0) for i in range(a)],
             [T(1, ec)], r * b, "c"),
            (pBC, f"{C} within each {B}", B, nb, C, nc, [m[:, j, :].mean(axis=0) for j in range(b)],
             [T(1, ec)], r * a, "c"),
        ]
    skipped = False
    for p_f, *sl in slices:
        if not _slice_comparison(res, method, *sl, p_f=p_f):
            skipped = skipped or method == "dmrt"
    if skipped:
        res.note("Duncan's test is not defined for comparisons that combine several error terms; choose Tukey's HSD "
                 "or LSD (weighted t) for the mixed-error simple effects.")


# ---------------------------------------------------------------- pooled RBD
def pooled_rbd(envs: list[list[list[float]]], names: list[str] | None = None, method: str = "lsd",
               env_names: list[str] | None = None) -> Result:
    """Combined analysis of the same RBD repeated over environments (years / locations).
    envs: list of t x r matrices (same t and r)."""
    mats = [np.asarray(m, float) for m in envs]
    e = len(mats)
    if e < 2:
        raise ValueError("A pooled analysis needs at least two environments. Separate the environments with one empty "
                         "row, or use the ordinary RBD for a single trial.")
    t, r = mats[0].shape
    if any(m.shape != (t, r) for m in mats):
        raise ValueError("Every environment (block of rows) must have the same treatments and the same number of "
                         "replications. Separate environments with one empty row and check that each block has the same "
                         "size.")
    names = labels("T", t, names)
    enames = list(env_names) if env_names and len(env_names) == e else [f"E{i + 1}" for i in range(e)]
    cores = [rbd_core(m) for m in mats]
    for nm, c in zip(enames, cores):
        _require_error(c["mse"], c["dfe"], f"the error variation of environment {nm}")
    res = Result(f"Pooled analysis of RBD over {e} environments")
    res.table("Individual environment summary", ["Environment", "Mean", "Treatment MSS", "Error MSS", "F", "p", "Sig.", "C.V. %"],
              [[enames[i], m.mean(), c["mst"], c["mse"], c["mst"] / c["mse"],
                stats.f.sf(c["mst"] / c["mse"], t - 1, c["dfe"]),
                sig_mark(stats.f.sf(c["mst"] / c["mse"], t - 1, c["dfe"])), math.sqrt(c["mse"]) / m.mean() * 100]
               for i, (m, c) in enumerate(zip(mats, cores))])
    # Bartlett test of homogeneity of error variances
    s2 = np.array([c["mse"] for c in cores])
    dfe1 = cores[0]["dfe"]
    sp = s2.mean()
    M = dfe1 * (e * math.log(sp) - np.log(s2).sum())
    C = 1 + (e + 1) / (3 * e * dfe1)
    chi = M / C
    pb = stats.chi2.sf(chi, e - 1)
    res.table("Bartlett's test for homogeneity of error variances", ["Chi-square", "df", "p-value", "Homogeneous?"],
              [[chi, e - 1, pb, pb >= 0.05]])
    if pb < 0.05:
        res.note("Error variances are heterogeneous; interpret the pooled analysis with caution "
                 "(consider transformation or weighted analysis).")
    allY = np.stack(mats)  # e x t x r
    N = allY.size
    allZ = centred(allY)
    CF = allZ.sum() ** 2 / N
    raw = (allY ** 2).sum()
    tss = (allZ ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    E_ss = clean((allZ.sum(axis=(1, 2)) ** 2).sum() / (t * r) - CF)
    RinE_ss = sum(c["rss"] for c in cores)
    T_ss = clean((allZ.sum(axis=(0, 2)) ** 2).sum() / (e * r) - CF)
    TE_ss = clean((allZ.sum(axis=2) ** 2).sum() / r - CF - E_ss - T_ss)
    pe_ss = sum(c["ess"] for c in cores)
    df_pe = e * dfe1
    mpe = pe_ss / df_pe
    df_te = (t - 1) * (e - 1)
    mte = TE_ss / df_te
    if mte <= 0:
        raise ValueError("The treatments differ by exactly the same amount in every environment (the Treatments x Env. "
                         "variation is zero), so the pooled F, SE and C.D. cannot be calculated. This usually means a "
                         "block was pasted twice; check the data.")
    res.table("Pooled ANOVA", ANOVA_COLS, _anova_rows([
        ("Environments", e - 1, E_ss, (RinE_ss / (e * (r - 1)), e * (r - 1))),
        ("Replications within Env.", e * (r - 1), RinE_ss, (mpe, df_pe)),
        ("Treatments", t - 1, T_ss, (mte, (t - 1) * (e - 1))),
        ("Treatments x Env.", (t - 1) * (e - 1), TE_ss, (mpe, df_pe)),
        ("Pooled error", df_pe, pe_ss, None),
        ("Total", N - 1, tss, None),
    ]))
    res.note("Treatments are tested against T x E (environments random); Environments against Reps within Env.")
    resid = (allY - allY.mean(axis=2, keepdims=True) - allY.mean(axis=1, keepdims=True)
             + allY.mean(axis=(1, 2), keepdims=True))
    add_assumption_checks(res, resid, list(allY.reshape(e * t, r)),
                          note="Residuals are those of the RBD within each environment; groups for the variance tests "
                               "are the treatment x environment combinations.")
    means = allY.mean(axis=(0, 2))
    res.table("Treatment means", ["Treatment"] + enames + ["Pooled mean"],
              [[names[k]] + list(allY[:, k, :].mean(axis=1)) + [means[k]] for k in range(t)])
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row("Treatments (pooled, vs T x E)", math.sqrt(2 * mte / (r * e)), df_te, _p_of(T_ss, t - 1, (mte, df_te))),
        _se_cd_row("T x E (vs pooled error)", math.sqrt(2 * mpe / r), df_pe, _p_of(TE_ss, df_te, (mpe, df_pe))),
    ])
    cd_note(res)
    _add_comparison(res, names, list(means), mte, (t - 1) * (e - 1), r * e, method)
    res.data("bartlett", chi)
    return res


# ---------------------------------------------------------------- augmented block design
def augmented_rbd(records: list[tuple[str, str, float]]) -> Result:
    """Federer's (1956) augmented randomized block design: check entries repeated in every block,
    test entries (new genotypes) once each. records: (block, entry, value) per plot."""
    blocks, entries = [], []
    cells: dict[tuple[str, str], float] = {}
    for blk, ent, v in records:
        if (blk, ent) in cells:
            raise ValueError(f"Entry '{ent}' appears twice in block '{blk}'.")
        cells[(blk, ent)] = v
        if blk not in blocks:
            blocks.append(blk)
        if ent not in entries:
            entries.append(ent)
    b = len(blocks)
    if b < 2:
        raise ValueError("An augmented design needs at least two blocks. Check the first column (block name).")
    where = {e: [blk for blk in blocks if (blk, e) in cells] for e in entries}
    checks = [e for e in entries if len(where[e]) > 1]
    tests = [e for e in entries if len(where[e]) == 1]
    partial = [e for e in checks if len(where[e]) != b]
    if partial:
        raise ValueError(f"Check entries must occur once in every block; {', '.join(partial[:5])} "
                         f"occur(s) in only some of the {b} blocks.")
    c, n = len(checks), len(tests)
    if c < 2:
        raise ValueError("At least two check varieties are needed (entries that appear in every block); they are used "
                         "to estimate the error.")
    if n < 1:
        raise ValueError("No test entries were found: test entries are the ones that appear in only one block.")
    y = np.array([cells[k] for k in cells])
    N = len(y)
    shift = y.mean()
    z = y - shift
    CF = z.sum() ** 2 / N
    raw = (y ** 2).sum()
    tss = (z ** 2).sum() - CF
    clean = _cleaner(tss, raw)
    btot = {blk: sum(v - shift for (bb, _), v in cells.items() if bb == blk) for blk in blocks}
    bsize = {blk: sum(1 for (bb, _) in cells if bb == blk) for blk in blocks}
    blk_ss = clean(sum(btot[k] ** 2 / bsize[k] for k in blocks) - CF)
    C = np.array([[cells[(blk, e)] for blk in blocks] for e in checks])      # checks x blocks
    core = rbd_core(C)
    ess, dfe = core["ess"], core["dfe"]
    mse = ess / dfe
    _require_error(mse, dfe, "the error variation of the checks")
    ytest = np.array([cells[(where[e][0], e)] for e in tests])
    chk_ss = core["trss"]
    ztest, zchk = ytest - shift, C - shift
    test_ss = (ztest ** 2).sum() - ztest.sum() ** 2 / n
    tvc_ss = zchk.sum() ** 2 / C.size + ztest.sum() ** 2 / n - CF
    ent_unadj = chk_ss + test_ss + tvc_ss
    ent_adj = clean(tss - blk_ss - ess)
    blk_adj = clean(tss - ent_unadj - ess)
    v = c + n
    err = (mse, dfe)
    res = Result("Augmented Randomized Block Design (Federer 1956)")
    res.table("ANOVA — entries adjusted for blocks", ANOVA_COLS, _anova_rows([
        ("Blocks (unadjusted)", b - 1, blk_ss, err),
        ("Entries (adjusted for blocks)", v - 1, ent_adj, err),
        ("  Checks", c - 1, chk_ss, err),
        ("  Test entries + Tests vs Checks (adjusted)", n, ent_adj - chk_ss, err),
        ("Error", dfe, ess, None),
        ("Total", N - 1, tss, None)]))
    res.table("ANOVA — blocks adjusted for entries", ANOVA_COLS, _anova_rows([
        ("Entries (unadjusted)", v - 1, ent_unadj, err),
        ("  Checks", c - 1, chk_ss, err),
        ("  Test entries", n - 1, test_ss, err) if n > 1 else ("  Test entries", 0, 0.0, None),
        ("  Tests vs Checks", 1, tvc_ss, err),
        ("Blocks (adjusted for entries)", b - 1, blk_adj, err),
        ("Error", dfe, ess, None),
        ("Total", N - 1, tss, None)]))
    beff = C.mean(axis=0) - C.mean()                 # block effects estimated from the checks
    res.table("Block effects (from checks)", ["Block", "Plots", "Check mean in block", "Block effect rⱼ"],
              [[blk, bsize[blk], C[:, j].mean(), beff[j]] for j, blk in enumerate(blocks)])
    bidx = {blk: j for j, blk in enumerate(blocks)}
    rows = [[e, "Check", "all", C[i].mean(), C[i].mean()] for i, e in enumerate(checks)]
    adj = []
    for e in tests:
        blk = where[e][0]
        val = cells[(blk, e)]
        adj.append(val - beff[bidx[blk]])
        rows.append([e, "Test", blk, val, adj[-1]])
    res.table("Adjusted means", ["Entry", "Type", "Block", "Observed / check mean", "Adjusted mean"], rows)
    p_chk, p_ent = _p_of(chk_ss, c - 1, err), _p_of(ent_adj, v - 1, err)
    se = [("Two check means", math.sqrt(2 * mse / b), p_chk),
          ("Two test entries in the same block", math.sqrt(2 * mse), p_ent),
          ("Two test entries in different blocks", math.sqrt(2 * mse * (1 + 1 / c)), p_ent),
          ("A test entry and a check mean", math.sqrt(mse * (1 + 1 / b + 1 / c - 1 / (b * c))), p_ent)]
    res.table("SE(d) and C.D.", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              [[lab, s] + _cd_cells(s, dfe, p) + [dfe] for lab, s, p in se])
    cd_note(res)
    gm = y.mean()
    res.table("General", ["Blocks", "Checks", "Test entries", "Grand mean", "Error MSS", "C.V. (%)"],
              [[b, c, n, gm, mse, math.sqrt(mse) / gm * 100]])
    res.note("Checks are the entries that occur in every block; test entries occur once. Error comes only from "
             f"the checks (RBD of {c} checks x {b} blocks, df = (b − 1)(c − 1) = {dfe}). Block effect rⱼ = mean "
             "of checks in block j − overall check mean; adjusted test mean = observed value − rⱼ. SE(d) "
             "is the exact standard error of each difference between least-squares means: checks √(2Me/b); tests in "
             "same block √(2Me); tests in different blocks √(2Me(1 + 1/c)); test vs check "
             "√(Me(1 + 1/b + 1/c − 1/(bc))). The C.D. of two checks follows the F test of Checks, the others that of "
             "Entries (adjusted for blocks).")
    res.data("ss", {"blk": blk_ss, "ent_adj": ent_adj, "chk": chk_ss, "test": test_ss, "tvc": tvc_ss,
                    "blk_adj": blk_adj, "ess": ess})
    res.data("adjusted", dict(zip(tests, adj)))
    res.data("se", [s for _, s, _ in se])
    return res


# ---------------------------------------------------------------- missing plot technique
def _ls_fit(y: np.ndarray, factors: list[np.ndarray], levels: list[int]):
    """Least squares on an additive model with the given factors. Returns SSE, X and the
    pseudo-inverse of X'X (for contrast variances)."""
    cols = [np.ones(len(y))]
    for f, k in zip(factors, levels):
        cols += [(f == lv).astype(float) for lv in range(1, k)]
    X = np.column_stack(cols)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    return float(resid @ resid), X, np.linalg.pinv(X.T @ X)


def _iterate_missing(Y: np.ndarray, miss: list[tuple[int, int]], formula):
    """Yates' iterative estimation: re-estimate each missing cell in turn (others held at their current
    estimates) until the estimates stop changing. formula(Y, i, j) sees Y with cell (i, j) set to 0."""
    Y = Y.copy()
    start = float(np.nanmean(Y))
    for i, j in miss:
        Y[i, j] = start
    scale = float(np.abs(Y).max()) or 1.0
    for it in range(1, 20001):
        change = 0.0
        for i, j in miss:
            old = Y[i, j]
            Y[i, j] = 0.0
            Y[i, j] = formula(Y, i, j)
            change = max(change, abs(Y[i, j] - old))
        if change < 1e-12 * scale:
            return Y, it
    raise ValueError("The missing values could not be estimated (too many are missing, or they sit in the same "
                     "treatment and replication). Check the marked cells.")


def _missing_cells(Y: np.ndarray, what_rows: str, what_cols: str):
    miss = [(int(i), int(j)) for i, j in np.argwhere(np.isnan(Y))]
    if not miss:
        raise ValueError("No missing values found. Mark missing plots with *, NA or a blank cell "
                         "(or use the ordinary analysis).")
    for i in range(Y.shape[0]):
        if np.isnan(Y[i]).all():
            raise ValueError(f"All values of {what_rows} {i + 1} are missing; it cannot be estimated.")
    for j in range(Y.shape[1]):
        if np.isnan(Y[:, j]).all():
            raise ValueError(f"All values of {what_cols} {j + 1} are missing; it cannot be estimated.")
    return miss


def _pairwise_sed(Pinv: np.ndarray, offset: int, t: int, mse: float):
    """t x t matrix of SE(d) between treatment LS means; treatment dummies start at column `offset`."""
    S = np.zeros((t, t))
    for i in range(t):
        for j in range(i + 1, t):
            cvec = np.zeros(Pinv.shape[0])
            if i > 0:
                cvec[offset + i - 1] = 1
            if j > 0:
                cvec[offset + j - 1] -= 1
            S[i, j] = S[j, i] = math.sqrt(mse * float(cvec @ Pinv @ cvec))
    return S


def _sed_rows(S: np.ndarray, names: list[str], has_missing: list[bool], dfe: int, p: float):
    """One row for each kind of comparison. Pairs share a row only when their SE(d) is the same; otherwise each pair has
    its own row, so every C.D. shown is the one that fits the pair it names."""
    t = len(names)
    rows = []
    complete = [i for i in range(t) if not has_missing[i]]
    lost = [i for i in range(t) if has_missing[i]]

    def add(label, pairs):
        s = [S[i, j] for i, j in pairs]
        if s and max(s) - min(s) <= 1e-9 * max(s):
            rows.append([label, float(np.mean(s))])
        else:
            rows.extend([f"{names[i]} vs {names[j]}", float(S[i, j])] for i, j in pairs)
    add("Two treatments without missing values", list(itertools.combinations(complete, 2)))
    for i in lost:
        add(f"{names[i]} (has missing value) vs "
            + ("another treatment" if len(lost) == 1 else "a treatment without missing values"),
            [(i, j) for j in complete])
    for i, j in itertools.combinations(lost, 2):
        rows.append([f"{names[i]} vs {names[j]} (both have missing values)", float(S[i, j])])
    return [[lab, s] + _cd_cells(s, dfe, p) + [dfe] for lab, s in rows]


def missing_rbd(matrix: np.ndarray, names: list[str] | None = None) -> Result:
    """RBD with missing plots. matrix: treatments x replications with NaN for missing cells."""
    Y0 = np.asarray(matrix, float)
    t, r = Y0.shape
    if t < 2 or r < 2:
        raise ValueError("Paste at least 2 treatments (rows) and 2 replications (columns).")
    miss = _missing_cells(Y0, "treatment", "replication")
    k = len(miss)
    dfe = (t - 1) * (r - 1) - k
    if dfe < 1:
        raise ValueError(f"{k} missing values are too many for this table: nothing is left to estimate the error. "
                         "Fewer missing plots, or more replications, are needed.")
    names = labels("T", t, names)

    def yates(Y, i, j):
        return (t * Y[i].sum() + r * Y[:, j].sum() - Y.sum()) / ((t - 1) * (r - 1))
    shift = float(np.nanmean(Y0))                    # estimates and SS on centred data; means on the original scale
    Z0 = Y0 - shift
    Zc, iters = _iterate_missing(Z0, miss, yates)
    Yc = Zc + shift
    c = rbd_core(Zc)
    obs = ~np.isnan(Y0)
    ti, bj = np.nonzero(obs)
    yv = Z0[ti, bj]
    sse_full, _, Pinv = _ls_fit(yv, [bj, ti], [r, t])
    sse_blocks, _, _ = _ls_fit(yv, [bj], [r])
    trss = sse_blocks - sse_full                     # exact treatment SS (adjusted for blocks)
    bias = c["trss"] - trss
    mse = c["ess"] / dfe
    _require_error(mse, dfe)
    err = (mse, dfe)
    res = Result(f"RBD with {k} missing value{'s' if k > 1 else ''} (Yates' missing plot technique)")
    res.table("Estimated missing values", ["Treatment", "Replication", "Estimated value"],
              [[names[i], f"R{j + 1}", Yc[i, j]] for i, j in miss])
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Replications", r - 1, c["rss"], err),
        ("Treatments (corrected for bias)", t - 1, trss, err),
        ("Error", dfe, c["ess"], None),
        ("Total", t * r - 1 - k, c["rss"] + trss + c["ess"], None)]))
    bias_rows = [["Treatment SS from completed data", c["trss"]], ["Bias", bias], ["Corrected treatment SS", trss]]
    if k == 1:
        i, j = miss[0]
        B = np.nansum(Z0[:, j])
        x = Zc[i, j]
        bias_rows.insert(2, ["Bias by Yates' formula [B − (t − 1)x]² / (t(t − 1))", (B - (t - 1) * x) ** 2 / (t * (t - 1))])
    res.table("Bias correction of treatment SS", ["Item", "Value"], bias_rows)
    means = Yc.mean(axis=1)
    res.table("Treatment means (with estimated values)", ["Treatment", "Missing plots", "Mean"],
              [[names[i], int(np.isnan(Y0[i]).sum()), means[i]] for i in range(t)])
    S = _pairwise_sed(Pinv, r, t, mse)
    res.table("SE(d) and C.D.", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              _sed_rows(S, names, [bool(np.isnan(Y0[i]).any()) for i in range(t)], dfe, _p_of(trss, t - 1, err)))
    cd_note(res)
    gm = Yc.mean()
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    res.note(f"Missing value x = (tT + rB − G)/((t − 1)(r − 1)) (Yates 1933), where T, B and G are the treatment, "
             f"replication and grand totals of the available values; with several missing plots the formula is "
             f"applied in turn until the estimates converge ({iters} iteration{'s' if iters > 1 else ''}). The "
             f"estimates are the least-squares values, so the error SS is exact; error and total df are reduced "
             f"by {k}. The treatment SS from the completed table is biased upwards; the corrected treatment SS is "
             "the exact least-squares (adjusted) SS — for a single missing value it equals Yates' bias correction. "
             "SE(d) is the exact standard error of the difference between least-squares treatment means "
             + ("(for one missing value: √(Me[2/r + t/(r(r − 1)(t − 1))]))." if k == 1 else "of each pair: use the row "
                "that names the two treatments being compared."))
    res.note("The Replications SS comes from the table completed with the estimated values, the usual textbook "
             "procedure, so its F test is approximate. Only the treatment SS is corrected for bias.")
    res.data("estimates", [float(Yc[i, j]) for i, j in miss])
    res.data("ss", {"rss": c["rss"], "trss": trss, "ess": c["ess"], "bias": bias})
    res.data("sed", S.tolist())
    return res


def missing_latin(values: np.ndarray, treatments: list[list[str]]) -> Result:
    """Latin square with missing plots (NaN cells)."""
    Y0 = np.asarray(values, float)
    m = Y0.shape[0]
    labs, T = _latin_layout(Y0, treatments)
    miss = _missing_cells(Y0, "row", "column")
    for lv in range(m):
        if np.isnan(Y0[T == lv]).all():
            raise ValueError(f"All plots of treatment {labs[lv]} are missing; it cannot be estimated.")
    k = len(miss)
    dfe = (m - 1) * (m - 2) - k
    if dfe < 1:
        raise ValueError(f"{k} missing values are too many for this table: nothing is left to estimate the error. "
                         "Fewer missing plots, or more replications, are needed.")

    def yates(Y, i, j):
        tt = Y[T == T[i, j]].sum()
        return (m * (Y[i].sum() + Y[:, j].sum() + tt) - 2 * Y.sum()) / ((m - 1) * (m - 2))
    shift = float(np.nanmean(Y0))
    Z0 = Y0 - shift
    Zc, iters = _iterate_missing(Z0, miss, yates)
    Yc = Zc + shift
    CF = Zc.sum() ** 2 / m ** 2
    rowss = (Zc.sum(axis=1) ** 2).sum() / m - CF
    colss = (Zc.sum(axis=0) ** 2).sum() / m - CF
    ttot = np.array([Yc[T == lv].sum() for lv in range(m)])
    trss_c = sum(Zc[T == lv].sum() ** 2 for lv in range(m)) / m - CF
    raw = (Yc ** 2).sum()
    tss = (Zc ** 2).sum() - CF
    ess = clean_ss(tss - rowss - colss - trss_c, tss, raw)
    obs = ~np.isnan(Y0)
    ri, cj = np.nonzero(obs)
    yv, tv = Z0[ri, cj], T[ri, cj]
    sse_full, _, Pinv = _ls_fit(yv, [ri, cj, tv], [m, m, m])
    sse_rc, _, _ = _ls_fit(yv, [ri, cj], [m, m])
    trss = sse_rc - sse_full
    mse = ess / dfe
    _require_error(mse, dfe)
    err = (mse, dfe)
    res = Result(f"Latin Square with {k} missing value{'s' if k > 1 else ''} (missing plot technique)")
    res.table("Estimated missing values", ["Row", "Column", "Treatment", "Estimated value"],
              [[f"Row {i + 1}", f"Col {j + 1}", labs[T[i, j]], Yc[i, j]] for i, j in miss])
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Rows", m - 1, rowss, err), ("Columns", m - 1, colss, err),
        ("Treatments (corrected for bias)", m - 1, trss, err),
        ("Error", dfe, ess, None), ("Total", m * m - 1 - k, rowss + colss + trss + ess, None)]))
    bias_rows = [["Treatment SS from completed data", trss_c], ["Bias", trss_c - trss], ["Corrected treatment SS", trss]]
    if k == 1:
        i, j = miss[0]
        G, R, Cc = np.nansum(Z0), np.nansum(Z0[i]), np.nansum(Z0[:, j])
        Tt = np.nansum(Z0[T == T[i, j]])
        bias_rows.insert(2, ["Bias by formula [G − R − C − (m − 1)T]² / ((m − 1)(m − 2))²",
                             (G - R - Cc - (m - 1) * Tt) ** 2 / ((m - 1) * (m - 2)) ** 2])
    res.table("Bias correction of treatment SS", ["Item", "Value"], bias_rows)
    res.table("Treatment means (with estimated values)", ["Treatment", "Missing plots", "Mean"],
              [[labs[lv], int(np.isnan(Y0[T == lv]).sum()), ttot[lv] / m] for lv in range(m)])
    S = _pairwise_sed(Pinv, 1 + 2 * (m - 1), m, mse)
    res.table("SE(d) and C.D.", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              _sed_rows(S, labs, [bool(np.isnan(Y0[T == lv]).any()) for lv in range(m)], dfe,
                        _p_of(trss, m - 1, err)))
    cd_note(res)
    gm = Yc.mean()
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    res.note(f"Missing value x = [m(R + C + T) − 2G]/((m − 1)(m − 2)), with R, C, T and G the row, column, "
             f"treatment and grand totals of the available values; several missing plots are estimated in turn "
             f"until convergence ({iters} iteration{'s' if iters > 1 else ''}). Error and total df are reduced by "
             f"{k}. The corrected treatment SS is the exact least-squares SS adjusted for rows and columns (equal "
             "to the classical bias correction for one missing value). SE(d) is exact for least-squares means"
             + ("." if k == 1 else ": use the row that names the two treatments being compared."))
    res.note("The Rows and Columns SS come from the table completed with the estimated values, the usual textbook "
             "procedure, so their F tests are approximate. Only the treatment SS is corrected for bias.")
    res.data("estimates", [float(Yc[i, j]) for i, j in miss])
    res.data("ss", {"rows": rowss, "cols": colss, "trss": trss, "ess": ess, "bias": trss_c - trss})
    res.data("sed", S.tolist())
    return res
