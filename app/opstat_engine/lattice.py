"""Alpha lattice and other resolvable incomplete block designs (square and rectangular lattices, balanced lattice): every
genotype once in each replication, each replication split into small blocks.

- Intra-block analysis: least squares with fixed blocks, treatments adjusted for blocks.
- Recovery of inter-block information: blocks random, variance components by REML. The likelihood has one unknown, the
  ratio of block to error variance; it is solved exactly from the eigenvalues of the block matrix, so there is no
  iterative fit that could stop early."""
from __future__ import annotations

import itertools
import math
import re

import numpy as np
from scipy import optimize, stats

from .assumptions import add_assumption_checks
from .common import CD_NOTE, MISSING_MARKS, Cd, Result, centred, p_text, t_crit, to_number
from .compare import letter_groups, letters_from_significance, protect, protect_note, srange_ppf
from .designs import ANOVA_COLS, _anova_rows, _cleaner, _require_error, natural_key
from .longform import is_name_heading, is_serial_heading

ROLES = ("Replication", "Block", "Genotype")
_LAYOUT = ("Give one row per plot with the columns Replication, Block, Genotype and then one column of values per "
           "character.")
Record = tuple[str, str, str, float]
PAIRWISE_UP_TO = 50          # more genotypes than this: letters from the average SE(d), as pair-by-pair letters become unreadable


# ---------------------------------------------------------------- reading the sheet
_POSITION = re.compile(r"^(row|col|column|range|x|y)s?(\s*(no|number)\.?)?$", re.I)          # where the plot lies, not a measurement
_TRIAL = re.compile(r"^(location|site|place|year|season|environment|env|trial)s?$", re.I)


def _role(heading: str) -> str | None:
    if re.search(r"\d", heading):                       # 'Rep 1', 'Block 2': the label of a plot, not a heading
        return None
    words = set(re.findall(r"[a-z]+", heading.lower()))
    if words & {"block", "blocks", "blk", "iblock", "blockno"}:
        return "Block"
    if words & {"rep", "reps", "repno", "replication", "replications", "replicate", "replicates", "superblock"}:
        return "Replication"
    return "Genotype" if is_name_heading(heading) else None


def read_plots(text: str) -> tuple[list[str], list[list[Record]], str]:
    """Rows of (replication, block, genotype, value ...) -> the character names, one list of records per character and a
    note that says how the columns were read.
    With headings the columns may be in any order and a plot number column is left out. A blank replication or block
    cell repeats the one above it."""
    rows = []
    for i, line in enumerate(text.strip("\r\n").splitlines(), 1):
        if line.strip():
            cells = line.split("\t") if "\t" in line else line.split(",") if "," in line else line.split()
            rows.append((i, [c.strip() for c in cells]))
    if not rows:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    first = rows[0][1]
    if len(first) < 4:
        raise ValueError(f"Row {rows[0][0]} has {len(first)} column{'s' if len(first) > 1 else ''}. {_LAYOUT}")
    roles = [_role(c) for c in first]
    where = {r: roles.index(r) for r in ROLES if r in roles}
    names: list[str] = []
    left_out: list[int] = []
    if where:
        rows = rows[1:]
        if len(where) < 3:                      # guessing here could take the replications for the genotypes
            raise ValueError(f"No column heading was found for {' and '.join(r for r in ROLES if r not in where)}. {_LAYOUT}")
        values = [j for j, h in enumerate(first) if j not in where.values() and not is_serial_heading(h)]
        left_out = [j for j in values if _POSITION.match(first[j].strip())]
        for j in [j for j in values if _TRIAL.match(first[j].strip())]:
            seen = {cells[j] for _, cells in rows if j < len(cells) and cells[j]}
            if len(seen) > 1:
                raise ValueError(f"The {first[j]} column holds {len(seen)} different names. Analyse one {first[j].lower()} at a time.")
            left_out.append(j)
        values = [j for j in values if j not in left_out]
        names = [first[j] or f"Character {k}" for k, j in enumerate(values, 1)]
    else:
        where = {r: j for j, r in enumerate(ROLES)}
        values = list(range(3, len(first)))
        try:
            float(first[3])
        except ValueError:
            if first[3].lower() not in MISSING_MARKS:                   # headings in other words
                raise ValueError(f"The headings {', '.join(first[:3])} do not say which column is which. {_LAYOUT}") from None
    names = names or ([f"Character {k}" for k in range(1, len(values) + 1)] if len(values) > 1 else ["Value"])
    if not values:
        raise ValueError(f"No column of values was found. {_LAYOUT}")
    if len(set(names)) != len(names):
        names = [f"{n} ({k})" if names.count(n) > 1 else n for k, n in enumerate(names, 1)]
    if not rows:
        raise ValueError(f"The data has a heading row but no plots. {_LAYOUT}")
    above, filled = {"Replication": "", "Block": ""}, 0
    out: list[list[Record]] = [[] for _ in values]
    for i, cells in rows:
        cells = cells + [""] * (len(first) - len(cells))
        if len(cells) > len(first):
            raise ValueError(f"Row {i} has {len(cells)} columns, but the first row has {len(first)}. {_LAYOUT}")
        key = {r: cells[where[r]] for r in ROLES}
        filled += any(not key[r] for r in above)
        for r in above:
            above[r] = key[r] = key[r] or above[r]
        for r in ROLES:
            if not key[r]:
                raise ValueError(f"Row {i}: the {r.lower()} is empty. {_LAYOUT}")
        for k, j in enumerate(values):
            if cells[j].lower() in MISSING_MARKS:
                raise ValueError(f"Row {i}: no value for {key['Genotype']} in replication {key['Replication']} ({names[k]}). "
                                 "This analysis needs every plot: each genotype once in every replication.")
            out[k].append((key["Replication"], key["Block"], key["Genotype"], to_number(cells[j], i, j + 1)))
    counts = {r: len({rec[j] for rec in out[0]}) for j, r in enumerate(ROLES)}
    if counts["Replication"] > counts["Genotype"]:
        raise ValueError(f"The columns read as {counts['Replication']} replications of only {counts['Genotype']} genotypes, so they "
                         f"are probably in another order. {_LAYOUT}")
    blocks = len({(rec[0], rec[1]) for rec in out[0]})
    note = (f"Read as {counts['Genotype']} genotypes (column {where['Genotype'] + 1}) in {counts['Replication']} replications (column "
            f"{where['Replication'] + 1}) and {blocks} blocks (column {where['Block'] + 1}).")
    if left_out:
        note += f" Not analysed: {', '.join(first[j] for j in left_out)}."
    if filled:
        note += f" {filled} row{'s' if filled > 1 else ''} with an empty replication or block took the one above."
    return names, out, note


# ---------------------------------------------------------------- the design
def _parts(n: int, pairs: list[tuple[int, int]]) -> list[set[int]]:
    """Connected parts of the graph with nodes 0 ... n-1."""
    link: list[set[int]] = [set() for _ in range(n)]
    for a, b in pairs:
        link[a].add(b)
        link[b].add(a)
    left, out = set(range(n)), []
    while left:
        part, todo = set(), [min(left)]
        while todo:
            x = todo.pop()
            if x not in part:
                part.add(x)
                todo += link[x] - part
        out.append(part)
        left -= part
    return out


def _layout(records: list[Record]):
    """Names and index arrays of the plots, after checking that the design can be analysed."""
    reps = sorted({r[0] for r in records}, key=natural_key)
    genos = sorted({r[2] for r in records}, key=natural_key)
    if len(reps) < 2:
        raise ValueError("The data has only one replication. A lattice analysis needs at least two replications, each with "
                         "every genotype once.")
    if len(genos) < 3:
        raise ValueError("At least three genotypes are needed.")
    count: dict[tuple[str, str], int] = {}
    for rep, _, g, _ in records:
        count[rep, g] = count.get((rep, g), 0) + 1
    for rep in reps:
        for g in genos:
            n = count.get((rep, g), 0)
            if n != 1:
                raise ValueError(f"Genotype {g} is " + ("missing from" if n == 0 else f"entered {n} times in")
                                 + f" replication {rep}. Every genotype must occur exactly once in each replication: check "
                                 "the spelling of the names and look for a missing plot.")
    blocks = sorted({(r[0], r[1]) for r in records}, key=lambda b: (natural_key(b[0]), natural_key(b[1])))
    if len(blocks) == len(reps):
        raise ValueError("Each replication has only one block, so this is an ordinary randomized block design. Use the RBD "
                         "analysis, or check the Block column.")
    ri, bi, gi = ({v: k for k, v in enumerate(x)} for x in (reps, blocks, genos))
    rep = np.array([ri[r[0]] for r in records])
    blk = np.array([bi[r[0], r[1]] for r in records])
    trt = np.array([gi[r[2]] for r in records])
    t = len(genos)
    parts = _parts(t + len(blocks), [(int(g), t + int(b)) for g, b in zip(trt, blk)])
    if len(parts) > 1:
        small = min(([genos[i] for i in sorted(p) if i < t] for p in parts), key=len)
        shown = ", ".join(small[:6]) + (" ..." if len(small) > 6 else "")
        raise ValueError(f"The design is disconnected: the genotypes {shown} never share a block, directly or through other "
                         "genotypes, with the rest, so the two sets cannot be compared after adjusting for blocks. Check the "
                         "Block column; if the plan really is like this, analyse the trial as an RBD.")
    return reps, blocks, genos, rep, blk, trt


def _reml_ratio(d: np.ndarray, w2: np.ndarray, s0: float, nu: int) -> float:
    """The ratio block variance / error variance with the largest restricted likelihood (0 when the blocks do not differ
    more than the error). d: eigenvalues of Z'MZ, w2: squared block contrasts, s0: intra-block error SS."""
    def loss(g):                                            # -2 log restricted likelihood + constant
        return nu * math.log(s0 + float((w2 / (1 + g * d)).sum())) + float(np.log1p(g * d).sum())

    def slope(g):
        v = 1 + g * d
        return float((d / v).sum()) - nu * float((w2 * d / v ** 2).sum()) / (s0 + float((w2 / v).sum()))
    grid = np.concatenate([[0.0], np.logspace(-8, 8, 321) / d.mean()])
    values = [loss(g) for g in grid]
    k = int(np.argmin(values))
    if k == 0 or (k == 1 and slope(0.0) >= 0):
        return 0.0
    lo, hi = grid[k - 1], grid[min(k + 1, len(grid) - 1)]
    if slope(lo) >= 0 or slope(hi) <= 0:
        return float(grid[k])
    return float(optimize.brentq(slope, lo, hi, xtol=1e-14 * hi, rtol=1e-14, maxiter=500))


def fit(records: list[Record]) -> dict:
    """All numbers of the analysis, unrounded."""
    reps, blocks, genos, rep, blk, trt = _layout(records)
    raw = np.array([r[3] for r in records], float)
    n, t, r, b = len(raw), len(genos), len(reps), len(blocks)
    y = centred(raw)
    tss = float((y ** 2).sum())
    clean = _cleaner(tss, float((raw ** 2).sum()))
    # treatments and replications are orthogonal (each genotype once per replication)
    rep_ss = clean(float((np.bincount(rep, y) ** 2).sum()) / t)
    trt_ss = clean(float((np.bincount(trt, y) ** 2).sum()) / r)

    def sweep(A):                       # residuals after removing treatments and replications
        T, R = np.zeros((t, A.shape[1])), np.zeros((r, A.shape[1]))
        np.add.at(T, trt, A)
        np.add.at(R, rep, A)
        return A - T[trt] / r - R[rep] / t + A.mean(axis=0)
    Z = np.zeros((n, b))
    Z[np.arange(n), blk] = 1
    e_rbd = sweep(y[:, None])[:, 0]
    rbd_ss, rbd_df = clean(float(e_rbd @ e_rbd)), (r - 1) * (t - 1)
    MZ = sweep(Z)
    val, vec = np.linalg.eigh(Z.T @ MZ)
    keep = val > 1e-9 * val.max()
    d, vec = val[keep], vec[:, keep]
    q = vec.T @ (Z.T @ e_rbd)
    w2 = q ** 2 / d
    blk_adj, blk_df = clean(float(w2.sum())), len(d)
    err_df = rbd_df - blk_df
    if err_df < 1:
        raise ValueError(f"The design leaves no degrees of freedom for error: {n} plots are used up by {t} genotypes and {b} "
                         "blocks. More replications (or larger blocks) are needed.")
    e_intra = e_rbd - MZ @ (vec @ (q / d))
    err_ss = clean(float(e_intra @ e_intra))
    mse = err_ss / err_df
    _require_error(mse, err_df, "the variation within blocks")
    sizes = np.bincount(blk)
    blk_unadj = clean(float((np.bincount(blk, y) ** 2 / sizes).sum()) - rep_ss)
    trt_adj = clean(trt_ss + blk_adj - blk_unadj)

    ratio = _reml_ratio(d, w2, err_ss, rbd_df)
    s2e = (err_ss + float((w2 / (1 + ratio * d)).sum())) / rbd_df
    # generalised least squares; replications coded as deviations, so each treatment effect is a mean over replications
    X = np.zeros((n, t + r - 1))
    X[np.arange(n), trt] = 1
    last = rep == r - 1
    X[~last, t + rep[~last]] = 1
    X[last, t:] = -1

    def gls(shrink):                    # shrink_b = ratio / (1 + ratio n_b); 1 / n_b is the fixed-block limit
        XZ = X.T @ Z
        A = X.T @ X - (XZ * shrink) @ XZ.T
        rhs = X.T @ y - XZ @ (shrink * np.bincount(blk, y))
        return A, rhs
    A, rhs = gls(ratio / (1 + ratio * sizes))
    C = np.linalg.inv(A)
    adj = (C @ rhs)[:t]
    V = C[:t, :t] * s2e
    contrast = np.eye(t)[1:] - np.eye(t)[0]
    diff = contrast @ adj
    f_reml = float(diff @ np.linalg.solve(contrast @ V @ contrast.T, diff)) / (t - 1)
    A, rhs = gls(1 / sizes)              # replications drop out here, so use the generalised inverse
    P = np.linalg.pinv(A, rcond=1e-10, hermitian=True)
    intra = (P @ rhs)[:t]

    def sed_of(W):
        v = np.diag(W)
        return np.sqrt(np.clip(v[:, None] + v[None, :] - 2 * W, 0, None))
    sed, sed_intra = sed_of(V), sed_of(P[:t, :t] * mse)
    up = np.triu_indices(t, 1)
    mean = float(raw.mean())
    return {"reps": reps, "blocks": blocks, "genos": genos, "n": n, "sizes": sizes, "mean": mean, "residuals": e_intra,
            "groups": [raw[trt == i].tolist() for i in range(t)],
            "ss": {"rep": rep_ss, "blk_unadj": blk_unadj, "trt_adj": trt_adj, "trt_unadj": trt_ss, "blk_adj": blk_adj,
                   "error": err_ss, "total": tss, "rbd_error": rbd_ss},
            "df": {"rep": r - 1, "blk": blk_df, "blk_unadj": b - r, "trt": t - 1, "error": err_df, "rbd_error": rbd_df},
            "mse": mse, "rbd_mse": rbd_ss / rbd_df, "s2b": ratio * s2e, "s2e": s2e, "f_reml": f_reml,
            "p_reml": float(stats.f.sf(f_reml, t - 1, err_df)),
            "means": np.bincount(trt, raw - mean) / r + mean, "adjusted": adj + mean,
            "intra": intra - intra.mean() + mean, "se": np.sqrt(np.diag(V)), "sed": sed, "sed_intra": sed_intra,
            "sed_mean": float(sed[up].mean()), "sed_min": float(sed[up].min()), "sed_max": float(sed[up].max()),
            "sed_intra_mean": float(sed_intra[up].mean()),
            "re": 100 * (2 * rbd_ss / rbd_df / r) / float((sed[up] ** 2).mean())}


def alpha_lattice(records: list[Record], method: str = "lsd") -> Result:
    """records: (replication, block, genotype, value), one per plot."""
    if method not in ("lsd", "tukey", "none"):
        raise ValueError("Choose LSD, Tukey or none for the mean comparison.")
    m = fit(records)
    genos, ss, df = m["genos"], m["ss"], m["df"]
    t, r = len(genos), len(m["reps"])
    lo, hi = int(m["sizes"].min()), int(m["sizes"].max())
    res = Result("Alpha Lattice Design (resolvable incomplete blocks)")
    res.table("Design", ["Genotypes", "Replications", "Blocks", "Block size", "Plots", "Grand mean"],
              [[t, r, len(m["blocks"]), str(lo) if lo == hi else f"{lo} to {hi}", m["n"], m["mean"]]])
    err = (m["mse"], df["error"])
    rows = _anova_rows([("Replications", df["rep"], ss["rep"], err),
                        ("Blocks within replications (unadjusted)", df["blk_unadj"], ss["blk_unadj"], None),
                        ("Genotypes (adjusted for blocks)", df["trt"], ss["trt_adj"], err),
                        ("Intra-block error", df["error"], ss["error"], None),
                        ("Total", m["n"] - 1, ss["total"], None)])
    res.table("Intra-block ANOVA (blocks fixed)", ANOVA_COLS, rows)
    res.table("Intra-block ANOVA, blocks adjusted for genotypes", ANOVA_COLS, _anova_rows([
        ("Replications", df["rep"], ss["rep"], err),
        ("Genotypes (unadjusted)", df["trt"], ss["trt_unadj"], err),
        ("Blocks within replications (adjusted)", df["blk"], ss["blk_adj"], err),
        ("Intra-block error", df["error"], ss["error"], None),
        ("Total", m["n"] - 1, ss["total"], None)]))
    res.note("Both tables split the same total. The first gives the test of genotypes free of block differences; the second "
             "shows whether the incomplete blocks removed any variation.")
    add_assumption_checks(res, m["residuals"], m["groups"],
                          note="Residuals are those of the intra-block model; groups for the variance tests are the genotypes.")
    total = m["s2b"] + m["s2e"]
    res.table("Variance components (REML, blocks random)", ["Component", "Variance", "% of total"],
              [["Blocks within replications", m["s2b"], 100 * m["s2b"] / total], ["Error", m["s2e"], 100 * m["s2e"] / total]])
    if m["s2b"] == 0:
        res.note("The block variance is estimated as zero: blocks within a replication differed no more than plots within a "
                 "block. The adjusted means are then the ordinary means and the error variance is that of an RBD.", "Zero block variance")
    res.table("Test of genotypes (REML, blocks random)", ["Source of variation", "df", "Error df", "F cal.", "p-value"],
              [["Genotypes", df["trt"], df["error"], m["f_reml"], m["p_reml"]]])
    tc = t_crit(0.05, df["error"])
    res.table("SE(d) and C.D. of adjusted means", ["Comparison", "SE(d)", "C.D. (5%)", "C.D. (1%)", "Error df"],
              [[what, s, Cd(tc * s, m["p_reml"], 0.05), Cd(t_crit(0.01, df["error"]) * s, m["p_reml"], 0.01), df["error"]]
               for what, s in (("Average of all pairs", m["sed_mean"]), ("Smallest (most often in the same block)", m["sed_min"]),
                               ("Largest", m["sed_max"]))])
    if any(c.ns for c in res.sections[-1]["_raw"][0][2:4]):
        res.note(CD_NOTE, "NS")
    res.table("Efficiency compared with an RBD",
              ["RBD error MS", "Effective error variance", "Relative efficiency over RBD (%)", "C.V. (%)"],
              [[m["rbd_mse"], m["rbd_mse"] * 100 / m["re"], m["re"], math.sqrt(m["s2e"]) / m["mean"] * 100 if m["mean"] else None]])
    order = sorted(range(t), key=lambda i: -m["adjusted"][i])
    res.table("Genotype means", ["Genotype", "Unadjusted mean", "Adjusted mean (REML)", "SE of adjusted mean",
                                 "Adjusted mean (intra-block)"],
              [[genos[i], m["means"][i], m["adjusted"][i], m["se"][i], m["intra"][i]] for i in order])
    if method != "none":
        crit = tc if method == "lsd" else srange_ppf(0.95, t, float(df["error"])) / math.sqrt(2)
        a = m["adjusted"]
        separated = m["p_reml"] < 0.05
        tags = [""] * t
        if separated and t > PAIRWISE_UP_TO:
            tags = letter_groups(list(a), lambda _: crit * m["sed_mean"])
        elif separated:
            tags = letters_from_significance(list(a), (np.abs(a[:, None] - a[None, :]) >= crit * m["sed"]).tolist())
        rows, _ = protect([[genos[i], a[i], tags[i]] for i in order], m["p_reml"])
        res.table(f"Mean comparison — {'pairwise LSD' if method == 'lsd' else 'Tukey HSD'} on adjusted means (α = 0.05)",
                  ["Genotype", "Adjusted mean", "Group"], rows)
        if separated:
            res.note("Means sharing a common letter do not differ significantly at 5%. " + (
                "Each pair is tested with its own SE(d)." if t <= PAIRWISE_UP_TO else
                f"With more than {PAIRWISE_UP_TO} genotypes the average SE(d) is used for every pair."))
        else:
            protect_note(res, m["p_reml"], "Genotypes")
    res.note(f"Model: value = replication + block within replication + genotype + error. Intra-block analysis: least squares "
             f"with fixed blocks. REML: blocks random with variance σ²b, error variance σ²e; the adjusted means are the "
             f"generalised least squares means averaged over replications. F, SE(d) and C.D. use the intra-block error df "
             f"({df['error']}), as R's agricolae PBIB.test does; other packages may use Kenward-Roger df, which are a little "
             "different. Relative efficiency = RBD error MS / effective error variance × 100, where the effective error "
             "variance is r/2 times the average squared SE(d) of the adjusted means.", "Method")
    gain = m["re"] - 100
    res.note(f"The genotypes {'differ' if m['p_reml'] < 0.05 else 'do not differ'} significantly (REML F test p "
             f"{'' if p_text(m['p_reml']).startswith('<') else '= '}{p_text(m['p_reml'])}). "
             + (f"The incomplete blocks made the trial {gain:.1f}% more efficient than an RBD of the same size. "
                if gain > 0.05 else "The incomplete blocks gave no useful gain over an RBD of the same size. ")
             + "Report the adjusted means (REML) with the average SE(d) and C.D.", "Interpretation")
    for key in ("s2b", "s2e", "mse", "rbd_mse", "f_reml", "p_reml", "sed_mean", "sed_intra_mean", "re", "ss", "df"):
        res.data(key, m[key])
    res.data("adjusted", dict(zip(genos, m["adjusted"].tolist())))
    return res


# ---------------------------------------------------------------- making an alpha design
def _field(q: int):
    """Addition and multiplication tables of the field with q elements, or None when q is not a prime power."""
    p = next(d for d in range(2, q + 1) if q % d == 0)
    m = round(math.log(q, p))
    if p ** m != q:
        return None
    digits = [tuple(x // p ** i % p for i in range(m)) for x in range(q)]
    number = {d: x for x, d in enumerate(digits)}
    add = np.array([[number[tuple((a + b) % p for a, b in zip(x, y))] for y in digits] for x in digits])

    def times(low):                                         # modulo x^m = -(low[0] + low[1] x + ...)
        out = np.zeros((q, q), int)
        for (i, x), (j, y) in itertools.product(enumerate(digits), repeat=2):
            c = [0] * (2 * m - 1)
            for a, b in itertools.product(range(m), repeat=2):
                c[a + b] = (c[a + b] + x[a] * y[b]) % p
            for h in range(2 * m - 2, m - 1, -1):
                for a in range(m):
                    c[h - m + a] = (c[h - m + a] - c[h] * low[a]) % p
            out[i, j] = number[tuple(c[:m])]
        return out
    for low in digits:                                      # the first polynomial that gives a field (no zero divisors)
        mul = times(low)
        if (mul[1:, 1:] > 0).all():
            return add, mul
    raise AssertionError("no irreducible polynomial")       # one exists for every prime power


def concurrence(design: list[list[list[int]]], t: int) -> np.ndarray:
    """How often each pair of treatments shares a block (diagonal: replications)."""
    N = np.zeros((t, sum(map(len, design))))
    for j, block in enumerate(b for rep in design for b in rep):
        N[block, j] = 1
    return N @ N.T


def efficiency_factor(design: list[list[list[int]]], t: int) -> float:
    """Average (harmonic mean) efficiency factor of the intra-block analysis; 0 for a disconnected design."""
    k, r = len(design[0][0]), len(design)
    e = 1 - np.linalg.eigvalsh(concurrence(design, t))[:-1] / (r * k)
    return 0.0 if e.min() < 1e-9 else float((t - 1) / (1 / e).sum())


def fewest_meetings(t: int, k: int, r: int) -> int:
    """A lower bound for the largest number of blocks shared by a pair of treatments, over all resolvable designs. A
    treatment has r(k-1) block mates among t-1 others; and if no pair meets more than m times, the block numbers of a
    treatment in any m+1 replications identify it, so t <= s^(m+1) with s = t/k blocks per replication."""
    s = t // k
    return next(m for m in range(1, r + 1) if m == r or (t <= s ** (m + 1) and r * (k - 1) <= m * (t - 1)))


def alpha_design(t: int, k: int, r: int, rng: np.random.Generator) -> list[list[list[int]]]:
    """Resolvable design for t treatments in r replications of t/k blocks of k plots (Patterson and Williams, 1976), as
    replications of blocks of treatment numbers, in random order. Pairs of treatments share as few blocks as possible,
    and of the arrangements tried the one with the best efficiency factor is taken."""
    if r < 2:
        raise ValueError("At least two replications are needed.")
    if not 2 <= k <= t // 2 or t % k:
        fits = [str(d) for d in range(2, t // 2 + 1) if t % d == 0]
        raise ValueError(f"{t} treatments cannot be divided into equal blocks of {k} plots. "
                         + (f"Block sizes that fit {t} treatments: {', '.join(fits)}." if fits else
                            f"No block size fits {t} treatments: add one or two entries (for example checks) to get a number "
                            "that can be divided."))
    s, need = t // k, fewest_meetings(t, k, r)
    field = _field(s)
    cyclic = (np.arange(s)[:, None] + np.arange(s)) % s
    # with k = s one replication can use the rows of the k x s array of treatments as its blocks
    square = k == s and (r == s + 1 if field else r > 2)
    cols = r - square

    def from_field():
        """Rows are polynomials without constant term, columns are points: two rows agree in at most `need` columns."""
        add, mul = field
        points, chosen = rng.permutation(s)[:cols], set()
        while len(chosen) < k:
            chosen.add(tuple(int(c) for c in rng.integers(0, s, need)))
        rows = []
        for coef in chosen:
            value = np.zeros(cols, int)
            for c in reversed(coef):                        # Horner: ((c_m x + ...) + c_1) x
                value = mul[add[value, c], points]
            rows.append(value)
        return add, np.array(rows)

    every = np.array(list(itertools.product(range(s), repeat=cols - 1))) if s ** (cols - 1) <= 3000 else None

    def from_search():
        """Cyclic design built row by row, each new row meeting the earlier ones as rarely as possible."""
        rows = np.zeros((1, cols), int)
        while len(rows) < k:
            new = every if every is not None else rng.integers(0, s, (1500, cols - 1))
            new = np.hstack([np.zeros((len(new), 1), int), new])
            gap = (new[:, None, :] - rows[None]) % s
            same = (gap[..., None] == gap[..., None, :]).sum(-1)
            score = same.max(axis=(1, 2)) * 1e6 + same.sum(axis=(1, 2))
            best = np.flatnonzero(score == score.min())
            rows = np.vstack([rows, new[rng.choice(best)]])
        return cyclic, rows

    def build(table, rows):
        reps = [[[] for _ in range(s)] for _ in range(cols)]
        for i, j, x in itertools.product(range(k), range(cols), range(s)):
            reps[j][table[x, rows[i, j]]].append(i * s + x)
        return reps + ([[list(range(i * s, i * s + s)) for i in range(k)]] if square else [])

    def pairings():
        """Blocks of two: rounds of a tournament in which everybody meets everybody once, repeated when r > t - 1."""
        rounds = []
        for q in range(t - 1):
            ring = [(q + i) % (t - 1) for i in range(t - 1)]
            rounds.append([[t - 1, ring[0]]] + [[ring[i], ring[-i]] for i in range(1, s)])
        return [rounds[i] for i in np.concatenate([rng.permutation(t - 1) for _ in range(-(-r // (t - 1)))])[:r]]
    best, key, good = None, None, 0
    for attempt in range(200):
        make = from_field if field and cols <= s and k <= s ** need and attempt % 2 == 0 else from_search
        design = pairings() if k == 2 else build(*make())
        met = concurrence(design, t)
        np.fill_diagonal(met, 0)
        now = (int(met.max()), -efficiency_factor(design, t))
        if now[1] < 0 and (key is None or now < key):
            best, key = design, now
        good += now[0] == need and now[1] < 0
        if good >= (20 if t <= 100 else 3) or (attempt >= 20 and t > 250 and best is not None):
            break
    if best is None:
        raise ValueError(f"No connected design was found for {t} treatments in blocks of {k} with {r} replications. Use a larger "
                         "block or one more replication.")
    label = rng.permutation(t)
    out = [[[int(label[v]) for v in rng.permutation(best[j][b])] for b in rng.permutation(s)] for j in rng.permutation(r)]
    return out
