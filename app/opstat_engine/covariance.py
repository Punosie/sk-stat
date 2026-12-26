"""Analyses that use more than one measurement of each plot: analysis of covariance (ANCOVA) with one covariate in a CRD or
RBD, and repeated measures (the same plots measured at several times) with Mauchly's test and the Greenhouse-Geisser and
Huynh-Feldt corrections."""
from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass

import numpy as np
from scipy import linalg, stats

from .assumptions import add_assumption_checks
from .common import (
    MISSING_MARKS,
    Cd,
    Result,
    centred,
    clean_ss,
    f_test,
    is_label_heading,
    p_words,
    sig_mark,
    t_crit,
    to_number,
)
from .compare import cd_note, letter_groups, letters_from_significance, protect, protect_note
from .designs import ANOVA_COLS, SE_COLS, _anova_rows, _require_error, _se_cd_row, _weighted_row
from .limits import check_cells, check_text_size
from .longform import is_rep_heading

_UNIT_HEAD = re.compile(r"^(plots?|plants?|pots?|trees?|subjects?|animals?|units?)(\s*(no|number|id|code)\.?)?$", re.I)

_REP_CELL = re.compile(r"^(r|rep|repl|replication|replicate|block|blk)[\s._-]*(\d+|[ivx]+)$", re.I)
PAIRWISE_UP_TO = 50          # more treatments than this: letters from the average SE(d), as in the lattice analysis


# ---------------------------------------------------------------- reading one row per plot
@dataclass
class PlotRows:
    treatments: list[str]            # in order of first appearance
    blocks: list[str]
    trt: np.ndarray                  # treatment number of each row
    blk: np.ndarray                  # replication number of each row
    Y: np.ndarray                    # rows x value columns
    names: list[str]                 # headings of the value columns

    @property
    def n(self) -> np.ndarray:
        return np.bincount(self.trt, minlength=len(self.treatments))


def _is_plot_heading(h: str) -> bool:
    return is_rep_heading(h) or bool(_UNIT_HEAD.match(h))


def _columns_swapped(head: list[str] | None, rows: list[list[str]], what: str, lay: str) -> bool:
    """Is the replication in the first column and the treatment in the second? Stops when the second column cannot be a
    replication, so that a measurement is never used as one."""
    a, b = ([r[j] for r in rows if r[j]] for j in (0, 1))
    if head:
        if _is_plot_heading(head[1]):
            return False
        if _is_plot_heading(head[0]):
            return True
        where: dict[str, set[str]] = {}
        for r in rows:
            where.setdefault(r[1], set()).add(r[0])
        if any(len(t) < 2 for t in where.values()):             # a replication holds several treatments
            raise ValueError(f"The second column ({head[1] or 'no heading'}) does not look like a replication. {what} needs the "
                             f"columns {lay}. Add a Replication column (in a CRD, number the plots of each treatment).")
        return False
    if a and b and all(_REP_CELL.match(c) for c in a) and not any(_REP_CELL.match(c) or c.isdigit() for c in b):
        raise ValueError(f"The replications seem to be in the first column. {what} needs the columns {lay}. Change the order, or "
                         "add a heading row with the words Treatment and Replication.")
    return False


def read_plots(text: str, what: str, n_values: int | None = None, rep_optional: bool = False) -> PlotRows:
    """Rows of treatment, replication and values. A heading row names the value columns; a treatment name written only on
    the first row of its group is carried down. n_values: the number of value columns the analysis needs."""
    check_text_size(text)
    lines = [ln for ln in str(text or "").strip("\r\n").splitlines() if ln.strip()]
    if not lines:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    sep = "\t" if any("\t" in ln for ln in lines) else "," if any("," in ln for ln in lines) else None
    rows = [[c.strip() for c in ln.split(sep)] for ln in lines]
    width = max(len(r) for r in rows)
    check_cells(len(rows) * width)
    lay = "treatment, replication, " + ("covariate X, response Y" if n_values == 2 else "then one column for each time")
    lead = 1 if rep_optional and n_values and width == n_values + 1 else 2
    if width < lead + (n_values or 2) or (n_values and width > lead + n_values):
        raise ValueError(f"{what} needs one row per plot with the columns {lay}. The data has {width} "
                         f"column{'s' if width > 1 else ''}.")

    def text_cell(c):
        try:
            float(c)
            return False
        except ValueError:
            return c.lower() not in MISSING_MARKS
    first = rows[0] + [""] * (width - len(rows[0]))
    head = None
    # one word among the values of the first row is a typing error, reported below, not a heading row
    if all(text_cell(c) for c in first[lead:]) and len(rows) > 1 and not all(text_cell(c) for c in rows[1][lead:]) \
            or (lead == 2 and (_is_plot_heading(first[0]) or _is_plot_heading(first[1]))) \
            or (is_label_heading(first[0]) and text_cell(first[1]) and not re.search(r"\d", first[1])):
        head, rows = first, rows[1:]
    off = 2 if head else 1
    if lead == 2:
        rows = [r + [""] * (width - len(r)) for r in rows]
        swapped = _columns_swapped(head, rows, what, lay)
        if swapped:
            rows = [[r[1], r[0]] + r[2:] for r in rows]
            for k in range(1, len(rows)):                       # a replication written once for its group
                rows[k][1] = rows[k][1] or rows[k - 1][1]
    trts, blks, trt, blk, Y, seen = [], [], [], [], [], {}
    last = ""
    for i, r in enumerate(rows):
        r = r + [""] * (width - len(r))
        last = r[0] or last
        if not last:
            raise ValueError(f"Row {i + off}: the treatment name is missing.")
        rep = r[1] if lead == 2 else str(sum(trts[k] == last for k in trt) + 1)
        if not rep:
            raise ValueError(f"Row {i + off}: the replication is missing. Every row needs a treatment and a replication.")
        vals = []
        for j, c in enumerate(r[lead:], lead + 1):
            if c.lower() in MISSING_MARKS:
                raise ValueError(f"Row {i + off} ({last}, replication {rep}) has no value in column {j}"
                                 + (f" ({head[j - 1]})" if head and head[j - 1] else "")
                                 + f". {what} needs every value of a plot. In a CRD you may leave the whole plot out.")
            try:
                v = float(c)
            except ValueError:
                raise ValueError(f"Row {i + off}, column {j}: '{c}' is not a number. {what} needs the columns {lay}.") from None
            vals.append(v if math.isfinite(v) else to_number(c, i + off, j))
        if (last, rep) in seen:
            raise ValueError(f"{last}, replication {rep} occurs twice (rows {seen[last, rep]} and {i + off}). Every plot needs one "
                             "row, with its own replication number.")
        seen[last, rep] = i + off
        for name, known, code in ((last, trts, trt), (rep, blks, blk)):
            if name not in known:
                known.append(name)
            code.append(known.index(name))
        Y.append(vals)
    if not Y:
        raise ValueError("The data has a heading row but no values under it.")
    default = ["X", "Y"] if n_values == 2 else [f"Time {j + 1}" for j in range(width - lead)]
    names = [(head[lead + j] if head else "") or d for j, d in enumerate(default)]
    for j, n in enumerate(names):
        if n in names[:j]:
            names[j] = f"{n} ({j + 1})"
    return PlotRows(trts, blks, np.array(trt), np.array(blk), np.array(Y, float), names)


def _check_design(d: PlotRows, design: str, least_df: int, what: str):
    """Error degrees of freedom of the plots (CRD or RBD), after checking the layout."""
    t, N = len(d.treatments), len(d.trt)
    if t < 2:
        raise ValueError("There is only one treatment; at least 2 are needed for a comparison.")
    if design == "rbd":
        r = len(d.blocks)
        have = set(zip(d.trt.tolist(), d.blk.tolist()))
        gap = next(((i, j) for i in range(t) for j in range(r) if (i, j) not in have), None)
        if gap:
            raise ValueError(f"No row was found for {d.treatments[gap[0]]} in replication {d.blocks[gap[1]]}. In an RBD every "
                             "treatment needs one plot in every replication; use the same replication names for all treatments, "
                             "or choose CRD if the plots were not in blocks.")
        dfe = (t - 1) * (r - 1)
    else:
        dfe = N - t
    if dfe < 1:
        raise ValueError("Each treatment has only one replication, so there is nothing to estimate the experimental error from. "
                         "At least two replications are needed.")
    if dfe < least_df:
        raise ValueError(f"{what} needs at least {least_df} error degrees of freedom, but this trial has {dfe}. "
                         "More replications are needed.")
    return dfe


def _sweep(V, d: PlotRows, treatments=True, blocks=False):
    """Columns of V minus their treatment and/or replication means (both only for a complete RBD)."""
    V = V - V.mean(axis=0)
    for use, code in ((treatments, d.trt), (blocks, d.blk)):
        if use:
            n = np.bincount(code)
            V = V - (np.array([np.bincount(code, col) for col in V.T]).T / n[:, None])[code]
    return V


# ---------------------------------------------------------------- ANCOVA
def ancova(d: PlotRows, design: str = "crd") -> Result:
    """One covariate: model y = treatment (+ replication) + b(x − mean x) + error, one slope for all treatments."""
    rbd = design == "rbd"
    dfe0 = _check_design(d, design, 2, "ANCOVA")
    t, N, n = len(d.treatments), len(d.trt), d.n
    x_name, y_name = d.names
    raw = (d.Y ** 2).sum(axis=0)
    Z = np.column_stack([centred(d.Y[:, 0]), centred(d.Y[:, 1])])
    tot = (Z ** 2).sum(axis=0)

    def sp(V):
        """(Sxx, Sxy, Syy) with rounding noise of the two sums of squares removed."""
        return (clean_ss(float(V[:, 0] @ V[:, 0]), tot[0], raw[0]), float(V[:, 0] @ V[:, 1]),
                clean_ss(float(V[:, 1] @ V[:, 1]), tot[1], raw[1]))
    T_ = sp(Z)
    if T_[0] == 0:
        raise ValueError(f"The covariate {x_name} has the same value on every plot, so it cannot explain any variation. "
                         "Check that the covariate is in the first value column, or run an ordinary ANOVA.")
    R = _sweep(Z, d, True, rbd)
    E = sp(R)
    if E[0] == 0:
        raise ValueError(f"The covariate {x_name} does not vary among the plots of a treatment"
                         + (" after the replications are allowed for" if rbd else "")
                         + ", so its effect cannot be separated from the treatments. ANCOVA needs a covariate measured on each plot.")

    def left(s):
        """Syy left after the regression on x."""
        return clean_ss(max(0.0, s[2] - (s[1] ** 2 / s[0] if s[0] else 0.0)), tot[1], raw[1])
    b = E[1] / E[0]
    res_v = R[:, 1] - b * R[:, 0]
    ess, dfe = clean_ss(float(res_v @ res_v), tot[1], raw[1]), dfe0 - 1
    _require_error(ess, dfe)
    mse = ess / dfe
    err = (mse, dfe)
    no_trt = sp(_sweep(Z, d, False, rbd))
    trt_ss = max(0.0, clean_ss(left(no_trt) - ess, tot[1], raw[1]))
    p_t = f_test(trt_ss / (t - 1), mse, t - 1, dfe)[1]
    entries = []
    if rbd:
        nb = len(d.blocks) - 1
        entries.append(("Replications (adjusted)", nb, max(0.0, clean_ss(left(sp(_sweep(Z, d, True, False))) - ess, tot[1], raw[1])), err))
    reg_ss = E[1] ** 2 / E[0]
    p_b = f_test(reg_ss, mse, 1, dfe)[1]
    entries += [("Treatments (adjusted)", t - 1, trt_ss, err), (f"Regression on {x_name}", 1, reg_ss, err), ("Error", dfe, ess, None)]
    res = Result(f"Analysis of covariance (ANCOVA) in {'RBD' if rbd else 'CRD'}")
    res.table("Analysis of covariance", ANOVA_COLS, _anova_rows(entries))
    res.note(f"Each source is adjusted for all the others, so the sums of squares do not add up to the total of {y_name}. "
             f"'Treatments (adjusted)' compares the treatments as if all plots had the same {x_name}.")
    add_assumption_checks(res, res_v, [list(res_v[d.trt == i]) for i in range(t)])

    # sums of squares and products
    trs = tuple(a - c for a, c in zip(no_trt, E))
    sspr = [["Replications", nb] + [a - c for a, c in zip(T_, no_trt)]] if rbd else []
    sspr += [["Treatments", t - 1, *trs], ["Error", dfe0, *E], ["Total", N - 1, *T_]]
    res.table("Sums of squares and products", ["Source", "df", f"{x_name} (Sxx)", "Products (Sxy)", f"{y_name} (Syy)"], sspr)

    se_b = math.sqrt(mse / E[0])
    res.table("Regression coefficient", ["Covariate", "b", "SE(b)", "t", "p-value"], [[x_name, b, se_b, b / se_b, p_b]])
    if p_b >= 0.05:
        res.note(f"{x_name} has no significant effect on {y_name} ({p_words(p_b)}), so the adjustment gains little; an ordinary "
                 "ANOVA may serve as well.", "Note")
    _equal_slopes(res, d, Z, R, ess, dfe0, rbd, tot[1], raw[1], x_name)

    # does the covariate itself depend on the treatments?
    F, p = f_test(max(0.0, clean_ss(trs[0], tot[0], raw[0])) / (t - 1), E[0] / dfe0, t - 1, dfe0)
    res.table(f"Do the treatments differ in {x_name}?", ["Source", "df", "Error df", "F", "p-value"], [["Treatments", t - 1, dfe0, F, p]])
    if p < 0.05:
        res.note(f"The treatments differ in the covariate {x_name} ({p_words(p)}). If the treatments themselves changed "
                 f"{x_name}, the adjustment removes part of their effect; ANCOVA is meant for a covariate they cannot influence, "
                 "such as one measured before they were applied.", "Warning")

    # adjusted means
    xm = np.array([Z[d.trt == i, 0].mean() for i in range(t)])
    ym = np.array([Z[d.trt == i, 1].mean() for i in range(t)])
    adj = ym - b * xm
    gx, gy = d.Y.mean(axis=0)
    se = np.sqrt(mse * (1 / n + xm ** 2 / E[0]))
    pairs, sig, var = [], [[False] * t for _ in range(t)], []
    for i, j in itertools.combinations(range(t), 2):
        v = mse * (1 / n[i] + 1 / n[j] + (xm[i] - xm[j]) ** 2 / E[0])
        sed, diff = math.sqrt(v), adj[i] - adj[j]
        var.append(v)
        sig[i][j] = sig[j][i] = abs(diff) >= t_crit(0.05, dfe) * sed
        pairs.append([f"{d.treatments[i]} vs {d.treatments[j]}", diff, sed, Cd(t_crit(0.05, dfe) * sed, p_t, 0.05),
                      Cd(t_crit(0.01, dfe) * sed, p_t, 0.01), 2 * float(stats.t.sf(abs(diff) / sed, dfe))])
    sed = math.sqrt(sum(var) / len(var))
    if t <= PAIRWISE_UP_TO:
        tags = letters_from_significance(list(adj), sig)
    else:                                           # pair-by-pair letters take minutes and become unreadable
        tags = letter_groups(list(adj), lambda _: t_crit(0.05, dfe) * sed)
    rows = [[nm, int(k), a + gx, c + gy, m + gy, s, g] for nm, k, a, c, m, s, g in zip(d.treatments, n, xm, ym, adj, se, tags)]
    rows, ns = protect(rows, p_t, 6)
    res.table("Adjusted means", ["Treatment", "Replications", f"Mean {x_name}", f"Mean {y_name}", f"Adjusted mean {y_name}",
                                 "SE of adjusted mean", "Group"], rows)
    if ns:
        protect_note(res, p_t, "Adjusted treatment means")
    else:
        res.note("Adjusted means sharing a common letter do not differ significantly at 5% " + (
            "(C.D. of each pair)." if t <= PAIRWISE_UP_TO else
            f"(average C.D., used for the letters with more than {PAIRWISE_UP_TO} treatments; the exact C.D. of a pair is below)."))
    res.table("SE(d) and C.D. between adjusted means (average)", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              [["Adjusted treatment means", sed, Cd(t_crit(0.05, dfe) * sed, p_t, 0.05), Cd(t_crit(0.01, dfe) * sed, p_t, 0.01), dfe]])
    cd_note(res)
    res.note(f"Adjusted mean = mean {y_name} − b × (mean {x_name} of the treatment − overall mean {x_name}). SE(d) differs from pair to "
             "pair because it depends on the difference in the covariate; the average SE(d) is the square root of the mean variance "
             "over all pairs. Use the next table for the exact C.D. of a pair.")
    res.table("SE(d) and C.D. of each pair of adjusted means", ["Pair", "Difference", "SE(d)", "C.D. (5%)", "C.D. (1%)", "p-value"], pairs)
    res.table("General", [f"Grand mean {y_name}", f"Grand mean {x_name}", "C.V. (%)", "Error MSS"], [[gy, gx, math.sqrt(mse) / gy * 100 if gy else None, mse]])
    return res


def _equal_slopes(res, d, Z, R, ess, dfe0, rbd, scale, raw, x_name):
    """F test of one common slope against a separate slope for every treatment."""
    t = len(d.treatments)
    heading = "Test for equal slopes"
    df2 = dfe0 - t
    own = np.zeros((len(d.trt), t))
    own[np.arange(len(d.trt)), d.trt] = Z[:, 0]
    D = _sweep(own, d, True, rbd)
    size = np.sqrt((D ** 2).sum(axis=0))
    flat = size <= 1e-9 * np.sqrt((Z[:, 0] ** 2).sum())
    if df2 < 1 or flat.any():
        why = (f"{d.treatments[int(np.argmax(flat))]} has the same {x_name} on all its plots" if flat.any() else
               "there are too few replications to estimate a slope for each treatment")
        res.note(f"The equal-slopes assumption could not be tested: {why}. Plot {d.names[1]} against {x_name} for each treatment to "
                 "check it.", heading)
        return
    D = D / size
    beta, _, rank, _ = np.linalg.lstsq(D, R[:, 1], rcond=1e-10)
    if rank < t:
        res.note("The equal-slopes assumption could not be tested: the covariate values do not allow a separate slope for each "
                 "treatment.", heading)
        return
    e = R[:, 1] - D @ beta
    own_ss = clean_ss(float(e @ e), scale, raw)
    if own_ss <= 0:
        res.note("The equal-slopes assumption could not be tested: separate lines fit the data perfectly.", heading)
        return
    ss = max(0.0, clean_ss(ess - own_ss, scale, raw))
    F, p = f_test(ss / (t - 1), own_ss / df2, t - 1, df2)
    res.table(heading, ANOVA_COLS, [[f"Treatments x {x_name}", t - 1, ss, ss / (t - 1), F, p, sig_mark(p)],
                                    ["Error (separate slopes)", df2, own_ss, own_ss / df2, None, None, None]])
    if p < 0.05:
        res.note(f"The slopes differ between treatments ({p_words(p)}), so one common adjustment is not valid: the difference "
                 f"between treatments depends on the value of {x_name}. Do not rely on the adjusted means below.", "Warning")
    else:
        res.note(f"The slopes do not differ significantly ({p_words(p)}), so one common slope is acceptable.")


# ---------------------------------------------------------------- repeated measures
def sphericity(S: np.ndarray, df: int) -> dict:
    """Mauchly's test and the epsilons from S = C·SSP·C' (C: orthonormal contrasts among the times) on df error degrees
    of freedom. The p value of W follows R's mauchly.test (stats/R/mlm.R): chi-square with a second-order term. R's
    term has 3 x number of times where Box's approximation has 3 x number of contrasts, so it differs slightly from it in
    small trials. The Huynh-Feldt epsilon uses the error df of the design (Lecoutre, 1991), as R does."""
    k = len(S)
    tr = float(np.trace(S))
    gg = min(1.0, tr ** 2 / (k * float((S * S).sum())))
    room = df - k * gg
    hf = ((df + 1) * k * gg - 2) / (k * room) if room > 1e-9 else None
    out = dict(gg=gg, hf=None if hf is None else max(gg, min(1.0, hf)), W=None, chi2=None, chi_df=None, p=None)
    if k == 1:
        return dict(out, gg=1.0, hf=1.0)
    lam = np.linalg.eigvalsh(S / (tr / k))
    if df < k or lam[0] <= 1e-12 * lam[-1]:                  # too few plots, or exactly related contrasts
        return out
    logdet = float(np.log(lam).sum())
    rho = 1 - (2 * k * k + k + 2) / (6 * k * df)
    w2 = (k + 2) * (k - 1) * (k - 2) * (2 * k ** 3 + 6 * k * k + 3 * (k + 1) + 2) / (288 * (df * k * rho) ** 2)
    z, f = -df * rho * logdet, k * (k + 1) // 2 - 1
    p1, p2 = stats.chi2.sf(z, f), stats.chi2.sf(z, f + 4)
    return dict(out, W=math.exp(logdet), chi2=z, chi_df=f, p=float(min(1.0, max(0.0, p1 + w2 * (p2 - p1)))))


def repeated_measures(d: PlotRows, design: str = "crd") -> Result:
    """Treatments on plots, every plot measured at each time (columns of d.Y)."""
    rbd = design == "rbd"
    dfe = _check_design(d, design, 1, "Repeated measures ANOVA")
    t, q, n = len(d.treatments), d.Y.shape[1], d.n
    k = q - 1
    Z = centred(d.Y)
    raw, tss = float((d.Y ** 2).sum()), float((Z ** 2).sum())

    def clean(v):
        return max(0.0, clean_ss(float(v), tss, raw))
    C = linalg.helmert(q)
    plot = Z.mean(axis=1, keepdims=True)
    W = Z @ C.T                                             # within-plot contrasts among the times

    def group(V, code):
        m = np.array([np.bincount(code, col) for col in V.T]).T / np.bincount(code)[:, None]
        return m, float((np.bincount(code)[:, None] * (m - V.mean(axis=0)) ** 2).sum())
    ea_ss = clean(q * (_sweep(plot, d, True, rbd) ** 2).sum())
    _require_error(ea_ss, dfe, "the variation between plots, error (a),")
    R = _sweep(W, d, True, rbd)
    S = R.T @ R
    eb_ss, dfb = clean(np.trace(S)), dfe * k
    _require_error(eb_ss, dfb, "the variation within plots, error (b),")
    ea, eb = (ea_ss / dfe, dfe), (eb_ss / dfb, dfb)
    trt_ss = clean(q * group(plot, d.trt)[1])
    wm, int_ss = group(W, d.trt)
    int_ss = clean(int_ss)
    # main effect of time: treatments count equally whatever their replication (Type III)
    time_ss = clean((wm.mean(axis=0) ** 2).sum() / ((1 / n).sum() / t ** 2))
    between = [("Treatments", t - 1, trt_ss, ea), ("Error (a)", dfe, ea_ss, None)]
    within = [("Time", k, time_ss, eb), ("Treatments x Time", (t - 1) * k, int_ss, eb), ("Error (b)", dfb, eb_ss, None)]
    if rbd:
        nb = len(d.blocks) - 1
        between.insert(0, ("Replications", nb, clean(q * group(plot, d.blk)[1]), ea))
        within.insert(2, ("Replications x Time", nb * k, clean(group(W, d.blk)[1]), eb))
    res = Result(f"Repeated measures ANOVA ({'RBD' if rbd else 'CRD'}, {q} times)")
    res.table("Between plots", ANOVA_COLS, _anova_rows(between))
    res.table("Within plots (sphericity assumed)", ANOVA_COLS, _anova_rows(within))

    s = sphericity(S, dfe)
    if k > 1:
        if s["W"] is None:
            why = (f"it needs at least {k} error degrees of freedom between plots and this trial has {dfe}" if dfe < k else
                   "some differences between the times are exactly related (for example one time is a constant plus or a "
                   "multiple of the others, or a column was copied)")
            res.note(f"Mauchly's test cannot be calculated: {why}. Use the Greenhouse-Geisser p values below.", "Mauchly's test")
        else:
            res.table("Mauchly's test of sphericity", ["Mauchly's W", "Chi-square (approx.)", "df", "p-value"],
                      [[s["W"], s["chi2"], s["chi_df"], s["p"]]])
        rows = []
        for name, df, ss, _ in within[:2]:
            F = ss / df / eb[0]
            pv = [float(stats.f.sf(F, df * e, dfb * e)) if e else None for e in (1.0, s["gg"], s["hf"])]
            rows.append([name, F, pv[0], pv[1], pv[2]])
        res.table("Sphericity corrections", ["Epsilon", "Greenhouse-Geisser", "Huynh-Feldt"], [["Estimate (multiplies both df)", s["gg"], s["hf"]]])
        res.table("Corrected p values", ["Source", "F", "p-value", "p (Greenhouse-Geisser)", "p (Huynh-Feldt)"], rows)
    corrected = k > 1 and (s["p"] is None or s["p"] < 0.05)
    p_time, p_int = (float(stats.f.sf(ss / df / eb[0], df * e, dfb * e))
                     for (_, df, ss, _), e in zip(within[:2], [s["gg"] if corrected else 1.0] * 2))
    if k == 1:
        res.note("With only two times there is a single difference per plot, so sphericity always holds and no correction is needed.", "Sphericity")
    elif corrected:
        res.note(("Sphericity is rejected: the differences between times do not all have the same variance." if s["p"] is not None
                  else "Sphericity could not be tested, so it is not assumed.") + " Report the corrected p values for Time and "
                 "Treatments x Time; the Greenhouse-Geisser one is the cautious choice, and it decides where NS is shown below.", "Sphericity")
    else:
        res.note(f"Mauchly's test is not significant ({p_words(s['p'])}), so the uncorrected p values may be used. The test has "
                 "little power in small trials; when an epsilon is well below 1, prefer the corrected p values.", "Sphericity")

    gm = float(d.Y.mean())
    tm = np.array([Z[d.trt == i].mean(axis=0) for i in range(t)])
    res.table("Means of treatments at each time", ["Treatment", "Replications"] + d.names + ["Mean"],
              [[nm, int(r), *(m + gm), m.mean() + gm] for nm, r, m in zip(d.treatments, n, tm)]
              + [["Mean", None, *(tm.mean(axis=0) + gm), tm.mean() + gm]])
    p_trt = f_test(trt_ss / (t - 1), ea[0], t - 1, dfe)[1]
    if len(set(n.tolist())) == 1:
        r = int(n[0])
        mix = [(1, *ea), (k, *eb)]
        res.table("SE and C.D.", SE_COLS, [
            _se_cd_row("Treatments", math.sqrt(2 * ea[0] / (r * q)), dfe, p_trt),
            _se_cd_row("Time", math.sqrt(2 * eb[0] / (r * t)), dfb, p_time),
            _se_cd_row("Times within one treatment", math.sqrt(2 * eb[0] / r), dfb, p_int),
            _weighted_row("Treatments at one time", math.sqrt(2 * (ea[0] + k * eb[0]) / (r * q)), mix, p_int)])
        cd_note(res)
        res.note("The C.D. values use the pooled errors (a) and (b), as for a split plot with time as the sub plot. Those between times "
                 "are approximate when sphericity is rejected.")
    else:
        res.note("The treatments have different numbers of plots, so no single SE(d) or C.D. applies to all comparisons. The row of "
                 "overall means gives every treatment the same weight.", "C.D.")
    if gm:
        res.table("General", ["Grand mean", "C.V. (a) (%)", "C.V. (b) (%)"],
                  [[gm, math.sqrt(ea[0]) / gm * 100, math.sqrt(eb[0]) / gm * 100]])
    res.note("Treatments are tested against the variation between plots, error (a); Time and Treatments x Time against the variation "
             "within plots, error (b)." + (" Replications x Time is taken out of error (b), so the sphericity test and corrections "
                                           "refer to the same error." if rbd else ""))
    return res
