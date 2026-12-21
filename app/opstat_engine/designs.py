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
from .common import Result, clean_ss, f_test, labels, sig_mark, t_crit
from .compare import METHOD_LABEL, compare_means, letter_groups, protect, protect_note, srange_cdf, srange_ppf


# ---------------------------------------------------------------- helpers
def natural_key(s: str):
    """Sort 'T2' before 'T10'."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def _require_error(mse, dfe):
    """F, SE and C.D. need a positive error mean square."""
    if dfe < 1:
        raise ValueError("There is nothing left to estimate the experimental error from: each treatment has only one "
                         "value. At least one treatment needs two or more replications.")
    if mse <= 0:
        raise ValueError("The replications agree perfectly (the error variation is zero), so F, SE and C.D. cannot "
                         "be calculated. This usually means the same numbers were pasted twice or a column was copied; "
                         "check the data.")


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


def _se_cd_row(label, sed, df, sem=None):
    return [label, sem if sem is not None else sed / math.sqrt(2), sed,
            t_crit(0.05, df) * sed, t_crit(0.01, df) * sed, df]


SE_COLS = ["Comparison", "SE(m) ±", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"]


def treatment_p(res) -> float | None:
    """The p value of the Treatments row of the latest ANOVA table in res (None when there is none)."""
    for sec in reversed(res.sections):
        if sec.get("type") == "table" and "ANOVA" in sec.get("heading", ""):
            for row in sec["rows"]:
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
    n_i = np.array([len(g) for g in data])
    N = n_i.sum()
    GT = sum(g.sum() for g in data)
    CF = GT ** 2 / N
    tss = sum((g ** 2).sum() for g in data) - CF
    trss = sum(g.sum() ** 2 / len(g) for g in data) - CF
    ess = clean_ss(tss - trss, tss)
    dft, dfe = t - 1, N - t
    _require_error(ess, dfe)
    mse = ess / dfe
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
        res.table("SE and C.D.", SE_COLS, [_se_cd_row("Treatments", sed, dfe)])
        r_eff = r
    else:
        rows = []
        for i, j in itertools.combinations(range(t), 2):
            sed = math.sqrt(mse * (1 / n_i[i] + 1 / n_i[j]))
            rows.append([f"{names[i]} vs {names[j]}", sed, t_crit(0.05, dfe) * sed, t_crit(0.01, dfe) * sed,
                         abs(means[i] - means[j])])
        res.table("Pairwise SE(d) and C.D. (unequal replication)",
                  ["Pair", "SE(d)", "C.D. (5%)", "C.D. (1%)", "|Difference|"], rows)
        r_eff = t / (1 / n_i).sum()
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    add_assumption_checks(res, np.concatenate([g - g.mean() for g in data]), data)
    _add_comparison(res, names, means, mse, dfe, r_eff, method, reps=[int(k) for k in n_i])
    res.data("mse", mse)
    res.data("F", trss / dft / mse)
    return res


# ---------------------------------------------------------------- RBD
def rbd_core(Y: np.ndarray):
    t, r = Y.shape
    GT = Y.sum()
    CF = GT ** 2 / (t * r)
    tss = (Y ** 2).sum() - CF
    rss = (Y.sum(axis=0) ** 2).sum() / t - CF
    trss = (Y.sum(axis=1) ** 2).sum() / r - CF
    ess = clean_ss(tss - rss - trss, tss)
    dfe = (t - 1) * (r - 1)
    return dict(t=t, r=r, GT=GT, CF=CF, tss=tss, rss=rss, trss=trss, ess=ess, dfe=dfe, mse=ess / dfe,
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
    res.table("SE and C.D.", SE_COLS, [_se_cd_row("Treatments", sed, c["dfe"])])
    gm = c["GT"] / (t * r)
    _, p = f_test(c["mst"], c["mse"], t - 1, c["dfe"])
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
def latin_square(values: list[list[float]], treatments: list[list[str]], method: str = "lsd") -> Result:
    Y = np.asarray(values, float)
    m = Y.shape[0]
    if Y.shape != (m, m) or len(treatments) != m or any(len(r) != m for r in treatments):
        raise ValueError("A Latin square has as many rows as columns (e.g. 4 × 4). Paste a square grid of values, and "
                         "a grid of treatment letters of the same size in the second box.")
    labs = sorted({str(x).strip() for row in treatments for x in row}, key=natural_key)
    if len(labs) != m:
        raise ValueError(f"A {m} × {m} Latin square has {m} treatments, but the treatment grid has {len(labs)} "
                         f"different letters ({', '.join(labs[:8])}). Check the treatment letters.")
    GT = Y.sum()
    CF = GT ** 2 / m ** 2
    tss = (Y ** 2).sum() - CF
    rowss = (Y.sum(axis=1) ** 2).sum() / m - CF
    colss = (Y.sum(axis=0) ** 2).sum() / m - CF
    ttot = {l: 0.0 for l in labs}
    for i in range(m):
        for j in range(m):
            ttot[str(treatments[i][j]).strip()] += Y[i, j]
    trss = sum(v ** 2 for v in ttot.values()) / m - CF
    ess = clean_ss(tss - rowss - colss - trss, tss)
    dfe = (m - 1) * (m - 2)
    _require_error(ess, dfe)
    mse = ess / dfe
    res = Result("Latin Square Design (LSD)")
    e = (mse, dfe)
    res.table("ANOVA", ANOVA_COLS, _anova_rows([
        ("Rows", m - 1, rowss, e), ("Columns", m - 1, colss, e), ("Treatments", m - 1, trss, e),
        ("Error", dfe, ess, None), ("Total", m * m - 1, tss, None)]))
    means = [ttot[l] / m for l in labs]
    res.table("Treatment means", ["Treatment", "Mean"], [[l, mm] for l, mm in zip(labs, means)])
    res.table("SE and C.D.", SE_COLS, [_se_cd_row("Treatments", math.sqrt(2 * mse / m), dfe)])
    gm = GT / m ** 2
    res.table("General", ["Grand mean", "C.V. (%)"], [[gm, math.sqrt(mse) / gm * 100]])
    tm = np.array([[ttot[str(treatments[i][j]).strip()] / m for j in range(m)] for i in range(m)])
    fitted = Y.mean(axis=1)[:, None] + Y.mean(axis=0)[None, :] + tm - 2 * gm
    add_assumption_checks(res, Y - fitted, [[Y[i, j] for i in range(m) for j in range(m)
                                              if str(treatments[i][j]).strip() == l] for l in labs])
    _add_comparison(res, labs, means, mse, dfe, m, method)
    res.data("mse", mse)
    return res


# ---------------------------------------------------------------- factorial
def _factorial_ss(arr: np.ndarray, nfac: int):
    """arr shape: levels... x reps. Returns dict effect(tuple of factor idx) -> SS (balanced)."""
    N = arr.size
    CF = arr.sum() ** 2 / N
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
            ss[S] = val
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
    tss = (Y ** 2).sum() - CF
    N = Y.size
    design = design.lower()
    entries = []
    rep_ss = 0.0
    if design == "rbd":
        rep_ss = (Y.sum(axis=0) ** 2).sum() / Y.shape[0] - CF
    treat_ss = sum(ss.values())
    ess = clean_ss(tss - treat_ss - rep_ss, tss)
    t = Y.shape[0]
    dfe = (t - 1) * (r - 1) if design == "rbd" else t * (r - 1)
    _require_error(ess, dfe)
    mse = ess / dfe
    err = (mse, dfe)
    if design == "rbd":
        entries.append(("Replications", r - 1, rep_ss, err))
    entries.append(("Treatment combinations", t - 1, treat_ss, err))
    effect_df = {}
    for S, v in ss.items():
        name = " x ".join(fn[i] for i in S)
        df = int(np.prod([levels[i] - 1 for i in S]))
        effect_df[S] = df
        entries.append(("   " + name, df, v, err))
    entries += [("Error", dfe, ess, None), ("Total", N - 1, tss, None)]
    res = Result(f"{nfac}-Factor Factorial in {'RBD' if design == 'rbd' else 'CRD'}")
    res.table("ANOVA", ANOVA_COLS, _anova_rows(entries))
    se_rows = []
    for S in ss:
        name = " x ".join(fn[i] for i in S)
        n_mean = N / int(np.prod([levels[i] for i in S]))
        sed = math.sqrt(2 * mse / n_mean)
        se_rows.append(_se_cd_row(name, sed, dfe))
    res.table("SE and C.D.", SE_COLS, se_rows)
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
            res.table(f"{METHOD_LABEL[method]} — {fn[i]}", [fn[i], "Mean", "Group"], rows)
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
                          ["Combination", "Mean", "Group"], rows)
    res.data("ss", {"x".join(map(str, k)): float(v) for k, v in ss.items()})
    res.data("mse", mse)
    return res


# ---------------------------------------------------------------- split plot
def _weighted_t(alpha, e1, df1, e2, df2, w1, w2):
    """Cochran-Cox weighted t for comparisons involving two error terms:
    t' = (w1*E1*t1 + w2*E2*t2) / (w1*E1 + w2*E2)."""
    return _weighted_t_n(alpha, [(w1, e1, df1), (w2, e2, df2)])


def _weighted_t_n(alpha, terms):
    """Weighted t over any number of (weight, error MS, error df) terms."""
    num = sum(w * e * t_crit(alpha, df) for w, e, df in terms)
    return num / sum(w * e for w, e, _ in terms)


def _satterthwaite_df(terms):
    """Satterthwaite degrees of freedom of sum(w*E) over (weight, error MS, error df) terms.
    A single term returns its own df exactly."""
    tot = sum(w * e for w, e, _ in terms)
    return tot ** 2 / sum((w * e) ** 2 / df for w, e, df in terms)


def _slice_comparison(res, method, title, outer_label, outer_names, level_label, level_names, means,
                      terms, divisor, errors):
    """Simple-effect comparison of the levels of one factor inside each 'outer' cell.
    means[o][l] = mean of level l in outer cell o; Var(difference) = 2*sum(w*E)/divisor.
    Tukey adds a letters table and a pairwise table (Satterthwaite df when several errors are
    combined); LSD uses the weighted-t C.D.; DMRT is defined only for a single error term."""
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
        res.table(f"{METHOD_LABEL['dmrt']} — {title} (Error {errors})", [outer_label, level_label, "Mean", "Group"], rows)
        return True
    if method == "lsd":
        cd = _weighted_t_n(0.05, terms) * sed
        head = f"LSD — {title} ({'Error ' + errors if single else 'weighted t'}, C.D. = {cd:.4f})"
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
    res.table(head, [outer_label, level_label, "Mean", "Group"], rows)
    if method == "tukey":
        res.table(f"Tukey pairwise comparisons — {title}",
                  [outer_label, "Comparison", "Mean diff.", "SE(d)", "q", "Adjusted p", "Sig."], prow)
        res.note(f"{title}: SE(d) = {sed:.4f}, df = {nu:.4f}"
                 f"{'' if single else ' (Satterthwaite)'}, q(0.05; {k}, df) = {hsd / s:.4f}, HSD = {hsd:.4f}.")
    return True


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
    arr = Y.reshape(a, b, r)
    N = Y.size
    CF = Y.sum() ** 2 / N
    tss = (Y ** 2).sum() - CF
    rep_ss = (arr.sum(axis=(0, 1)) ** 2).sum() / (a * b) - CF
    A_ss = (arr.sum(axis=(1, 2)) ** 2).sum() / (b * r) - CF
    AR = arr.sum(axis=1)  # a x r
    main_ss = (AR ** 2).sum() / b - CF
    ea_ss = main_ss - rep_ss - A_ss
    B_ss = (arr.sum(axis=(0, 2)) ** 2).sum() / (a * r) - CF
    AB_ss = (arr.sum(axis=2) ** 2).sum() / r - CF - A_ss - B_ss
    eb_ss = tss - main_ss - B_ss - AB_ss
    df_ea, df_eb = (r - 1) * (a - 1), a * (b - 1) * (r - 1)
    Ea, Eb = ea_ss / df_ea, eb_ss / df_eb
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
    tw = _weighted_t(0.05, Eb, df_eb, Ea, df_ea, b - 1, 1)
    tw1 = _weighted_t(0.01, Eb, df_eb, Ea, df_ea, b - 1, 1)
    sed_ab = math.sqrt(2 * ((b - 1) * Eb + Ea) / (r * b))
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row(f"{A} (main plot means)", math.sqrt(2 * Ea / (r * b)), df_ea),
        _se_cd_row(f"{B} (sub plot means)", math.sqrt(2 * Eb / (r * a)), df_eb),
        _se_cd_row(f"{B} at same level of {A}", math.sqrt(2 * Eb / r), df_eb),
        [f"{A} at same or different {B}", sed_ab / math.sqrt(2), sed_ab, tw * sed_ab, tw1 * sed_ab, "weighted t"],
    ])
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
        res.table(f"{METHOD_LABEL[method]} — {A} (Error a)", [A, "Mean", "Group"], rows)
        rows, _ = compare_means(list(lb), list(mAB.mean(axis=0)), Eb, df_eb, r * a, method)
        res.table(f"{METHOD_LABEL[method]} — {B} (Error b)", [B, "Mean", "Group"], rows)
        # interaction: B compared within each level of A uses Error (b) with r replications
        for i in range(a):
            rows, _ = compare_means(list(lb), list(mAB[i]), Eb, df_eb, r, method)
            res.table(f"{METHOD_LABEL[method]} — {B} within {la[i]} (Error b)", [B, "Mean", "Group"], rows)
        # A within each level of B mixes both errors; only the weighted-t C.D. (LSD) is defined
        if method == "lsd":
            cd = tw * sed_ab
            for j in range(b):
                tags = letter_groups(list(mAB[:, j]), lambda p: cd)
                rows = sorted([[la[i], mAB[i, j], tags[i]] for i in range(a)], key=lambda x: -x[1])
                res.table(f"LSD — {A} within {lb[j]} (weighted t, C.D. = {cd:.4f})", [A, "Mean", "Group"], rows)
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
    arr = Y.reshape(a, b, r)
    N = Y.size
    CF = Y.sum() ** 2 / N
    tss = (Y ** 2).sum() - CF
    R_ss = (arr.sum(axis=(0, 1)) ** 2).sum() / (a * b) - CF
    A_ss = (arr.sum(axis=(1, 2)) ** 2).sum() / (b * r) - CF
    B_ss = (arr.sum(axis=(0, 2)) ** 2).sum() / (a * r) - CF
    ea_ss = (arr.sum(axis=1) ** 2).sum() / b - CF - R_ss - A_ss
    eb_ss = (arr.sum(axis=0) ** 2).sum() / a - CF - R_ss - B_ss
    AB_ss = (arr.sum(axis=2) ** 2).sum() / r - CF - A_ss - B_ss
    ec_ss = tss - R_ss - A_ss - B_ss - ea_ss - eb_ss - AB_ss
    dfa, dfb, dfc = (r - 1) * (a - 1), (r - 1) * (b - 1), (r - 1) * (a - 1) * (b - 1)
    Ea, Eb, Ec = ea_ss / dfa, eb_ss / dfb, ec_ss / dfc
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
    t3 = [_weighted_t(al, Ec, dfc, Eb, dfb, a - 1, 1) for al in (0.05, 0.01)]
    t4 = [_weighted_t(al, Ec, dfc, Ea, dfa, b - 1, 1) for al in (0.05, 0.01)]
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row(f"{A} means", math.sqrt(2 * Ea / (r * b)), dfa),
        _se_cd_row(f"{B} means", math.sqrt(2 * Eb / (r * a)), dfb),
        [f"{B} at same {A}", sed3 / math.sqrt(2), sed3, t3[0] * sed3, t3[1] * sed3, "weighted t"],
        [f"{A} at same {B}", sed4 / math.sqrt(2), sed4, t4[0] * sed4, t4[1] * sed4, "weighted t"],
    ])
    gm = Y.mean()
    res.table("General", ["Grand mean", "C.V.(a) %", "C.V.(b) %", "C.V.(c) %"],
              [[gm] + [math.sqrt(e) / gm * 100 for e in (Ea, Eb, Ec)]])
    mAB = arr.mean(axis=2)
    res.table(f"Means {A} x {B}", [f"{A} \\ {B}"] + list(lb) + [f"Mean {A}"],
              [[la[i]] + list(mAB[i]) + [mAB[i].mean()] for i in range(a)] +
              [[f"Mean {B}"] + list(mAB.mean(axis=0)) + [gm]])
    if method and method != "none":
        rows, _ = compare_means(list(la), list(mAB.mean(axis=1)), Ea, dfa, r * b, method)
        res.table(f"{METHOD_LABEL[method]} — {A} (Error a)", [A, "Mean", "Group"], rows)
        rows, _ = compare_means(list(lb), list(mAB.mean(axis=0)), Eb, dfb, r * a, method)
        res.table(f"{METHOD_LABEL[method]} — {B} (Error b)", [B, "Mean", "Group"], rows)
        # Within-level comparisons mix Error (c) with Error (a) or (b); only the weighted-t C.D. is defined
        if method == "lsd":
            cd3, cd4 = t3[0] * sed3, t4[0] * sed4
            for i in range(a):
                tags = letter_groups(list(mAB[i]), lambda p: cd3)
                rows = sorted([[lb[j], mAB[i, j], tags[j]] for j in range(b)], key=lambda x: -x[1])
                res.table(f"LSD — {B} within {la[i]} (weighted t, C.D. = {cd3:.4f})", [B, "Mean", "Group"], rows)
            for j in range(b):
                tags = letter_groups(list(mAB[:, j]), lambda p: cd4)
                rows = sorted([[la[i], mAB[i, j], tags[i]] for i in range(a)], key=lambda x: -x[1])
                res.table(f"LSD — {A} within {lb[j]} (weighted t, C.D. = {cd4:.4f})", [A, "Mean", "Group"], rows)
        else:
            res.note(f"Comparisons of {B} within {A} and {A} within {B} involve two error terms; use the "
                     "weighted-t C.D. in the SE table (or choose LSD) for those.")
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
    if min(a, b, c) < 2 or Y.shape[1] < 2:
        raise ValueError("Each factor needs at least 2 levels, and the data needs at least 2 replications (columns).")
    r = Y.shape[1]
    arr = Y.reshape(a, b, c, r)
    N = Y.size
    CF = Y.sum() ** 2 / N

    def ss(axes_kept):
        tot = arr.sum(axis=tuple(x for x in range(4) if x not in axes_kept))
        return (tot ** 2).sum() / (N / tot.size) - CF
    tss = (Y ** 2).sum() - CF
    R_ss, A_ss, B_ss, C_ss = ss((3,)), ss((0,)), ss((1,)), ss((2,))
    main_ss = ss((0, 3))
    Ea_ss = main_ss - R_ss - A_ss
    AB_ss = ss((0, 1)) - A_ss - B_ss
    sub_ss = ss((0, 1, 3))
    Eb_ss = sub_ss - main_ss - B_ss - AB_ss
    AC_ss = ss((0, 2)) - A_ss - C_ss
    BC_ss = ss((1, 2)) - B_ss - C_ss
    ABC_ss = ss((0, 1, 2)) - A_ss - B_ss - C_ss - AB_ss - AC_ss - BC_ss
    Ec_ss = tss - sub_ss - C_ss - AC_ss - BC_ss - ABC_ss
    dfa, dfb, dfc = (r - 1) * (a - 1), a * (r - 1) * (b - 1), a * b * (r - 1) * (c - 1)
    Ea, Eb, Ec = Ea_ss / dfa, Eb_ss / dfb, Ec_ss / dfc
    A, B, C = names
    la, lb, lc = _level_labels(level_names, names, (a, b, c))
    res = Result("Split-Split Plot Design (main plots in RBD)")
    ea, eb, ec = (Ea, dfa), (Eb, dfb), (Ec, dfc)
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

    def weighted(label, terms, denom):
        """terms: (weight, E, df); SE(d) = sqrt(2 * sum(w*E) / denom)."""
        sed = math.sqrt(2 * sum(w * e for w, e, _ in terms) / denom)
        t5, t1 = _weighted_t_n(0.05, terms), _weighted_t_n(0.01, terms)
        return [label, sed / math.sqrt(2), sed, t5 * sed, t1 * sed, "weighted t"]
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row(f"{A} means", math.sqrt(2 * Ea / (r * b * c)), dfa),
        _se_cd_row(f"{B} means", math.sqrt(2 * Eb / (r * a * c)), dfb),
        _se_cd_row(f"{C} means", math.sqrt(2 * Ec / (r * a * b)), dfc),
        _se_cd_row(f"{B} at same {A}", math.sqrt(2 * Eb / (r * c)), dfb),
        weighted(f"{A} at same {B}", [(b - 1, Eb, dfb), (1, Ea, dfa)], r * b * c),
        _se_cd_row(f"{C} at same {A}", math.sqrt(2 * Ec / (r * b)), dfc),
        weighted(f"{A} at same {C}", [(c - 1, Ec, dfc), (1, Ea, dfa)], r * b * c),
        _se_cd_row(f"{C} at same {B}", math.sqrt(2 * Ec / (r * a)), dfc),
        weighted(f"{B} at same {C}", [(c - 1, Ec, dfc), (1, Eb, dfb)], r * a * c),
        _se_cd_row(f"{C} at same {A} x {B}", math.sqrt(2 * Ec / r), dfc),
        weighted(f"{B} at same {A} x {C}", [(c - 1, Ec, dfc), (1, Eb, dfb)], r * c),
        weighted(f"{A} at same {B} x {C}", [(b * (c - 1), Ec, dfc), (b - 1, Eb, dfb), (1, Ea, dfa)], r * b * c),
    ])
    gm = Y.mean()
    res.table("General", ["Grand mean", "C.V.(a) %", "C.V.(b) %", "C.V.(c) %"],
              [[gm] + [math.sqrt(e) / gm * 100 for e in (Ea, Eb, Ec)]])
    m = arr.mean(axis=3)  # a x b x c
    res.table(f"Means {A} x {B} x {C}", [f"{A} {B} \\ {C}"] + list(lc) + [f"Mean {A}x{B}"],
              [[f"{la[i]} {lb[j]}"] + list(m[i, j]) + [m[i, j].mean()] for i in range(a) for j in range(b)])
    for (x, y, ax, lx, ly) in ((A, B, 2, la, lb), (A, C, 1, la, lc), (B, C, 0, lb, lc)):
        mm = m.mean(axis=ax)
        res.table(f"Two-way means {x} x {y}", [f"{x} \\ {y}"] + list(ly) + [f"Mean {x}"],
                  [[lx[i]] + list(mm[i]) + [mm[i].mean()] for i in range(len(lx))] +
                  [[f"Mean {y}"] + list(mm.mean(axis=0)) + [gm]])
    if method and method != "none":
        for lab, lv, mean_, E, df, n, err in ((A, la, m.mean(axis=(1, 2)), Ea, dfa, r * b * c, "a"),
                                              (B, lb, m.mean(axis=(0, 2)), Eb, dfb, r * a * c, "b"),
                                              (C, lc, m.mean(axis=(0, 1)), Ec, dfc, r * a * b, "c")):
            rows, _ = compare_means(list(lv), list(mean_), E, df, n, method)
            res.table(f"{METHOD_LABEL[method]} — {lab} (Error {err})", [lab, "Mean", "Group"], rows)
        rows = []
        for i in range(a):
            for j in range(b):
                cr, _ = compare_means(list(lc), list(m[i, j]), Ec, dfc, r, method)
                rows += [[f"{la[i]} {lb[j]}", nm, mv, g] for nm, mv, g in cr]
        res.table(f"{METHOD_LABEL[method]} — {C} within each {A} x {B} (Error c)",
                  [f"{A} x {B}", C, "Mean", "Group"], rows)
        if simple != "none":
            _split_split_simple(res, method, simple, m, (a, b, c), r, (Ea, Eb, Ec), (dfa, dfb, dfc), names, (la, lb, lc))
    res.data("E", [Ea, Eb, Ec])
    return res


def _split_split_simple(res, method, simple, m, dims, r, Es, dfs, names, labels):
    """Simple-effect comparisons for the split-split plot; m = cell means (a x b x c)."""
    a, b, c = dims
    Ea, Eb, Ec = Es
    dfa, dfb, dfc = dfs
    A, B, C = names
    na, nb, nc = (list(lab) for lab in labels)
    ea, eb, ec = (Ea, dfa), (Eb, dfb), (Ec, dfc)
    T = lambda w, e: (w, e[0], e[1])
    # (title, outer label, outer names, level label, level names, means[outer][level], terms, divisor, errors)
    bac = (f"{B} within each {A} x {C}", f"{A} x {C}", [f"{x} {z}" for x in na for z in nc], B, nb,
           [m[i, :, k] for i in range(a) for k in range(c)], [T(c - 1, ec), T(1, eb)], r * c, "b + c")
    slices = [bac]
    if simple == "all":
        slices += [
            (f"{A} within each {B} x {C}", f"{B} x {C}", [f"{y} {z}" for y in nb for z in nc], A, na,
             [m[:, j, k] for j in range(b) for k in range(c)],
             [T(b * (c - 1), ec), T(b - 1, eb), T(1, ea)], r * b * c, "a + b + c"),
            (f"{A} within each {B}", B, nb, A, na, [m[:, j, :].mean(axis=1) for j in range(b)],
             [T(b - 1, eb), T(1, ea)], r * b * c, "a + b"),
            (f"{A} within each {C}", C, nc, A, na, [m[:, :, k].mean(axis=1) for k in range(c)],
             [T(c - 1, ec), T(1, ea)], r * b * c, "a + c"),
            (f"{B} within each {C}", C, nc, B, nb, [m[:, :, k].mean(axis=0) for k in range(c)],
             [T(c - 1, ec), T(1, eb)], r * a * c, "b + c"),
            (f"{B} within each {A}", A, na, B, nb, [m[i].mean(axis=1) for i in range(a)],
             [T(1, eb)], r * c, "b"),
            (f"{C} within each {A}", A, na, C, nc, [m[i].mean(axis=0) for i in range(a)],
             [T(1, ec)], r * b, "c"),
            (f"{C} within each {B}", B, nb, C, nc, [m[:, j, :].mean(axis=0) for j in range(b)],
             [T(1, ec)], r * a, "c"),
        ]
    skipped = False
    for sl in slices:
        if not _slice_comparison(res, method, *sl):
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
    t, r = mats[0].shape
    if any(m.shape != (t, r) for m in mats):
        raise ValueError("Every environment (block of rows) must have the same treatments and the same number of "
                         "replications. Separate environments with one empty row and check that each block has the same "
                         "size.")
    names = labels("T", t, names)
    enames = list(env_names) if env_names and len(env_names) == e else [f"E{i + 1}" for i in range(e)]
    cores = [rbd_core(m) for m in mats]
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
    CF = allY.sum() ** 2 / N
    tss = (allY ** 2).sum() - CF
    E_ss = (allY.sum(axis=(1, 2)) ** 2).sum() / (t * r) - CF
    RinE_ss = sum(c["rss"] for c in cores)
    T_ss = (allY.sum(axis=(0, 2)) ** 2).sum() / (e * r) - CF
    TE_ss = (allY.sum(axis=2) ** 2).sum() / r - CF - E_ss - T_ss
    pe_ss = sum(c["ess"] for c in cores)
    df_pe = e * dfe1
    mpe = pe_ss / df_pe
    mte = TE_ss / ((t - 1) * (e - 1))
    res.table("Pooled ANOVA", ANOVA_COLS, _anova_rows([
        ("Environments", e - 1, E_ss, (RinE_ss / (e * (r - 1)), e * (r - 1))),
        ("Replications within Env.", e * (r - 1), RinE_ss, (mpe, df_pe)),
        ("Treatments", t - 1, T_ss, (mte, (t - 1) * (e - 1))),
        ("Treatments x Env.", (t - 1) * (e - 1), TE_ss, (mpe, df_pe)),
        ("Pooled error", df_pe, pe_ss, None),
        ("Total", N - 1, tss, None),
    ]))
    res.note("Treatments are tested against T x E (environments random); Environments against Reps within Env.")
    means = allY.mean(axis=(0, 2))
    res.table("Treatment means", ["Treatment"] + enames + ["Pooled mean"],
              [[names[k]] + list(allY[:, k, :].mean(axis=1)) + [means[k]] for k in range(t)])
    res.table("SE and C.D.", SE_COLS, [
        _se_cd_row("Treatments (pooled, vs T x E)", math.sqrt(2 * mte / (r * e)), (t - 1) * (e - 1)),
        _se_cd_row("T x E (vs pooled error)", math.sqrt(2 * mpe / r), df_pe),
    ])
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
    CF = y.sum() ** 2 / N
    tss = (y ** 2).sum() - CF
    btot = {blk: sum(v for (bb, _), v in cells.items() if bb == blk) for blk in blocks}
    bsize = {blk: sum(1 for (bb, _) in cells if bb == blk) for blk in blocks}
    blk_ss = sum(btot[k] ** 2 / bsize[k] for k in blocks) - CF
    C = np.array([[cells[(blk, e)] for blk in blocks] for e in checks])      # checks x blocks
    core = rbd_core(C)
    ess, dfe = core["ess"], core["dfe"]
    mse = ess / dfe
    ytest = np.array([cells[(where[e][0], e)] for e in tests])
    chk_ss = core["trss"]
    test_ss = (ytest ** 2).sum() - ytest.sum() ** 2 / n
    tvc_ss = C.sum() ** 2 / C.size + ytest.sum() ** 2 / n - CF
    ent_unadj = chk_ss + test_ss + tvc_ss
    ent_adj = tss - blk_ss - ess
    blk_adj = tss - ent_unadj - ess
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
    se = [("Two check means", math.sqrt(2 * mse / b)),
          ("Two test entries in the same block", math.sqrt(2 * mse)),
          ("Two test entries in different blocks", math.sqrt(2 * mse * (1 + 1 / c))),
          ("A test entry and a check mean", math.sqrt(mse * (b + 1) * (c + 1) / (b * c)))]
    res.table("SE(d) and C.D.", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              [[lab, s, t_crit(0.05, dfe) * s, t_crit(0.01, dfe) * s, dfe] for lab, s in se])
    gm = y.mean()
    res.table("General", ["Blocks", "Checks", "Test entries", "Grand mean", "Error MSS", "C.V. (%)"],
              [[b, c, n, gm, mse, math.sqrt(mse) / gm * 100]])
    res.note("Checks are the entries that occur in every block; test entries occur once. Error comes only from "
             f"the checks (RBD of {c} checks x {b} blocks, df = (b − 1)(c − 1) = {dfe}). Block effect rⱼ = mean "
             "of checks in block j − overall check mean; adjusted test mean = observed value − rⱼ. SE(d) "
             "(Federer 1956): checks √(2Me/b); tests in same block √(2Me); tests in different blocks "
             "√(2Me(1 + 1/c)); test vs check √(Me(b + 1)(c + 1)/(bc)).")
    res.data("ss", {"blk": blk_ss, "ent_adj": ent_adj, "chk": chk_ss, "test": test_ss, "tvc": tvc_ss,
                    "blk_adj": blk_adj, "ess": ess})
    res.data("adjusted", dict(zip(tests, adj)))
    res.data("se", [s for _, s in se])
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
    scale = max(1.0, float(np.abs(Y).max()))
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


def _sed_rows(S: np.ndarray, names: list[str], has_missing: list[bool], dfe: int):
    t = len(names)
    rows = []
    full = [(i, j) for i in range(t) for j in range(i + 1, t) if not has_missing[i] and not has_missing[j]]
    if full:
        rows.append(["Two treatments without missing values", float(np.mean([S[i, j] for i, j in full]))])
    for i in range(t):
        if has_missing[i]:
            rows.append([f"{names[i]} (has missing value) vs another treatment",
                         float(np.mean([S[i, j] for j in range(t) if j != i]))])
    return [[lab, s, t_crit(0.05, dfe) * s, t_crit(0.01, dfe) * s, dfe] for lab, s in rows]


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
    Yc, iters = _iterate_missing(Y0, miss, yates)
    c = rbd_core(Yc)
    obs = ~np.isnan(Y0)
    ti, bj = np.nonzero(obs)
    yv = Y0[ti, bj]
    sse_full, _, Pinv = _ls_fit(yv, [bj, ti], [r, t])
    sse_blocks, _, _ = _ls_fit(yv, [bj], [r])
    trss = sse_blocks - sse_full                     # exact treatment SS (adjusted for blocks)
    bias = c["trss"] - trss
    mse = c["ess"] / dfe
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
        B = np.nansum(Y0[:, j])
        x = Yc[i, j]
        bias_rows.insert(2, ["Bias by Yates' formula [B − (t − 1)x]² / (t(t − 1))", (B - (t - 1) * x) ** 2 / (t * (t - 1))])
    res.table("Bias correction of treatment SS", ["Item", "Value"], bias_rows)
    means = Yc.mean(axis=1)
    res.table("Treatment means (with estimated values)", ["Treatment", "Missing plots", "Mean"],
              [[names[i], int(np.isnan(Y0[i]).sum()), means[i]] for i in range(t)])
    S = _pairwise_sed(Pinv, r, t, mse)
    res.table("SE(d) and C.D.", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              _sed_rows(S, names, [bool(np.isnan(Y0[i]).any()) for i in range(t)], dfe))
    gm = Yc.mean()
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    res.note(f"Missing value x = (tT + rB − G)/((t − 1)(r − 1)) (Yates 1933), where T, B and G are the treatment, "
             f"replication and grand totals of the available values; with several missing plots the formula is "
             f"applied in turn until the estimates converge ({iters} iteration{'s' if iters > 1 else ''}). The "
             f"estimates are the least-squares values, so the error SS is exact; error and total df are reduced "
             f"by {k}. The treatment SS from the completed table is biased upwards; the corrected treatment SS is "
             "the exact least-squares (adjusted) SS — for a single missing value it equals Yates' bias correction. "
             "SE(d) is the exact standard error of the difference between least-squares treatment means "
             + ("(for one missing value: √(Me[2/r + t/(r(r − 1)(t − 1))]))." if k == 1 else "(averaged over pairs)."))
    res.data("estimates", [float(Yc[i, j]) for i, j in miss])
    res.data("ss", {"rss": c["rss"], "trss": trss, "ess": c["ess"], "bias": bias})
    res.data("sed", S.tolist())
    return res


def missing_latin(values: np.ndarray, treatments: list[list[str]]) -> Result:
    """Latin square with missing plots (NaN cells)."""
    Y0 = np.asarray(values, float)
    m = Y0.shape[0]
    if Y0.shape != (m, m) or len(treatments) != m or any(len(row) != m for row in treatments):
        raise ValueError("A Latin square has as many rows as columns (e.g. 4 × 4). Paste a square grid of values, and "
                         "a grid of treatment letters of the same size in the second box.")
    labs = sorted({str(x).strip() for row in treatments for x in row}, key=natural_key)
    if len(labs) != m:
        raise ValueError(f"A {m} × {m} Latin square has {m} treatments, but the treatment grid has {len(labs)} "
                         f"different letters ({', '.join(labs[:8])}). Check the treatment letters.")
    T = np.array([[labs.index(str(x).strip()) for x in row] for row in treatments])
    if any(sorted(T[i]) != list(range(m)) or sorted(T[:, i]) != list(range(m)) for i in range(m)):
        raise ValueError("Each treatment label must occur exactly once in every row and every column.")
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
    Yc, iters = _iterate_missing(Y0, miss, yates)
    CF = Yc.sum() ** 2 / m ** 2
    rowss = (Yc.sum(axis=1) ** 2).sum() / m - CF
    colss = (Yc.sum(axis=0) ** 2).sum() / m - CF
    ttot = np.array([Yc[T == lv].sum() for lv in range(m)])
    trss_c = (ttot ** 2).sum() / m - CF
    tss = (Yc ** 2).sum() - CF
    ess = clean_ss(tss - rowss - colss - trss_c, tss)
    obs = ~np.isnan(Y0)
    ri, cj = np.nonzero(obs)
    yv, tv = Y0[ri, cj], T[ri, cj]
    sse_full, _, Pinv = _ls_fit(yv, [ri, cj, tv], [m, m, m])
    sse_rc, _, _ = _ls_fit(yv, [ri, cj], [m, m])
    trss = sse_rc - sse_full
    mse = ess / dfe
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
        G, R, Cc = np.nansum(Y0), np.nansum(Y0[i]), np.nansum(Y0[:, j])
        Tt = np.nansum(Y0[T == T[i, j]])
        bias_rows.insert(2, ["Bias by formula [G − R − C − (m − 1)T]² / ((m − 1)(m − 2))²",
                             (G - R - Cc - (m - 1) * Tt) ** 2 / ((m - 1) * (m - 2)) ** 2])
    res.table("Bias correction of treatment SS", ["Item", "Value"], bias_rows)
    res.table("Treatment means (with estimated values)", ["Treatment", "Missing plots", "Mean"],
              [[labs[lv], int(np.isnan(Y0[T == lv]).sum()), ttot[lv] / m] for lv in range(m)])
    S = _pairwise_sed(Pinv, 1 + 2 * (m - 1), m, mse)
    res.table("SE(d) and C.D.", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              _sed_rows(S, labs, [bool(np.isnan(Y0[T == lv]).any()) for lv in range(m)], dfe))
    gm = Yc.mean()
    res.table("General", ["Grand mean", "C.V. (%)", "Error MSS"], [[gm, math.sqrt(mse) / gm * 100, mse]])
    res.note(f"Missing value x = [m(R + C + T) − 2G]/((m − 1)(m − 2)), with R, C, T and G the row, column, "
             f"treatment and grand totals of the available values; several missing plots are estimated in turn "
             f"until convergence ({iters} iteration{'s' if iters > 1 else ''}). Error and total df are reduced by "
             f"{k}. The corrected treatment SS is the exact least-squares SS adjusted for rows and columns (equal "
             "to the classical bias correction for one missing value). SE(d) is exact for least-squares means.")
    res.data("estimates", [float(Yc[i, j]) for i, j in miss])
    res.data("ss", {"rows": rowss, "cols": colss, "trss": trss, "ess": ess, "bias": trss_c - trss})
    res.data("sed", S.tolist())
    return res
