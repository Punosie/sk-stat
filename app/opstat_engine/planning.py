"""Planning a field trial before it is sown: randomized field layouts with a field book (as agricolae's
design.* functions) and replication / power planning by exact noncentral-F power checked by Monte Carlo
simulation of the trial."""
from __future__ import annotations

import math
import secrets

import numpy as np
from scipy import stats

from .common import Result
from .lattice import alpha_design, concurrence, efficiency_factor, fewest_meetings

DESIGNS = {"crd": "Completely Randomized Design", "rbd": "Randomized Block Design", "lsd": "Latin Square Design",
           "split": "Split Plot Design (main plots in RBD)", "factorial": "Factorial in RBD",
           "alpha": "Alpha Lattice Design (resolvable incomplete blocks)"}


def _rng(seed):
    seed = int(seed) if seed not in (None, "") else secrets.randbelow(10 ** 6)
    return np.random.default_rng(seed), seed


def field_layout(design: str, treatments: list[str], reps: int, seed: int | None = None,
                 sub_treatments: list[str] | None = None, serpentine: bool = True,
                 block_size: int | None = None) -> Result:
    """Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub_treatments` factor B;
    an alpha lattice needs `block_size`, which must divide the number of treatments."""
    design = design.lower()
    if design not in DESIGNS:
        raise ValueError("Choose CRD, RBD, Latin square, split plot, factorial or alpha lattice.")
    T = [t for t in treatments if t]
    if len(T) < 2:
        raise ValueError("Enter at least two treatment names.")
    if len(set(T)) != len(T):
        raise ValueError("Treatment names must be different.")
    if design != "lsd" and reps < 2:
        raise ValueError("At least two replications are needed.")
    if design in ("split", "factorial"):
        S = [t for t in (sub_treatments or []) if t]
        if len(S) < 2 or len(set(S)) != len(S):
            raise ValueError("Enter at least two different sub-plot (factor B) treatment names.")
    rng, seed = _rng(seed)
    book = []          # plot, rep/block, row, column, treatment(s)
    per_block = len(T) * (len(S) if design in ("split", "factorial") else 1)
    base = 100         # plot number = block × base + position; a larger base keeps numbers unique in big blocks
    while per_block >= base:
        base *= 10
    if design == "crd":
        units = [t for t in T for _ in range(reps)]
        rng.shuffle(units)
        ncol = len(T)
        for i, t in enumerate(units):
            row, pos = divmod(i, ncol)
            col = pos if not serpentine or row % 2 == 0 else ncol - 1 - pos
            book.append([101 + i, "", row + 1, col + 1, t])
        head = ["Plot", "", "Row", "Column", "Treatment"]
    elif design == "rbd":
        for b in range(reps):
            order = rng.permutation(T)
            for j, t in enumerate(order):
                book.append([(b + 1) * base + j + 1, b + 1, b + 1, j + 1, t])
        head = ["Plot", "Block", "Row", "Column", "Treatment"]
    elif design == "lsd":
        m = len(T)
        cyclic = np.array([[(i + j) % m for j in range(m)] for i in range(m)])
        sq = cyclic[rng.permutation(m)][:, rng.permutation(m)]
        labs = rng.permutation(T)
        for i in range(m):
            for j in range(m):
                book.append([(i + 1) * base + j + 1, i + 1, i + 1, j + 1, labs[sq[i, j]]])
        head = ["Plot", "Row block", "Row", "Column", "Treatment"]
    elif design == "split":
        for b in range(reps):
            col = 0
            for a in rng.permutation(T):
                for s in rng.permutation(S):
                    col += 1
                    book.append([(b + 1) * base + col, b + 1, b + 1, col, f"{a} {s}", a, s])
        head = ["Plot", "Block", "Row", "Column", "Treatment", "Main plot", "Sub plot"]
    elif design == "alpha":
        if not block_size:
            raise ValueError("An alpha lattice needs the block size: the number of plots in each small block.")
        plan = alpha_design(len(T), block_size, reps, rng)
        while len(T) >= base:
            base *= 10
        for b, block in enumerate(b for rep in plan for b in rep):       # one row of the field per incomplete block
            rep = b // len(plan[0])
            for j, v in enumerate(block):
                pos = (b % len(plan[0])) * block_size + j + 1
                book.append([(rep + 1) * base + pos, rep + 1, b + 1, b + 1, j + 1, T[v]])
        head = ["Plot", "Replication", "Block", "Row", "Column", "Treatment"]
    else:  # factorial in RBD
        combos = [(a, s) for a in T for s in S]
        for b in range(reps):
            for j, k in enumerate(rng.permutation(len(combos))):
                a, s = combos[k]
                book.append([(b + 1) * base + j + 1, b + 1, b + 1, j + 1, f"{a} {s}", a, s])
        head = ["Plot", "Block", "Row", "Column", "Treatment", "Factor A", "Factor B"]
    if design == "crd":
        head = [h for h in head if h]
        book = [[r[0]] + r[2:] for r in book]
    res = Result(f"Field Layout — {DESIGNS[design]}")
    nrow = max(r[head.index("Row")] for r in book)
    ncol = max(r[head.index("Column")] for r in book)
    res.table("Plan", ["Design", "Treatments", "Replications", "Plots", "Field grid (rows × columns)", "Random seed"],
              [[DESIGNS[design], len(T) * (len(S) if design in ("split", "factorial") else 1),
                len(T) if design == "lsd" else reps, len(book), f"{nrow} × {ncol}", seed]])
    if design == "alpha":
        met = concurrence(plan, len(T))[np.triu_indices(len(T), 1)].astype(int)
        most, need = int(met.max()), fewest_meetings(len(T), block_size, reps)
        res.table("Alpha lattice", ["Block size", "Blocks per replication", "Most blocks shared by a pair of treatments",
                                    "Pairs that share that many", "Average efficiency factor"],
                  [[block_size, len(plan[0]), most, int((met == most).sum()), efficiency_factor(plan, len(T))]])
        res.note((f"No pair of treatments meets in more than {most} block{'s' if most > 1 else ''}, the fewest possible for "
                  "this number of treatments, block size and replications." if most == need else
                  f"Some pairs of treatments meet in {most} blocks; no arrangement with at most {need} was found for this number "
                  "of treatments, block size and replications.")
                 + " Analyse the trial with the Alpha Lattice Design analysis, using the Replication, Block and Treatment "
                   "columns of the field book.", "Alpha lattice")
    ti, ri, ci = head.index("Treatment"), head.index("Row"), head.index("Column")
    grid = [["" for _ in range(ncol)] for _ in range(nrow)]
    for r in book:
        grid[r[ri] - 1][r[ci] - 1] = f"{r[0]}: {r[ti]}"
    res.table("Field sketch (plot number: treatment)", ["Row"] + [f"C{j + 1}" for j in range(ncol)],
              [[i + 1] + grid[i] for i in range(nrow)])
    res.table("Field book", head + ["Observation"], [r + [""] for r in book])
    res.note(f"Re-use seed {seed} to reproduce exactly this layout. "
             + {"crd": "Treatments are allotted completely at random to all plots; plots are numbered 101, 102 … "
                       + ("in serpentine (zig-zag) order." if serpentine else "row by row."),
                "rbd": "Each block (one row of the field) contains every treatment once, in an independent random "
                       f"order; plot numbers are block × {base} + position.",
                "lsd": "A cyclic Latin square with rows, columns and treatment labels randomized: every treatment "
                       "appears once in each row and each column.",
                "split": "Main-plot treatments are randomized within each block and sub-plot treatments are "
                         "randomized separately within each main plot.",
                "factorial": "All treatment combinations are randomized within each block.",
                "alpha": "Each replication holds every treatment once, split into small blocks (one row of the map each). "
                         "Treatments are allotted to the design at random, and replications, blocks and plots within "
                         f"blocks are in random order; plot numbers are replication × {base} + position."}[design]
             + " Lay blocks across the fertility gradient, and download the field book to record observations.",
             "How to use")
    tlist = sorted({r[ti] for r in book})
    res.chart("field", "Field map", {
        "rows": nrow, "cols": ncol, "legend": tlist,
        "plots": [{"row": r[ri], "col": r[ci], "plot": r[0], "label": r[ti], "key": tlist.index(r[ti]),
                   "block": 0 if design == "crd" else r[head.index("Block")] if design == "alpha" else r[1]} for r in book],
        "group_rows": design in ("rbd", "split", "factorial", "alpha")})
    res.data("book", book)
    res.data("seed", seed)
    res.data("head", head)
    return res


# ---------------------------------------------------------------- power / replication planning
def _scenario(t, d, scenario):
    mu = np.zeros(t)
    if scenario == "one":            # one treatment differs from all the others by d
        mu[0] = d
    else:                            # two extreme treatments d apart, the rest in the middle (least favourable)
        mu[0], mu[1] = d / 2, -d / 2
    return mu


def power_analysis(design: str, t: int, mean: float, cv: float, diff_pct: float, alpha: float = 0.05,
                   r_max: int = 12, sims: int = 2000, scenario: str = "extremes", seed: int | None = None) -> Result:
    design = design.lower()
    if t < 2:
        raise ValueError("At least two treatments are needed.")
    if mean <= 0 or cv <= 0 or diff_pct <= 0:
        raise ValueError("Mean, C.V. and the difference to detect must be positive.")
    if not 0 < alpha < 0.5:
        raise ValueError("Significance level must be between 0 and 0.5.")
    r_max = max(2, min(int(r_max), 30))
    sims = max(200, min(int(sims), 20000))
    sigma = cv / 100 * mean
    d = diff_pct / 100 * mean
    mu = _scenario(t, d, scenario)
    tau2 = float(((mu - mu.mean()) ** 2).sum())
    rng, seed = _rng(seed)
    rows, curve_f, curve_t, sim_pts = [], [], [], []
    need80 = need90 = None
    for r in range(2, r_max + 1):
        df1 = t - 1
        df2 = t * (r - 1) if design == "crd" else (t - 1) * (r - 1)
        lam = r * tau2 / sigma ** 2
        fcrit = stats.f.ppf(1 - alpha, df1, df2)
        p_f = float(stats.ncf.sf(fcrit, df1, df2, lam))
        delta = d / math.sqrt(2 * sigma ** 2 / r)
        tcrit = stats.t.ppf(1 - alpha / 2, df2)
        p_t = float(stats.nct.sf(tcrit, df2, delta) + stats.nct.cdf(-tcrit, df2, delta))
        # Monte Carlo: simulate the whole trial `sims` times and analyse each one
        e = rng.normal(0.0, sigma, size=(sims, t, r))
        Y = mu[None, :, None] + e
        if design == "rbd":
            Y = Y + rng.normal(0.0, sigma, size=(sims, 1, r))       # block effects (removed by the analysis)
        tm = Y.mean(axis=2)
        gm = Y.mean(axis=(1, 2))
        sst_trt = r * ((tm - gm[:, None]) ** 2).sum(axis=1)
        if design == "rbd":
            bm = Y.mean(axis=1)
            resid = Y - tm[:, :, None] - bm[:, None, :] + gm[:, None, None]
        else:
            resid = Y - tm[:, :, None]
        mse = (resid ** 2).sum(axis=(1, 2)) / df2
        F = (sst_trt / df1) / mse
        p_sim = float((F > fcrit).mean())
        se_sim = math.sqrt(p_sim * (1 - p_sim) / sims)
        rows.append([r, df2, lam, p_f, p_sim, se_sim, p_t, math.sqrt(2 * mse.mean() / r), tcrit * math.sqrt(2 * sigma ** 2 / r)])
        curve_f.append([r, p_f])
        curve_t.append([r, p_t])
        sim_pts.append([r, p_sim])
        if need80 is None and p_f >= 0.8:
            need80 = r
        if need90 is None and p_f >= 0.9:
            need90 = r
    res = Result(f"Replication and Power Planning — {'CRD' if design == 'crd' else 'RBD'}")
    res.table("Assumptions", ["Treatments", "Expected mean", "C.V. (%)", "σ (error SD)", "Difference to detect",
                              "Scenario", "α", "Simulations per r", "Seed"],
              [[t, mean, cv, sigma, f"{diff_pct:g}% = {d:.4f}",
                "two treatments differ (others in between)" if scenario != "one" else "one treatment differs",
                alpha, sims, seed]])
    res.table("Power by number of replications", ["Replications", "Error df", "Noncentrality λ", "Power of F test (exact)",
                                                   "Power of F test (simulated)", "Simulation SE",
                                                   "Power of LSD test for the pair", "Average simulated SE(d)",
                                                   "Expected C.D. (α)"], rows)
    res.table("Recommendation", ["Target power", "Replications needed"],
              [["80%", need80 if need80 else f"more than {r_max}"], ["90%", need90 if need90 else f"more than {r_max}"]])
    res.note(f"σ = C.V. × mean / 100. Exact power uses the noncentral F distribution with λ = r·Σ(μᵢ − μ̄)²/σ²; it is "
             f"confirmed by simulating {sims} complete trials per replication level and analysing each by ANOVA "
             "(the simulated and exact powers should agree within about two simulation SEs). LSD power is the chance "
             "that the t test (C.D.) separates the two treatments that truly differ by the stated amount. Use a "
             "realistic C.V. from earlier trials of the same crop and character.", "Method")
    res.chart("xy", "Power curve", {
        "xlabel": "Replications", "ylabel": "Power", "ymin": 0, "ymax": 1, "hline": 0.8,
        "series": [{"name": "Simulated (F test)", "points": sim_pts}],
        "curves": [{"name": "Exact F test", "points": curve_f}, {"name": "LSD for the pair", "points": curve_t}]})
    res.data("rows", rows)
    res.data("need", [need80, need90])
    return res
