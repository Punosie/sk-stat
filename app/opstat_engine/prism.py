"""Advanced analyses with publication graphs: column statistics and normality, outliers, one-way and two-way ANOVA
with multiple comparisons, Fisher's exact test, dose-response (4PL) curve fitting and survival
(Kaplan-Meier, log-rank). Results carry chart sections that the UI draws as graphs."""
from __future__ import annotations

import itertools
import math

import numpy as np
from scipy import optimize, special, stats

from .common import CELL_OFFSET, Result, Sig, clean_ss, labels
from .compare import dunnett_crit, dunnett_pvalue, srange_cdf, srange_ppf

_Z975 = float(stats.norm.ppf(0.975))  # exact 97.5% normal quantile (1.959964...), not the rounded 1.96

POSTHOC = {"tukey": "Tukey", "bonferroni": "Bonferroni", "sidak": "Šidák", "holm": "Holm-Šidák",
           "dunnett": "Dunnett (vs control)", "fisher": "Fisher's LSD (uncorrected)"}


def stars(p) -> str:
    """Significance summary: ns, *, **, ***, ****."""
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return ""
    mark = "****" if p <= 1e-4 else "***" if p <= 1e-3 else "**" if p <= 0.01 else "*" if p <= 0.05 else "ns"
    return Sig(mark, float(p))


def _clean_groups(groups, names, min_n=2):
    gs = [np.asarray([v for v in g if not math.isnan(v)], float) for g in groups]
    names = labels("Group ", len(gs), names)
    for nm, g in zip(names, gs):
        if len(g) < min_n:
            raise ValueError(f"'{nm}' needs at least {min_n} values.")
    return gs, names


def _err(g, kind):
    """Half-width of the error bar for a sample."""
    n = len(g)
    sd = g.std(ddof=1) if n > 1 else 0.0
    if kind == "sem":
        return sd / math.sqrt(n)
    if kind == "ci":
        return stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n) if n > 1 else 0.0
    return sd


ERR_LABEL = {"sd": "Mean ± SD", "sem": "Mean ± SEM", "ci": "Mean with 95% CI"}


def _bars_chart(res, title, names, gs, err="sd", ylabel="Value"):
    res.chart("bars", title, {
        "ylabel": ylabel, "err_label": ERR_LABEL[err],
        "groups": [{"name": nm, "mean": float(g.mean()), "err": float(_err(g, err)), "points": [float(v) for v in g]}
                   for nm, g in zip(names, gs)]})


# ---------------------------------------------------------------- column statistics & normality
def _anderson_darling(x):
    """A² for normality with estimated mean/SD and its p-value (D'Agostino & Stephens 1986)."""
    n = len(x)
    z = np.sort((x - x.mean()) / x.std(ddof=1))
    F = np.clip(stats.norm.cdf(z), 1e-300, 1 - 1e-16)
    i = np.arange(1, n + 1)
    a2 = -n - np.sum((2 * i - 1) * (np.log(F) + np.log(1 - F[::-1]))) / n
    a2s = a2 * (1 + 0.75 / n + 2.25 / n ** 2)
    if a2s >= 0.6:
        p = math.exp(1.2937 - 5.709 * a2s + 0.0186 * a2s ** 2)
    elif a2s >= 0.34:
        p = math.exp(0.9177 - 4.279 * a2s - 1.38 * a2s ** 2)
    elif a2s >= 0.2:
        p = 1 - math.exp(-8.318 + 42.796 * a2s - 59.938 * a2s ** 2)
    else:
        p = 1 - math.exp(-13.436 + 101.14 * a2s - 223.73 * a2s ** 2)
    return float(a2), float(min(max(p, 0.0), 1.0))


def column_stats(columns: list[list[float]], names: list[str] | None = None, err: str = "sd") -> Result:
    gs, names = _clean_groups(columns, names, min_n=3)
    res = Result("Column Statistics and Normality Tests")
    rows = []
    for nm, g in zip(names, gs):
        n = len(g)
        flat = np.ptp(g) == 0
        sd = 0.0 if flat else g.std(ddof=1)
        sem = sd / math.sqrt(n)
        h = stats.t.ppf(0.975, n - 1) * sem
        q1, med, q3 = np.percentile(g, [25, 50, 75])
        gmean = float(stats.gmean(g)) if (g > 0).all() else "NA"
        rows.append([nm, n, g.min(), q1, med, q3, g.max(), g.max() - g.min(), g.mean(), sd, sem, g.mean() - h,
                     g.mean() + h, sd / g.mean() * 100 if g.mean() else "NA", gmean,
                     "NA" if flat else float(stats.skew(g, bias=False)),
                     float(stats.kurtosis(g, bias=False)) if n > 3 and not flat else "NA", g.sum()])
    res.table("Descriptive statistics", ["Column", "N", "Minimum", "25% percentile", "Median", "75% percentile",
                                         "Maximum", "Range", "Mean", "SD", "SEM", "Lower 95% CI", "Upper 95% CI",
                                         "CV (%)", "Geometric mean", "Skewness", "Kurtosis", "Sum"], rows)
    nrows, flat = [], []
    for nm, g in zip(names, gs):
        if np.ptp(g) == 0:
            flat.append(nm)
            nrows.append([nm] + ["NA (no variation)", "NA", "NA"] * 3)
            continue
        sw = stats.shapiro(g)
        a2, pad = _anderson_darling(g)
        if len(g) >= 8:
            k2 = stats.normaltest(g)
            dp = [float(k2.statistic), float(k2.pvalue), "Yes" if k2.pvalue > 0.05 else "No"]
        else:
            dp = ["NA (n < 8)", "NA", "NA"]
        nrows.append([nm, float(sw.statistic), float(sw.pvalue), "Yes" if sw.pvalue > 0.05 else "No",
                      *dp, a2, pad, "Yes" if pad > 0.05 else "No"])
    res.table("Normality tests (α = 0.05)", ["Column", "Shapiro-Wilk W", "p", "Passed?", "D'Agostino-Pearson K²", "p",
                                             "Passed?", "Anderson-Darling A²", "p", "Passed?"], nrows)
    res.note("“Passed” means the data are consistent with a normal distribution (p > 0.05); it does not prove "
             "normality. Percentiles use linear interpolation. 95% CI of the mean uses t on n − 1 df. Anderson-Darling p: "
             "D'Agostino & Stephens (1986) formula on A²* = A²(1 + 0.75/n + 2.25/n²), as in R nortest::ad.test.")
    if flat:
        res.note(f"Normality could not be tested for {', '.join(flat)}: every value is the same.", "Warning")
    _bars_chart(res, "Column means", names, gs, err)
    res.chart("box", "Box and whiskers (min to max)", {"groups": [
        {"name": nm, "min": float(g.min()), "q1": float(np.percentile(g, 25)), "median": float(np.median(g)),
         "q3": float(np.percentile(g, 75)), "max": float(g.max())} for nm, g in zip(names, gs)]})
    res.data("rows", rows)
    return res


def grubbs(x: list[float], alpha: float = 0.05) -> Result:
    """Iterative two-sided Grubbs' test (extreme studentized deviate)."""
    data = [v for v in x if not math.isnan(v)]
    if len(data) < 3:
        raise ValueError("Grubbs' test needs at least 3 values.")
    res = Result("Outlier Detection — Grubbs' Test (two-sided, iterative)")
    removed, steps = [], []
    work = list(data)
    while len(work) >= 3:
        a = np.asarray(work)
        n = len(a)
        sd = a.std(ddof=1)
        if sd == 0:
            break
        idx = int(np.argmax(np.abs(a - a.mean())))
        G = abs(a[idx] - a.mean()) / sd
        tc = stats.t.ppf(1 - alpha / (2 * n), n - 2)
        Gcrit = (n - 1) / math.sqrt(n) * math.sqrt(tc ** 2 / (n - 2 + tc ** 2))
        denom = (n - 1) ** 2 - n * G ** 2
        p = 0.0 if denom <= 0 else min(1.0, 2 * n * stats.t.sf(math.sqrt(n * (n - 2) * G ** 2 / denom), n - 2))
        out = G > Gcrit
        steps.append([len(steps) + 1, n, float(a[idx]), a.mean(), sd, G, Gcrit, p, "Outlier" if out else "Not an outlier"])
        if not out:
            break
        removed.append(float(a[idx]))
        work.pop(idx)
    res.table("Steps", ["Step", "N", "Most extreme value", "Mean", "SD", "G", f"Critical G (α = {alpha})", "p-value (Bonferroni bound 2n·P(t > T), capped at 1)",
                        "Decision"], steps)
    res.table("Summary", ["Outliers found", "Outlier values", "Values kept"],
              [[len(removed), ", ".join(f"{v:g}" for v in removed) or "none", len(work)]])
    res.note("G = max|xᵢ − x̄| / SD. Critical G = ((n − 1)/√n)·√(t²/(n − 2 + t²)) with t at α/(2n) on n − 2 df. The p-value is min(1, 2n·P(t₍n−2₎ > t)) with t = √(n(n − 2)G² / ((n − 1)² − nG²)), "
             "This is a Bonferroni bound: it equals R outliers::grubbs.test(two.sided = TRUE) when p ≤ 0.5 and is exact for p < 0.05. "
             "When G reaches its largest possible value, (n − 1)/√n, t is infinite and p = 0. "
             "The test assumes the data, apart from outliers, are sampled from a normal distribution; detected "
             "outliers are removed one at a time and the test repeated.")
    res.data("removed", removed)
    return res


# ---------------------------------------------------------------- one-way ANOVA
def _pairwise(method, names, means, ns, mse, dfe, alpha=0.05):
    """All-pairs multiple comparisons with pooled variance. Returns (rows, number of comparisons)."""
    k = len(means)
    pairs = list(itertools.combinations(range(k), 2))
    m = len(pairs)
    out = []
    raw = []
    for i, j in pairs:
        d = means[i] - means[j]
        se = math.sqrt(mse * (1 / ns[i] + 1 / ns[j]))
        t = d / se
        p_unadj = 2 * stats.t.sf(abs(t), dfe)
        raw.append((i, j, d, se, t, p_unadj))
    order = np.argsort([r[5] for r in raw])
    holm = [None] * m
    if method == "holm":
        running = 0.0
        for rank, idx in enumerate(order):
            adj = 1 - (1 - raw[idx][5]) ** (m - rank)
            running = max(running, adj)
            holm[idx] = min(1.0, running)
    for n_, (i, j, d, se, t, pu) in enumerate(raw):
        if method == "tukey":
            q = abs(d) / (se / math.sqrt(2))
            p = max(0.0, 1 - srange_cdf(q, k, dfe))
            h = srange_ppf(1 - alpha, k, float(dfe)) / math.sqrt(2) * se
            stat = q
        elif method == "bonferroni":
            p = min(1.0, pu * m)
            h = stats.t.ppf(1 - alpha / (2 * m), dfe) * se
            stat = t
        elif method == "sidak":
            p = 1 - (1 - pu) ** m
            h = stats.t.ppf(1 - (1 - (1 - alpha) ** (1 / m)) / 2, dfe) * se
            stat = t
        elif method == "holm":
            p = holm[n_]
            h = None
            stat = t
        else:  # fisher
            p = pu
            h = stats.t.ppf(1 - alpha / 2, dfe) * se
            stat = t
        out.append([f"{names[i]} vs. {names[j]}", d, d - h if h is not None else "NA", d + h if h is not None else "NA",
                    stat, p, stars(p), "Yes" if p <= alpha else "No"])
    return out, m


def one_way_anova(groups: list[list[float]], names: list[str] | None = None, posthoc: str = "tukey",
                  control: int = 1, err: str = "sd") -> Result:
    gs, names = _clean_groups(groups, names)
    k = len(gs)
    if k < 2:
        raise ValueError("One-way ANOVA needs at least two groups (columns).")
    ns = np.array([len(g) for g in gs])
    means = np.array([g.mean() for g in gs])
    N = ns.sum()
    allv = np.concatenate(gs)
    gm = allv.mean()
    ssb = float((ns * (means - gm) ** 2).sum())
    ssw = float(sum(((g - g.mean()) ** 2).sum() for g in gs))
    dfb, dfw = k - 1, int(N - k)
    if dfw < 1:
        raise ValueError("Each group has only one value, so the variation within groups cannot be estimated. "
                         "Add replicate values (more rows in each column).")
    if np.ptp(allv) == 0:
        raise ValueError("All the values are the same, so there is nothing to compare. Check the data.")
    if all(np.ptp(g) == 0 for g in gs):
        raise ValueError("Every value within each group is the same, so the variation within groups is zero and F "
                         "cannot be calculated. Enter the individual replicate values, not the mean repeated.")
    if posthoc == "dunnett" and not 1 <= int(control) <= k:
        raise ValueError(f"The control group for Dunnett's test must be a number from 1 to {k} (the position of the "
                         f"control column); {control} was given.")
    msb, msw = ssb / dfb, ssw / dfw
    F = msb / msw
    p = float(stats.f.sf(F, dfb, dfw))
    res = Result("One-way ANOVA")
    res.table("Data summary", ["Group", "N", "Mean", "SD", "SEM", "Lower 95% CI", "Upper 95% CI"],
              [[nm, len(g), g.mean(), g.std(ddof=1), g.std(ddof=1) / math.sqrt(len(g)),
                g.mean() - _err(g, "ci"), g.mean() + _err(g, "ci")] for nm, g in zip(names, gs)])
    res.table("ANOVA table", ["Source of variation", "SS", "DF", "MS", "F (DFn, DFd)", "P value", "Summary"],
              [["Treatment (between columns)", ssb, dfb, msb, f"F ({dfb}, {dfw}) = {F:.4f}", p, stars(p)],
               ["Residual (within columns)", ssw, dfw, msw, None, None, None],
               ["Total", ssb + ssw, int(N - 1), None, None, None, None]])
    # Welch's ANOVA (unequal variances)
    var = np.array([g.var(ddof=1) for g in gs])
    rows_v = []
    if all(np.ptp(g) > 0 for g in gs):
        w = ns / var
        mw = (w * means).sum() / w.sum()
        A = (w * (means - mw) ** 2).sum() / (k - 1)
        lam = ((1 - w / w.sum()) ** 2 / (ns - 1)).sum()
        Fw = A / (1 + 2 * (k - 2) / (k ** 2 - 1) * lam)
        dfw2 = (k ** 2 - 1) / (3 * lam)
        pw = float(stats.f.sf(Fw, k - 1, dfw2))
        bf = stats.levene(*gs, center="median")
        bt = stats.bartlett(*gs)
        rows_v = [["Brown-Forsythe test", float(bf.statistic), f"({k - 1}, {dfw})", float(bf.pvalue), stars(bf.pvalue)],
                  ["Bartlett's test", float(bt.statistic), str(k - 1), float(bt.pvalue), stars(bt.pvalue)],
                  ["Welch's ANOVA (does not assume equal SDs)", float(Fw), f"({k - 1}, {dfw2:.4f})", pw, stars(pw)]]
        res.table("Equal-variance tests and Welch's ANOVA", ["Test", "Statistic", "DF", "P value", "Summary"], rows_v)
    res.table("Goodness of fit", ["R squared", "Number of groups", "Total values"], [[ssb / (ssb + ssw), k, int(N)]])
    if posthoc and posthoc != "none":
        title = f"Multiple comparisons — {POSTHOC[posthoc]}"
        if posthoc == "dunnett":
            ci = int(control) - 1
            others = [i for i in range(k) if i != ci]
            ratios = [ns[i] / ns[ci] for i in others]
            crit = dunnett_crit(ratios, dfw, 0.95)
            rows = []
            for i in others:
                d = means[i] - means[ci]
                se_d = math.sqrt(msw * (1 / ns[i] + 1 / ns[ci]))
                t_d = d / se_d
                p_d = dunnett_pvalue(t_d, ratios, dfw)
                rows.append([f"{names[i]} vs. {names[ci]}", d, d - crit * se_d, d + crit * se_d,
                             float(t_d), p_d, stars(p_d), "Yes" if p_d <= 0.05 else "No"])
            stat_lab = "t"
        else:
            rows, _ = _pairwise(posthoc, names, means, ns, msw, dfw)
            stat_lab = "q" if posthoc == "tukey" else "t"
        res.table(title, ["Comparison", "Mean diff.", "95% CI lower", "95% CI upper", stat_lab, "Adjusted P value",
                          "Summary", "Significant?"], rows)
        res.note("P values are adjusted for multiple comparisons (family-wise α = 0.05) and use the pooled residual "
                 "SD from the ANOVA. Tukey uses Tukey-Kramer for unequal n; Holm-Šidák gives no confidence intervals.")
    _bars_chart(res, "Group means", names, gs, err)
    res.data("anova", {"ssb": ssb, "ssw": ssw, "F": F, "p": p, "dfb": dfb, "dfw": dfw})
    if rows_v:
        res.data("welch", {"F": float(Fw), "df2": float(dfw2), "p": pw})
    return res


# ---------------------------------------------------------------- two-way ANOVA
def _effect_coding(levels: np.ndarray, k: int) -> np.ndarray:
    X = np.zeros((len(levels), k - 1))
    for c in range(k - 1):
        X[:, c] = (levels == c).astype(float) - (levels == k - 1).astype(float)
    return X


def _mean_sd(v) -> str:
    """'mean ± SD (n)'; a single value has no SD."""
    return f"{v.mean():.4f}" + (f" ± {v.std(ddof=1):.4f}" if len(v) > 1 else "") + f" (n={len(v)})"


def _sse(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ beta
    return float(r @ r)


def two_way_anova(grid: np.ndarray, reps: int, row_names: list[str] | None = None, col_names: list[str] | None = None,
                  factor_names=("Row factor", "Column factor"), posthoc: str = "sidak", compare: str = "cols_in_rows",
                  err: str = "sd") -> Result:
    """Grouped table: rows = levels of factor A; columns = levels of factor B, each with `reps`
    sub-columns of replicate values (blank/NaN allowed). Type III sums of squares (unbalanced data OK)."""
    G = np.asarray(grid, float)
    a = G.shape[0]
    if reps < 1 or G.shape[1] % reps:
        raise ValueError(f"The data has {G.shape[1]} value columns, which cannot be split into groups of {reps} "
                         f"replicates. Check 'Replicates per cell': each level of the column factor needs exactly {reps} "
                         "side-by-side columns.")
    b = G.shape[1] // reps
    if a < 2 or b < 2:
        raise ValueError("Two-way ANOVA needs at least 2 rows (levels of the row factor) and 2 column groups.")
    A, B = factor_names
    rn = labels(f"{A} ", a, row_names)
    cn = labels(f"{B} ", b, col_names)
    ia, ib, y = [], [], []
    cells = {}
    for i in range(a):
        for j in range(b):
            vals = [v for v in G[i, j * reps:(j + 1) * reps] if not math.isnan(v)]
            if not vals:
                raise ValueError(f"{rn[i]} with {cn[j]} has no values; every combination needs at least one.")
            cells[(i, j)] = np.asarray(vals)
            ia += [i] * len(vals)
            ib += [j] * len(vals)
            y += vals
    ia, ib, y = np.array(ia), np.array(ib), np.array(y, float)
    N = len(y)
    one = np.ones((N, 1))
    XA, XB = _effect_coding(ia, a), _effect_coding(ib, b)
    XAB = np.column_stack([XA[:, p] * XB[:, q] for p in range(a - 1) for q in range(b - 1)])
    interaction = N > a * b
    full = np.hstack([one, XA, XB, XAB]) if interaction else np.hstack([one, XA, XB])
    sse = _sse(full, y)
    dfe = N - full.shape[1]
    if dfe < 1:
        raise ValueError("Each combination has only one value, so the error cannot be estimated. Add replicates.")
    sst = float(((y - y.mean()) ** 2).sum())
    if np.ptp(y) == 0:
        raise ValueError("All the values are the same, so there is nothing to compare. Check the data.")
    if interaction and all(np.ptp(v) == 0 for v in cells.values()):
        raise ValueError("Every value within each combination is the same, so the error is zero and F cannot be "
                         "calculated. Enter the individual replicate values, not the mean repeated.")
    if not interaction and clean_ss(sse, sst, float((y ** 2).sum())) == 0:
        raise ValueError("The two factors explain the data exactly, so the error is zero and F cannot be calculated. "
                         "Check the data, or add replicates.")
    mse = sse / dfe
    if interaction:
        ss_ab = _sse(np.hstack([one, XA, XB]), y) - sse
        ss_a = _sse(np.hstack([one, XB, XAB]), y) - sse
        ss_b = _sse(np.hstack([one, XA, XAB]), y) - sse
    else:
        ss_ab = None
        ss_a = _sse(np.hstack([one, XB]), y) - sse
        ss_b = _sse(np.hstack([one, XA]), y) - sse
    res = Result("Two-way ANOVA" + ("" if interaction else " (no replicates — additive model, no interaction)"))
    rows = []
    entries = ([("Interaction", ss_ab, (a - 1) * (b - 1))] if interaction else []) + \
              [(A, ss_a, a - 1), (B, ss_b, b - 1)]
    stats_out = {}
    for src, ss, df in entries:
        F = (ss / df) / mse
        p = float(stats.f.sf(F, df, dfe))
        stats_out[src] = (ss, df, F, p)
        rows.append([src, ss, df, ss / df, f"F ({df}, {dfe}) = {F:.4f}", p, stars(p), ss / sst * 100])
    rows.append(["Residual", sse, dfe, mse, None, None, None, sse / sst * 100])
    res.table("ANOVA table (Type III sums of squares)", ["Source of variation", "SS", "DF", "MS", "F (DFn, DFd)",
                                                          "P value", "Summary", "% of total variation"], rows)
    balanced = len({len(v) for v in cells.values()}) == 1
    res.table("Data summary", ["Number of rows", "Number of column groups", "Total values", "Balanced"],
              [[a, b, N, "Yes" if balanced else "No (Type III SS used)"]])
    res.table("Cell means", [f"{A} \\ {B}"] + [f"{c} (mean ± SD, n)" for c in cn],
              [[rn[i]] + [_mean_sd(cells[(i, j)]) for j in range(b)] for i in range(a)])
    if posthoc and posthoc != "none" and posthoc in ("tukey", "sidak", "bonferroni", "fisher"):
        out = []
        if compare == "rows_in_cols":
            families = [(cn[j], [rn[i] for i in range(a)], [cells[(i, j)] for i in range(a)]) for j in range(b)]
            fam_label = f"Within each {B}, compare {A}"
        else:
            families = [(rn[i], [cn[j] for j in range(b)], [cells[(i, j)] for j in range(b)]) for i in range(a)]
            fam_label = f"Within each {A}, compare {B}"
        for fam, nms, cg in families:
            rws, _ = _pairwise(posthoc, nms, [c.mean() for c in cg], [len(c) for c in cg], mse, dfe)
            out += [[fam] + r for r in rws]
        res.table(f"Multiple comparisons — {POSTHOC[posthoc]}: {fam_label}",
                  ["Family", "Comparison", "Mean diff.", "95% CI lower", "95% CI upper", "q" if posthoc == "tukey" else "t",
                   "Adjusted P value", "Summary", "Significant?"], out)
        res.note("Comparisons use the pooled residual MS of the two-way ANOVA; P values are adjusted within each "
                 "family.")
    res.chart("grouped", "Cell means", {
        "err_label": ERR_LABEL[err], "categories": rn,
        "series": [{"name": cn[j], "means": [float(cells[(i, j)].mean()) for i in range(a)],
                    "errs": [float(_err(cells[(i, j)], err)) for i in range(a)]} for j in range(b)]})
    res.data("anova", {k: {"ss": v[0], "df": v[1], "F": v[2], "p": v[3]} for k, v in stats_out.items()})
    res.data("mse", mse)
    return res


# ---------------------------------------------------------------- contingency
def fisher_exact(table: list[list[float]]) -> Result:
    T = np.asarray(table, float)
    if T.shape != (2, 2) or (T < 0).any() or (T != np.round(T)).any():
        raise ValueError("Enter a 2 x 2 table of counts (whole numbers).")
    T = T.astype(int)
    p = float(stats.fisher_exact(T).pvalue)
    orc = stats.contingency.odds_ratio(T, kind="conditional")
    oci = orc.confidence_interval(0.95)
    a_, b_, c_, d_ = T.ravel()
    res = Result("Fisher's Exact Test (2 x 2)")
    res.table("Contingency table", ["", "Outcome 1", "Outcome 2", "Total"],
              [["Group 1", a_, b_, a_ + b_], ["Group 2", c_, d_, c_ + d_], ["Total", a_ + c_, b_ + d_, T.sum()]])
    rows = [["Fisher's exact test (two-sided)", p, stars(p)]]
    if (T.sum(axis=0) > 0).all() and (T.sum(axis=1) > 0).all():
        chi = stats.chi2_contingency(T, correction=True)
        rows.append(["Chi-square with Yates correction (for comparison)", float(chi.pvalue), stars(chi.pvalue)])
    res.table("P values", ["Test", "P value", "Summary"], rows)
    eff = [["Odds ratio (conditional MLE)", float(orc.statistic), float(oci.low), float(oci.high)]]
    if a_ + b_ > 0 and c_ + d_ > 0 and c_ > 0 and a_ > 0:
        rr = (a_ / (a_ + b_)) / (c_ / (c_ + d_))
        se = math.sqrt(1 / a_ - 1 / (a_ + b_) + 1 / c_ - 1 / (c_ + d_))
        eff.append(["Relative risk (Katz log method)", rr, rr * math.exp(-_Z975 * se), rr * math.exp(_Z975 * se)])
    res.table("Effect size", ["Measure", "Value", "95% CI lower", "95% CI upper"], eff)
    res.note("The conditional maximum-likelihood odds ratio and its exact interval match R's fisher.test.")
    res.data("p", p)
    res.data("or", float(orc.statistic))
    return res


# ---------------------------------------------------------------- dose-response
def _4pl(x, bottom, top, logec50, hill):
    """x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hill > 0, Top if Hill < 0."""
    x = np.asarray(x, float)
    fin = np.isfinite(x)
    z = np.empty_like(x)
    with np.errstate(over="ignore"):
        z[fin] = 10 ** ((logec50 - x[fin]) * hill)
    z[~fin] = 0.0 if hill < 0 else (np.inf if hill > 0 else 1.0)
    return bottom + (top - bottom) / (1 + z)


def _4pl_jacobian(x, bottom, top, logec50, hill):
    """Exact derivatives of _4pl with respect to Bottom, Top, LogEC50 and HillSlope. A zero dose sits on the limit of
    the curve, so it says nothing about LogEC50 or HillSlope."""
    fin = np.isfinite(x)
    d = np.where(fin, logec50 - np.where(fin, x, 0.0), 0.0)
    f = np.where(fin, special.expit(-math.log(10) * d * hill), 0.0 if hill > 0 else (1.0 if hill < 0 else 0.5))
    g = np.where(fin, -(top - bottom) * f * (1 - f) * math.log(10), 0.0)
    return np.column_stack([1 - f, f, g * hill, g * d])


def _fit_4pl(X, Y, p0):
    """Least-squares fit, iterated until the parameters stop changing. Returns (parameters, (J'J)⁻¹, whether the data
    determine all four parameters). Y should be centred and scaled, so that no tolerance depends on its units."""
    fit = optimize.least_squares(lambda p: _4pl(X, *p) - Y, p0, jac=lambda p: _4pl_jacobian(X, *p), method="lm",
                                 x_scale="jac", ftol=1e-15, xtol=1e-15, gtol=1e-15, max_nfev=20000)
    if fit.status == 0:
        raise RuntimeError("no convergence")

    def step(p):
        J = _4pl_jacobian(X, *p)
        norm = np.linalg.norm(J, axis=0)
        flat = norm.min() < 1e-6                     # a parameter that no longer moves the curve, e.g. a vertical step
        norm[norm == 0] = 1.0
        d, _, rank, _ = np.linalg.lstsq(J / norm, Y - _4pl(X, *p), rcond=1e-10)
        return d / norm, float(np.linalg.norm(d)), rank == 4 and not flat
    # Levenberg-Marquardt stops when the residual SS no longer falls, which fixes the parameters to only about half of
    # the digits; Gauss-Newton steps finish the job, for as long as each step is shorter than the one before.
    p = fit.x
    d, size, determined = step(p)
    for _ in range(200):
        if not determined or size < 1e-14:
            break
        d2, size2, det2 = step(p + d)
        if not det2 or not size2 < size:
            break
        p, d, size = p + d, d2, size2
    J = _4pl_jacobian(X, *p)
    norm = np.linalg.norm(J, axis=0)
    norm[norm == 0] = 1.0
    cov = np.linalg.pinv(J / norm) / norm[:, None]
    return p, cov @ cov.T, determined and size < 1e-7


def dose_response(x: list[float], ys: list[list[float]], x_is_log: bool = False) -> Result:
    """Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·HillSlope)), X = log10(conc).
    x: concentrations (zero allowed: the curve's limit is used, as in R's drc) or log10 concentrations;
    ys: replicate responses per x (NaN allowed)."""
    xv, yv = [], []
    for i, (xi, row) in enumerate(zip(x, ys), 1):
        for v in row:
            if not math.isnan(v):
                if math.isnan(xi):
                    raise ValueError(f"Row {i + CELL_OFFSET.get()[0]} has no concentration but has a response. Enter its "
                                     "concentration (0 for the untreated control) or remove that row.")
                if not x_is_log and xi < 0:
                    raise ValueError("Concentrations cannot be negative.")
                xv.append(xi if x_is_log else (math.log10(xi) if xi > 0 else -math.inf))
                yv.append(v)
    X, Y = np.asarray(xv), np.asarray(yv)
    if len(np.unique(X)) < 4 or len(Y) < 5:
        raise ValueError("A four-parameter fit needs at least 4 different concentrations and 5 values.")
    if np.ptp(Y) == 0:
        raise ValueError("Every response is the same, so there is no dose-response curve to fit.")
    shift = float(Y.mean())                          # the fit works on centred, scaled responses
    scale = float((Y - shift).std())
    Z = (Y - shift) / scale
    lo, hi = float(Z.min()), float(Z.max())
    fin = np.isfinite(X)
    xs = np.unique(X[fin])
    mid = xs[np.argmin(np.abs([Z[X == u].mean() - (lo + hi) / 2 for u in xs]))]
    slope0 = 1.0 if np.corrcoef(np.where(fin, X, xs.min() - 1), Z)[0, 1] >= 0 else -1.0
    try:
        pz, cov, determined = _fit_4pl(X, Z, [lo, hi, mid, slope0])
    except RuntimeError:
        raise ValueError("The curve fit did not converge; check that the data follow a sigmoidal dose-response.") from None
    resid = Z - _4pl(X, *pz)
    df = len(Y) - 4
    if df < 1:
        raise ValueError("Not enough points for a four-parameter fit.")
    unit = np.array([scale, scale, 1.0, 1.0])
    popt = pz * unit + [shift, shift, 0.0, 0.0]
    pcov = cov * float(resid @ resid) / df * np.outer(unit, unit)
    ssr = float(resid @ resid) * scale ** 2
    sst = float((Z ** 2).sum()) * scale ** 2
    se = np.sqrt(np.diag(pcov))
    tq = stats.t.ppf(0.975, df)
    names = ["Bottom", "Top", "LogEC50", "HillSlope"]
    with np.errstate(over="ignore"):                 # a limit beyond the largest number is shown blank
        ec50 = [float(v) for v in 10 ** (popt[2] + tq * se[2] * np.array([0.0, -1.0, 1.0]))]
    res = Result("Nonlinear Regression — Dose-Response (Four-Parameter Logistic)")
    res.table("Best-fit values", ["Parameter", "Best-fit value", "Std. error", "95% CI lower", "95% CI upper"],
              [[n, v, s, v - tq * s, v + tq * s] for n, v, s in zip(names, popt, se)] +
              [["EC50", ec50[0], None, ec50[1], ec50[2]],
               ["Span (Top − Bottom)", popt[1] - popt[0], math.sqrt(pcov[0, 0] + pcov[1, 1] - 2 * pcov[0, 1]), None, None]])
    res.table("Goodness of fit", ["Degrees of freedom", "R squared", "Sum of squares", "Sy.x"],
              [[df, 1 - ssr / sst, ssr, math.sqrt(ssr / df)]])
    res.note("Least-squares fit of all replicate values. Confidence intervals are asymptotic (SE × t on N − 4 df); "
             "the EC50 interval is the antilog of the LogEC50 interval, so it is asymmetric.", "Model")
    if not determined:
        res.note("These data do not determine all four parameters: quite different values of them fit almost equally "
                 "well, so the estimates, standard errors and EC50 above should not be reported. Add concentrations "
                 "that cover both plateaus and the slope between them.", "Curve not determined")
    grid = np.linspace(X[fin].min(), X[fin].max(), 120)
    if not fin.all():
        res.note(f"{int((~fin).sum())} zero-dose value(s) were fitted at the curve's limit "
                 f"({'Bottom' if popt[3] > 0 else 'Top'}) and are not drawn on the log axis.")
    res.chart("xy", "Dose-response curve", {
        "xlabel": "log10(concentration)", "ylabel": "Response",
        "series": [{"name": "Data", "points": [[float(a_), float(b_)] for a_, b_ in zip(X[fin], Y[fin])]}],
        "curves": [{"name": "4PL fit", "points": [[float(g), float(_4pl(g, *popt))] for g in grid]}]})
    res.data("params", popt.tolist())
    res.data("se", se.tolist())
    return res


# ---------------------------------------------------------------- survival
def _km(times, events):
    order = np.argsort(times, kind="stable")
    t, e = times[order], events[order]
    uniq = np.unique(t[e == 1])
    S, var_sum = 1.0, 0.0
    rows, curve, cens = [], [[0.0, 1.0]], []
    for u in np.unique(t):
        d = int(((t == u) & (e == 1)).sum())
        c = int(((t == u) & (e == 0)).sum())
        n = int((t >= u).sum())
        if d:
            S *= 1 - d / n
            var_sum += d / (n * (n - d)) if n > d else float("inf")
            se = S * math.sqrt(var_sum) if math.isfinite(var_sum) else float("nan")
            rows.append([float(u), n, d, c, S, se])
            curve.append([float(u), S])
        if c:
            cens.append([float(u), S])
    median = "Undefined"
    for u, s in curve[1:]:
        if s <= 0.5 + 1e-9:              # S is a product of fractions: 0.5 can come out as 0.5000000000000001
            median = u
            break
    return rows, curve, cens, median, uniq


def survival(records: list[tuple[float, int, str]]) -> Result:
    """records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox) test."""
    if len(records) < 2:
        raise ValueError("Enter at least two subjects: time, event (1 = event, 0 = censored), group.")
    groups = []
    for _, _, g in records:
        if g not in groups:
            groups.append(g)
    res = Result("Survival Analysis — Kaplan-Meier and Log-rank (Mantel-Cox) Test")
    series, summ = [], []
    T = np.array([r[0] for r in records], float)
    E = np.array([r[1] for r in records], int)
    Gi = np.array([groups.index(r[2]) for r in records])
    if not set(np.unique(E)) <= {0, 1}:
        raise ValueError("Event must be 1 (event happened) or 0 (censored).")
    for k, g in enumerate(groups):
        rows, curve, cens, median, _ = _km(T[Gi == k], E[Gi == k])
        res.table(f"Kaplan-Meier estimate — {g}", ["Time", "At risk", "Events", "Censored", "Survival", "SE (Greenwood)"], rows)
        summ.append([g, int((Gi == k).sum()), int(E[Gi == k].sum()), median])
        series.append({"name": str(g), "points": curve, "censored": cens})
    res.table("Summary", ["Group", "Subjects", "Events", "Median survival"], summ)
    if len(groups) >= 2:
        k = len(groups)
        O = np.zeros(k)
        Ex = np.zeros(k)
        V = np.zeros((k, k))
        for u in np.unique(T[E == 1]):
            at = np.array([((T >= u) & (Gi == g)).sum() for g in range(k)], float)
            dg = np.array([((T == u) & (E == 1) & (Gi == g)).sum() for g in range(k)], float)
            n, d = at.sum(), dg.sum()
            O += dg
            Ex += d * at / n
            if n > 1:
                V += d * (n - d) / (n - 1) * (np.diag(at / n) - np.outer(at, at) / n ** 2)
        diff = (O - Ex)[:-1]
        chi = float(diff @ np.linalg.pinv(V[:-1, :-1]) @ diff)
        p = float(stats.chi2.sf(chi, k - 1))
        res.table("Log-rank (Mantel-Cox) test", ["Chi square", "df", "P value", "Summary"], [[chi, k - 1, p, stars(p)]])
        res.table("Observed and expected events", ["Group", "Observed", "Expected", "O/E"],
                  [[groups[g], O[g], Ex[g], O[g] / Ex[g] if Ex[g] else "NA"] for g in range(k)])
        if k == 2 and Ex[0] > 0 and Ex[1] > 0:
            hr = (O[0] / Ex[0]) / (O[1] / Ex[1])
            sl = math.sqrt(1 / Ex[0] + 1 / Ex[1])
            res.table("Hazard ratio (log-rank, O/E method)", ["Ratio", "Hazard ratio", "95% CI lower", "95% CI upper"],
                      [[f"{groups[0]} / {groups[1]}", hr, hr * math.exp(-_Z975 * sl), hr * math.exp(_Z975 * sl)]])
        res.data("logrank", {"chi": chi, "p": p})
    res.chart("step", "Survival curves (Kaplan-Meier)", {"xlabel": "Time", "ylabel": "Fraction surviving", "series": series})
    res.data("median", [s[3] for s in summ])
    return res
