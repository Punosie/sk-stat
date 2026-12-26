"""Quick-paste analysis of several characters at once. The user states the design and the number of
treatments, replications and characters, pastes the raw sheet from Excel (headings and label columns
allowed), and the layout is identified automatically."""
from __future__ import annotations

import math
import re

import numpy as np
from scipy import stats

from . import longform
from .common import Cd, Result, _same_order, centred, clean_ss, holm, labels, sig_mark, t_crit
from .compare import METHOD_LABEL, cd_note, compare_means, protect, protect_note

MISSING = {"", "*", "na", "nan", "-", ".", "?"}
LAYOUTS = {"auto": "Identify automatically", "long": "One row per plot",
           "long_rep": "One row per plot, replication by replication",
           "wide": "One row per treatment, characters side by side",
           "wide_rep": "One row per treatment, replications side by side",
           "stacked": "One block per character"}


def _num(s: str):
    s = s.strip()
    if s.lower() in MISSING:
        return float("nan")
    try:
        return float(s)
    except ValueError:
        return None


def _split(line: str):
    if "\t" in line:
        return [c.strip() for c in line.split("\t")]
    if "," in line:
        return [c.strip() for c in line.split(",")]
    return line.split()


def _role(header: str):
    if longform.is_serial_heading(header):
        return "other"
    if longform.is_name_heading(header):
        return "trt"
    return "rep" if longform.is_rep_heading(header) else None


def _natural(s):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(s))]


def identify(text: str, t: int, r: int, k: int, layout: str = "auto"):
    """Return (Y with shape k x t x r, character names, treatment names, description)."""
    if t < 2 or r < 1 or k < 1:
        raise ValueError("Enter the number of treatments (at least 2), replications (at least 1) and characters (at "
                         "least 1).")
    # one row per plot with blank (merged) label cells or several factor columns: treatments = factor combinations
    # (with as many characters as replications, k labelled blocks of t rows also look like that; the blank rows between
    # them say they are one block per character)
    heights = [len(b.strip().split("\n")) for b in re.split(r"\n[ \t]*\n\s*", text.replace("\r", "").strip())]
    stacked = k > 1 and k == r and len(heights) == k and sum(heights) in (k * t, k * t + 1) \
        and not any(longform.is_rep_heading(h) for h in _split(text.strip().split("\n")[0]))
    plots = longform.parse(text) if layout == "long" or (layout == "auto" and not stacked) else None
    if plots is not None and len(plots.value_names) == k:
        n_t, n_r = plots.Y.shape[1:]
        if (n_t, n_r) != (t, r) and (plots.filled or len(plots.factor_names) > 1):
            raise ValueError(f"The sheet has {n_t} treatments ({' × '.join(str(len(l)) for l in plots.levels)} "
                             f"combinations of {', '.join(plots.factor_names)}) and {n_r} replications, but {t} "
                             f"treatments and {r} replications were entered. Correct the numbers, or leave them "
                             "blank to take them from the sheet.")
        if (n_t, n_r) == (t, r):
            return plots.Y, plots.value_names, plots.combos, plots.describe()
    lines = text.replace("\r", "").split("\n")
    raw = [_split(l) if l.strip() else [] for l in lines]
    while raw and not raw[0]:
        raw.pop(0)
    while raw and not raw[-1]:
        raw.pop()
    if not raw:
        raise ValueError("The data box is empty. Paste the sheet copied from Excel, or use Upload file.")
    blank_blocks = sum(1 for i, row in enumerate(raw) if not row and i and raw[i - 1]) + 1
    rows = [row for row in raw if row]
    width = max(len(row) for row in rows)
    rows = [row + [""] * (width - len(row)) for row in rows]

    # heading row: text sitting over columns whose body is numeric
    header = None
    if len(rows) > 1:
        body_num_cols = [j for j in range(width) if sum(_num(row[j]) is not None for row in rows[1:]) >= 0.6 * (len(rows) - 1)]
        if body_num_cols and any(_num(rows[0][j]) is None for j in body_num_cols):
            header, rows = rows[0], rows[1:]
    # label columns: mostly non-numeric, or headed with a treatment/replication word
    label_cols = {}
    for j in range(width):
        col = [row[j] for row in rows]
        nonnum = sum(_num(c) is None for c in col)
        role = _role(header[j]) if header else None
        if nonnum >= 0.6 * len(col) or role:
            label_cols[j] = role
    data_cols = [j for j in range(width) if j not in label_cols]

    def matches(n_cols):
        m_ = len(rows)
        return (m_ == t * r and n_cols == k) or (m_ == t and n_cols == r * k) or (m_ == t * k and n_cols == r)
    if not matches(len(data_cols)):
        # numeric treatment / replication codes (1, 2, 3 ...) look like data; take them out if that fits
        for j in list(data_cols):
            vals = [_num(row[j]) for row in rows]
            if all(v is not None and not math.isnan(v) and float(v).is_integer() for v in vals):
                distinct = len(set(vals))
                if distinct in (t, r) and len(data_cols) > 1:
                    role = "trt" if distinct == t and "trt" not in label_cols.values() else \
                        "rep" if distinct == r and "rep" not in label_cols.values() else None
                    if role:
                        label_cols[j] = role
                        data_cols.remove(j)
                        if matches(len(data_cols)):
                            break
    X = np.array([[(_num(row[j]) if _num(row[j]) is not None else float("nan")) for j in data_cols] for row in rows], float)
    m, c = X.shape
    # resolve roles of unnamed label columns by their number of distinct values
    for j, role in list(label_cols.items()):
        if role is None:
            distinct = len({row[j] for row in rows})
            label_cols[j] = "trt" if distinct == t and "trt" not in label_cols.values() else \
                "rep" if distinct == r and "rep" not in label_cols.values() else "other"
        elif role == "other" and "trt" not in label_cols.values() and len({row[j] for row in rows}) == t:
            label_cols[j] = "trt"                        # a serial number is the only name the treatments have
    trt_col = next((j for j, v in label_cols.items() if v == "trt"), None)
    rep_col = next((j for j, v in label_cols.items() if v == "rep"), None)
    head_names = [header[j] for j in data_cols] if header else None

    shapes = {"long": m == t * r and c == k, "wide": m == t and c == r * k, "stacked": m == t * k and c == r}
    if layout == "auto":
        if shapes["stacked"] and shapes["long"]:
            layout = "stacked" if blank_blocks == k and k > 1 else "long"
        else:
            layout = next((s for s in ("long", "wide", "stacked") if shapes[s]), None)
        if layout is None:
            found = f"{m} rows of data with {c} number column{'s' if c != 1 else ''}"
            if label_cols:
                found += f" (plus {len(label_cols)} label column{'s' if len(label_cols) > 1 else ''})"
            raise ValueError(
                f"The data does not fit {t} treatments × {r} replications × {k} character{'s' if k > 1 else ''}: "
                f"it has {found}. For these numbers the data should be one of: "
                f"(1) one row per plot — {t * r} rows, {k} number column{'s' if k > 1 else ''}; "
                f"(2) one row per treatment — {t} rows, {r * k} number columns; "
                f"(3) one block per character — {t * k} rows, {r} number columns. "
                "Check the numbers of treatments, replications and characters (or leave them blank for a sheet with a "
                "Replication column), or use 'Convert data to template'.")
    base = "long" if layout in ("long", "long_rep") else "wide" if layout in ("wide", "wide_rep") else "stacked"
    if not shapes[base]:
        need = dict(long=f"{t * r} rows and {k}", wide=f"{t} rows and {r * k}", stacked=f"{t * k} rows and {r}")[base]
        raise ValueError(f"The data layout chosen needs {need} number columns, but the data has {m} rows and {c} "
                         "number columns. Choose 'Identify automatically' or check the numbers entered.")
    Y = np.full((k, t, r), np.nan)
    trt_names = None
    desc = []
    if base == "long":
        if trt_col is not None:
            order = []
            for row in rows:
                if row[trt_col] not in order:
                    order.append(row[trt_col])
            if len(order) != t:
                raise ValueError(f"The treatment column has {len(order)} different names ({', '.join(order[:6])}"
                                 f"{' …' if len(order) > 6 else ''}) but {t} treatments were entered.")
            trt_names = order
            ti = [order.index(row[trt_col]) for row in rows]
            if rep_col is not None:
                reps = sorted({row[rep_col] for row in rows}, key=_natural)
                if len(reps) != r:
                    raise ValueError(f"The replication column has {len(reps)} different values ({', '.join(reps[:6])}"
                                     f"{' …' if len(reps) > 6 else ''}) but {r} replications were entered.")
                ri = [reps.index(row[rep_col]) for row in rows]
            else:
                seen = {}
                ri = []
                for x in ti:
                    ri.append(seen.get(x, 0))
                    seen[x] = seen.get(x, 0) + 1
            desc.append(f"treatments from column '{header[trt_col] if header else trt_col + 1}'"
                        + (f", replications from column '{header[rep_col] if header else rep_col + 1}'" if rep_col is not None else ""))
        elif layout == "long_rep":
            ti = [i % t for i in range(m)]
            ri = [i // t for i in range(m)]
            desc.append("rows in replication-wise order (R1T1, R1T2, ...)")
        else:
            if rep_col is not None:
                reps = sorted({row[rep_col] for row in rows}, key=_natural)
                ri = [reps.index(row[rep_col]) for row in rows]
                counter = {}
                ti = []
                for x in ri:
                    ti.append(counter.get(x, 0))
                    counter[x] = counter.get(x, 0) + 1
                desc.append("replications from the label column; treatments in the order they appear within each replication")
            else:
                ti = [i // r for i in range(m)]
                ri = [i % r for i in range(m)]
                desc.append("rows in treatment-wise order (T1R1, T1R2, ...)")
        for row_i, (a, b) in enumerate(zip(ti, ri)):
            if a >= t or b >= r or not np.isnan(Y[0, a, b]):
                raise ValueError(f"Data row {row_i + 1} repeats a treatment and replication that already appeared "
                                 f"(or there are more rows than {t} treatments × {r} replications). Each plot must "
                                 "appear once.")
            Y[:, a, b] = X[row_i]
        char_names = head_names
        desc.insert(0, f"one row per plot: {m} rows = {t} treatments × {r} replications, {k} character column(s)")
    elif base == "wide":
        for j in range(c):
            ch, rp = (j // r, j % r) if layout != "wide_rep" else (j % k, j // k)
            Y[ch, :, rp] = X[:, j]
        if trt_col is not None:
            trt_names = [row[trt_col] for row in rows]
        char_names = None
        if head_names:
            step = r if layout != "wide_rep" else 1
            char_names = [re.sub(r"[\s_\-]*(r|rep|replication|block)?[\s_\-]*\d+$", "", head_names[ch * step], flags=re.I).strip()
                          or head_names[ch * step] for ch in range(k)]
        desc.insert(0, f"one row per treatment: {t} rows; {c} columns = {k} character(s) × {r} replications "
                       + ("(characters side by side)" if layout != "wide_rep" else "(replications side by side)"))
    else:
        def names(j, ch):
            return [row[j] for row in rows[ch * t:(ch + 1) * t]]
        if trt_col is None:
            # a misspelt name in a later block leaves the label column unrecognised; it still names the treatments
            # when the first block has t different names and later blocks use some of them
            trt_col = next((j for j in label_cols if j != rep_col and len(set(names(j, 0))) == t
                            and any(set(names(j, 0)) & set(names(j, ch)) for ch in range(1, k))), None)
        for ch in range(k):
            move = _same_order(names(trt_col, 0), names(trt_col, ch), "treatment", ch + 1) if trt_col is not None else None
            Y[ch] = X[ch * t:(ch + 1) * t][move if move else slice(None)]
        if trt_col is not None:
            trt_names = [row[trt_col] for row in rows[:t]]
        char_names = None
        desc.insert(0, f"one block per character: {k} blocks of {t} rows × {r} replications")
    return Y, char_names, trt_names, "; ".join(desc)


def multi_character(text: str, t: int, r: int, k: int, design: str = "crd", layout: str = "auto",
                    char_names: list[str] | None = None, trt_names: list[str] | None = None,
                    method: str = "lsd", pairwise: bool = True) -> Result:
    Y, auto_chars, auto_trts, desc = identify(text, t, r, k, layout)
    design = design.lower()
    chars = char_names if char_names and len(char_names) == k else (auto_chars if auto_chars and len(auto_chars) == k else None)
    chars = labels("Character ", k, chars)
    trts = trt_names if trt_names and len(trt_names) == t else (auto_trts if auto_trts and len(auto_trts) == t else None)
    trts = labels("T", t, trts)
    if design == "rbd" and np.isnan(Y).any():
        raise ValueError("An RBD needs a value for every treatment in every replication, and some cells are empty. "
                         "Fill them in, choose CRD, or use 'RBD with Missing Plots'.")
    res = Result(f"{'CRD' if design == 'crd' else 'RBD'} analysis of {k} character{'s' if k > 1 else ''} "
                 f"({t} treatments × {r} replications)")
    res.note(f"Identified layout: {desc}. Characters: {', '.join(chars)}.", "Data")
    summary, mean_se = [], [[nm] for nm in trts]
    details = []
    for ci, ch in enumerate(chars):
        M = Y[ci]
        obs = ~np.isnan(M)
        n_i = obs.sum(axis=1)
        if (n_i < 1).any():
            raise ValueError(f"{ch}: at least one treatment has no values at all. Every treatment needs at least one.")
        vals = [M[i][obs[i]] for i in range(t)]
        N = int(n_i.sum())
        G = float(np.nansum(M))
        Z = centred(M)
        CF = float(np.nansum(Z)) ** 2 / N
        raw = float(np.nansum(M ** 2))
        tss = float(np.nansum(Z ** 2)) - CF
        trss = clean_ss(float(sum(Z[i][obs[i]].sum() ** 2 / n_i[i] for i in range(t))) - CF, tss, raw)
        if design == "rbd":
            rss = clean_ss(float((Z.sum(axis=0) ** 2).sum() / t - CF), tss, raw)
            ess = clean_ss(tss - trss - rss, tss, raw)
            dfe = (t - 1) * (r - 1)
        else:
            rss = None
            ess = clean_ss(tss - trss, tss, raw)
            dfe = N - t
        if dfe < 1:
            raise ValueError(f"{ch}: there is nothing left to estimate the error from; more replications are needed.")
        mse = ess / dfe
        if mse > 0:
            F = (trss / (t - 1)) / mse
            p = float(stats.f.sf(F, t - 1, dfe))
        else:
            F, p = "NA", float("nan")
            res.note(f"{ch}: the error sum of squares is zero (the replications agree perfectly after removing "
                     "treatment and replication effects), so F, t and C.D. are undefined. Check the data.", "Warning")
        r_h = t / (1 / n_i).sum()                      # harmonic mean replication (= r when balanced)
        sem = math.sqrt(mse / r_h)
        sed = math.sqrt(2 * mse / r_h)
        t5, t1 = t_crit(0.05, dfe), t_crit(0.01, dfe)
        gm = G / N
        means = np.array([v.mean() for v in vals])
        sds = [v.std(ddof=1) if len(v) > 1 else float("nan") for v in vals]
        ses = [s / math.sqrt(len(v)) if len(v) > 1 else float("nan") for s, v in zip(sds, vals)]
        summary.append([ch, gm, F, p, sig_mark(p), sem, sed, Cd(t5 * sed, p, 0.05),
                        Cd(t1 * sed, p, 0.01), math.sqrt(mse) / gm * 100 if gm else "NA",
                        t5, t1, dfe])
        for i in range(t):
            mean_se[i].append(f"{means[i]:.4f} ± {sem:.4f}")
        anova = [["Treatments", t - 1, trss, trss / (t - 1), F, p, sig_mark(p)]]
        if design == "rbd":
            Fr = (rss / (r - 1)) / mse if mse > 0 else float("nan")
            pr = float(stats.f.sf(Fr, r - 1, dfe)) if mse > 0 else float("nan")
            anova.insert(0, ["Replications", r - 1, rss, rss / (r - 1), Fr, pr, sig_mark(pr)])
        anova += [["Error", dfe, ess, mse, None, None, None], ["Total", N - 1, tss, None, None, None, None]]
        details.append((ch, anova, [[trts[i], int(n_i[i]), means[i], sds[i], ses[i], float(vals[i].min()), float(vals[i].max())]
                                    for i in range(t)], means, n_i, mse, dfe, vals, (t5, t1, sed)))
    # one summary (it used to be two near-identical tables): the thesis columns first, the working columns after
    res.table("Summary across characters (Mean ± SE(m), C.D., C.V., F, p)",
              ["Character", "Mean ± SE(m)", "C.D. (5%)", "C.V. (%)", "F cal.", "p-value", "Sig.", "SE(d)", "C.D. (1%)",
               "t (5%)", "t (1%)", "Error df"],
              [[row[0], f"{row[1]:.4f} ± {row[5]:.4f}", row[7], row[9], row[2], row[3], row[4], row[6], row[8],
                row[10], row[11], row[12]] for row in summary])
    cd_note(res)
    res.table("Treatment means ± SE(m)", ["Treatment"] + chars, mean_se)
    res.note("SE(m) = √(EMS/r) and SE(d) = √(2·EMS/r) use the pooled error mean square; C.D. = t × SE(d) with the "
             "table t at the error df (shown as t (5%) and t (1%)). In the per-treatment tables SD is the standard "
             "deviation of that treatment's replications and SE = SD/√n.")
    for ch, anova, trows, means, n_i, mse, dfe, vals, (t5, t1, sed) in details:
        res.table(f"{ch}: ANOVA", ["Source of variation", "df", "SS", "MSS", "F cal.", "p-value", "Sig."], anova)
        res.table(f"{ch}: treatment mean, SD and SE", ["Treatment", "n", "Mean", "SD", "SE (SD/√n)", "Min", "Max"], trows)
        p_trt = anova[-3][5] if isinstance(anova[-3][5], float) and not math.isnan(anova[-3][5]) else None
        if pairwise and t <= 20:
            prs = []
            for i in range(t):
                for j in range(i + 1, t):
                    se_ij = math.sqrt(mse * (1 / n_i[i] + 1 / n_i[j]))
                    if se_ij == 0:
                        prs.append([f"{trts[i]} vs {trts[j]}", means[i] - means[j], 0.0, "NA", "NA"])
                        continue
                    tv = (means[i] - means[j]) / se_ij
                    pv = float(2 * stats.t.sf(abs(tv), dfe))
                    prs.append([f"{trts[i]} vs {trts[j]}", means[i] - means[j], se_ij, tv, pv])
            adj = holm([r[4] if isinstance(r[4], float) else None for r in prs])
            prs = [r + [a if a is not None else "NA", sig_mark(a) if a is not None else ""] for r, a in zip(prs, adj)]
            res.table(f"{ch}: pairwise t-tests (pooled error)",
                      ["Pair", "Difference", "SE(d)", "t value", "p-value", "Holm-adjusted p", "Sig."], prs)
            res.note(f"{ch}: {len(prs)} pairwise tests. The plain p value of each test does not allow for the number of "
                     "comparisons; judge significance by the Holm-adjusted p (family-wise 5%)"
                     + (", and only after a significant treatment F test." if p_trt is None or p_trt >= 0.05
                        else "."))
        if method and method != "none":
            rows, _ = compare_means(trts, list(means), mse, dfe, t / (1 / n_i).sum(), method, reps=[int(x) for x in n_i])
            rows, ns = protect(rows, p_trt)
            res.table(f"{ch}: mean comparison — {METHOD_LABEL[method]}", ["Treatment", "Mean", "Group"], rows)
            if ns:
                protect_note(res, p_trt, f"{ch}: treatments")
        res.chart("bars", f"{ch}: treatment means ± SE", {
            "ylabel": ch, "err_label": "Mean ± SE",
            "groups": [{"name": trts[i], "mean": float(means[i]),
                        "err": float(vals[i].std(ddof=1) / math.sqrt(len(vals[i]))) if len(vals[i]) > 1 else 0.0,
                        "points": [float(v) for v in vals[i]]} for i in range(len(trts))]})
    res.data("Y", Y.tolist())
    res.data("summary", summary)
    res.tabs = list(chars) if k > 1 else None
    return res
