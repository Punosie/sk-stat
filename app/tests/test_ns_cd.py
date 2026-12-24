"""NS in the C.D. cells and protected letters of every design, against references computed here from scratch
(statsmodels ANOVA tables, scipy.stats t / F, least squares and brute force over all ranges)."""
import itertools
import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from opstat_engine import compare, designs, longform, multichar, writeup
from opstat_engine.common import CD_NOTE, Cd
from scipy import stats

TOL = 5e-5
near = lambda v, tol=TOL: pytest.approx(v, abs=tol, rel=1e-9)

# a user's trial: plant stand/ha, 4 varieties x 3 spacings x 3 nitrogen levels, 3 replications
V, S, N = [f"V{i}" for i in range(1, 5)], ["S1", "S2", "S3"], ["N1", "N2", "N3"]
STAND = [
    [46336, 47956, 46996], [45830, 48262, 46996], [46336, 48262, 45090], [30895, 29876, 29774], [30256, 25652, 30654],
    [29900, 29800, 27686], [24915, 22747, 21642], [21915, 23778, 22545], [23205, 21778, 24045], [48976, 46631, 44366],
    [44926, 48745, 46217], [47570, 46795, 49292], [29563, 30948, 31256], [29785, 30658, 27774], [29878, 29658, 32568],
    [22012, 24438, 22286], [23101, 24475, 23642], [23512, 24375, 23721], [47329, 49227, 48206], [44478, 48488, 46896],
    [49386, 47774, 46077], [29848, 25217, 31994], [29768, 30506, 26997], [25636, 29823, 30596], [23500, 23388, 24255],
    [23625, 22888, 23453], [23123, 24388, 23555], [48452, 46776, 48510], [47250, 48696, 49600], [46246, 48776, 47110],
    [30663, 25530, 29325], [28098, 31974, 31919], [25636, 30823, 28813], [23955, 23818, 22585], [23245, 24818, 24085],
    [24855, 23987, 23785]]
CODES = [v + s + n for v in V for s in S for n in N]


def tables(res):
    return [s for s in res.sections if s["type"] == "table"]


def notes(res, heading=None):
    return [s["text"] for s in res.sections if s["type"] == "note" and (heading is None or s["heading"] == heading)]


def cd_table(res):
    return next(s for s in tables(res) if "C.D. (5%)" in s["columns"])


# factors are called A, B, D: a column named C would hide patsy's C()
def long(Y, dims, fac="ABD"):
    idx = list(itertools.product(*[range(d) for d in dims]))
    return pd.DataFrame([{**{fac[q]: c[q] for q in range(len(dims))}, "R": k, "y": Y[i][k]}
                         for i, c in enumerate(idx) for k in range(len(Y[0]))])


def aov(df, formula):
    return sm.stats.anova_lm(smf.ols(formula, df).fit())


def f_p(a, eff, err):
    F = a.loc[eff, "mean_sq"] / a.loc[err, "mean_sq"]
    return F, stats.f.sf(F, a.loc[eff, "df"], a.loc[err, "df"])


def reference_ps(kind, Y, dims):
    """{effect: raw p} from statsmodels sequential sums of squares of the balanced data."""
    d = long(Y, dims)
    if kind == "factorial":
        a = aov(d, "y ~ C(R) + " + "*".join(f"C({f})" for f in "ABD"[:len(dims)]))
        err = lambda e: "Residual"
    elif kind == "split":
        a = aov(d, "y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(A):C(B)")
        err = lambda e: "C(R):C(A)" if e == "C(A)" else "Residual"
    elif kind == "strip":
        a = aov(d, "y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(R):C(B) + C(A):C(B)")
        err = lambda e: {"C(A)": "C(R):C(A)", "C(B)": "C(R):C(B)"}.get(e, "Residual")
    else:
        a = aov(d, "y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(A):C(B) + C(R):C(A):C(B) + C(D) + C(A):C(D) + C(B):C(D) "
                   "+ C(A):C(B):C(D)")
        err = lambda e: "C(R):C(A)" if e == "C(A)" else "C(R):C(A):C(B)" if e in ("C(B)", "C(A):C(B)") else "Residual"
    effects = [i for i in a.index if i != "Residual" and "C(R)" not in i]
    return {e.replace("C(", "").replace(")", "").replace(":", " x "): f_p(a, e, err(e))[1] for e in effects}


def gate_of(label):
    """The effect whose F test a row of the SE table (or a comparison heading) belongs to."""
    label = label.split(" — ")[-1]
    for cut in (" (Error", " (weighted", " (LSD", " (combination", " (main", " (sub"):
        label = label.split(cut)[0]
    label = label.replace(" means", "")
    for sep in (" at same level of ", " at same or different ", " at same ", " within each ", " within "):
        if sep in label:
            a, b = label.split(sep)
            b = [w[0] for w in b.replace(" x ", " ").split()]        # "A2" (a level) -> its factor
            return " x ".join(sorted([a, *b]))
    return label


# ---------------------------------------------------------------- the user's data
def test_split_split_of_the_reported_trial():
    res = designs.split_split_plot(STAND, 4, 3, 3, ("Variety", "Spacing", "Nitrogen"), "lsd")
    a = aov(long(STAND, (4, 3, 3)), "y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(A):C(B) + C(R):C(A):C(B) + C(D) + C(A):C(D) + "
                                    "C(B):C(D) + C(A):C(B):C(D)")
    ref = [f_p(a, "C(A)", "C(R):C(A)")[0], f_p(a, "C(B)", "C(R):C(A):C(B)")[0], f_p(a, "C(D)", "Residual")[0]]
    got = {r[0]: r[4] for r in res.raw_rows("ANOVA")}
    F = [got["Main plot factor Variety"], got["Sub plot factor Spacing"], got["Sub-sub plot factor Nitrogen"]]
    assert F == near(ref) and F == near([2.1264, 3425.7764, 0.01236])
    gm = np.mean(STAND)
    cv = [math.sqrt(a.loc[e, "mean_sq"]) / gm * 100 for e in ("C(R):C(A)", "C(R):C(A):C(B)", "Residual")]
    assert res.raw_rows("General")[0][1:] == near(cv) and cv == near([2.8889, 3.8108, 5.3104])
    t = cd_table(res)
    shown = {r[0]: (r[3], r[4]) for r in t["rows"]}
    raw = {r[0]: (r[3], r[4]) for r in t["_raw"]}
    eb, dfb = a.loc["C(R):C(A):C(B)", ["mean_sq", "df"]]
    cd = stats.t.ppf(0.975, dfb) * math.sqrt(2 * eb / 36)
    assert shown.pop("Spacing means")[0] == near(cd) and cd == near(636.4887)
    assert len(shown) == 11 and all(v == ("NS", "NS") for v in shown.values())
    en, dfn = a.loc["Residual", ["mean_sq", "df"]]
    assert raw["Nitrogen means"][0] == near(stats.t.ppf(0.975, dfn) * math.sqrt(2 * en / 36))      # still a number
    assert notes(res).count(CD_NOTE) == 1 and res.sections[res.sections.index(t) + 1]["text"] == CD_NOTE
    letters = {s["heading"]: {r[-1] for r in s["rows"]} for s in tables(res) if "Group" in s["columns"]}
    assert letters.pop("LSD / C.D. — Spacing (Error b)") == {"a", "b", "c"}
    assert all(v == {"—"} for v in letters.values())
    assert len([x for x in notes(res) if "not separated" in x and x != CD_NOTE]) == 1


@pytest.mark.parametrize("fmt", ["{}{}{}", "{} {} {}", "{}x{}x{}", "{}-{}-{}", "{} × {} × {}"])
def test_run_together_codes_give_the_plain_grid(fmt):
    order = np.random.default_rng(1).permutation(36)
    labs = [fmt.format(c[:2], c[2:4], c[4:]) for c in CODES]
    head = "Treatments\tR1\tR2\tR3\n"
    for rows in (range(36), order):
        p = longform.parse(head + "\n".join("\t".join([labs[i], *map(str, STAND[i])]) for i in rows))
        q = longform.split_codes(p, 3, ["Variety", "Spacing", "Nitrogen"])
        assert q.factor_names == ["Variety", "Spacing", "Nitrogen"]
        assert [sorted(l) for l in q.levels] == [V, S, N]
        got = {frozenset(c.split(" × ")): row for c, row in zip(q.combos, q.grid().tolist())}
        assert got == {frozenset((c[:2], c[2:4], c[4:])): list(map(float, r)) for c, r in zip(CODES, STAND)}
    p = longform.parse(head + "\n".join("\t".join([labs[i], *map(str, STAND[i])]) for i in range(36)))
    q = longform.split_codes(p)
    assert q.factor_names == ["V", "S", "N"]
    a = designs.split_split_plot(q.grid().tolist(), 4, 3, 3, ("V", "S", "N"), level_names=q.levels)
    b = designs.split_split_plot(STAND, 4, 3, 3, ("V", "S", "N"))
    assert a.to_dict() == b.to_dict()


def test_codes_that_are_not_factorial_are_left_alone():
    def one(labs, nfac=None):
        return longform.split_codes(longform.parse("Trt\tR1\tR2\n" + "\n".join(f"{x}\t1\t2" for x in labs)), nfac)
    assert one(["T1", "T2", "T3"]) is None                               # one part
    assert one(["V1S1", "V1S2", "V2S1"]) is None                         # not crossed
    assert one(["V1S1", "V1S2", "V2S1", "V2S2"], 3) is None              # not the number of factors asked for
    assert one(["V1S1", "V1S2", "S1V1", "S1V2"]) is None                 # letters change place
    assert one(["P1xP1", "P1xP2", "P2xP1", "P2xP2"]) is None             # diallel crosses, not two factors
    assert one(["Pusa44", "V1S2", "V2S1", "V2S2"]) is None
    assert one(["V1X1", "V1X2", "V2X1", "V2X2"]).factor_names == ["V", "X"]      # X as a factor, not a separator


# ---------------------------------------------------------------- property test over random trials
DIMS = {"factorial": (3, 4), "factorial3": (2, 3, 2), "split": (3, 4), "strip": (3, 4), "splitsplit": (3, 2, 3)}


def simulate(kind, dims, r, rng):
    Y = rng.normal(50, 1, (*dims, r))
    for q in range(len(dims)):                                           # random main effects and interactions
        shape = [d if i == q else 1 for i, d in enumerate((*dims, r))]
        Y = Y + rng.choice([0, 0.4, 1.5]) * rng.normal(0, 1, shape)
    Y = Y + rng.choice([0, 0.8, 2.0]) * rng.normal(0, 1, (*dims, 1))
    if kind != "factorial":
        Y = Y + rng.normal(0, 0.7, (dims[0], *[1] * (len(dims) - 1), r))
    return Y.reshape(-1, r).tolist()


def analyse(kind, Y, dims, method):
    names = tuple("ABD"[:len(dims)])
    if kind == "factorial":
        return designs.factorial(Y, list(dims), list(names), "rbd", method)
    if kind == "split":
        return designs.split_plot(Y, *dims, names, method)
    if kind == "strip":
        return designs.strip_plot(Y, *dims, names, method)
    return designs.split_split_plot(Y, *dims, names, method, simple="all")


@pytest.mark.parametrize("name", DIMS)
def test_letters_and_cd_follow_the_f_test(name):
    kind, dims = name.rstrip("3"), DIMS[name]
    rng = np.random.default_rng(20)
    seen = set()
    for i in range(24):
        Y = simulate(kind, dims, 3, rng)
        method = ("lsd", "dmrt", "tukey")[i % 3]
        res, ps = analyse(kind, Y, dims, method), reference_ps(kind, Y, dims)
        t = cd_table(res)
        for shown, raw in zip(t["rows"], t["_raw"]):
            p = ps[gate_of(raw[0])]
            assert (shown[3] == "NS") == (p >= 0.05) and (shown[4] == "NS") == (p >= 0.01), raw[0]
            assert isinstance(raw[3], float) and raw[3] > 0
            seen.add(p < 0.05)
        for s in tables(res):
            if "Group" not in s["columns"]:
                continue
            p = ps[gate_of(s["heading"])]
            tags = {r[-1] for r in s["rows"]}
            assert (tags == {"—"}) == (p >= 0.05), (s["heading"], p)
            assert ("C.D. =" in s["heading"]) <= (p < 0.05)
        assert notes(res).count(CD_NOTE) == any("NS" in r[3:5] for r in t["rows"])
        assert len([x for x in notes(res) if x.startswith("Not significant in the ANOVA")]) == any(p >= 0.05 for p in ps.values())
    assert seen == {True, False}


def test_method_none_still_marks_ns_without_the_letters_note():
    res = designs.split_split_plot(STAND, 4, 3, 3, method="none")
    assert notes(res).count(CD_NOTE) == 1 and not any(x.startswith("Not significant in") for x in notes(res))


# ---------------------------------------------------------------- "within" letters against the C.D.s
def shares(tags, i, j):
    return bool(set(tags[i]) & set(tags[j]))


@pytest.mark.parametrize("name", ["split", "strip", "splitsplit"])
def test_within_letters_agree_with_brute_force_cd(name):
    dims = DIMS[name]
    rng = np.random.default_rng(7)
    r, checked = 3, 0
    for _ in range(12):
        big = rng.normal(0, 3, (*dims, 1))                               # real interactions, so letters are shown
        Y = (50 + big + rng.normal(0, 1, (*dims, r)) + rng.normal(0, 0.7, (dims[0], *[1] * (len(dims) - 1), r)))
        rows = Y.reshape(-1, r).tolist()
        res, d = analyse(name, rows, dims, "lsd"), long(rows, dims)
        a = aov(d, {"split": "y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(A):C(B)",
                    "strip": "y ~ C(R) + C(A) + C(R):C(A) + C(B) + C(R):C(B) + C(A):C(B)",
                    "splitsplit": "y ~ C(R)+C(A)+C(R):C(A)+C(B)+C(A):C(B)+C(R):C(A):C(B)+C(D)+C(A):C(D)+C(B):C(D)+"
                                  "C(A):C(B):C(D)"}[name])
        ms = lambda t, a=a: (a.loc[t, "mean_sq"], a.loc[t, "df"])
        ea = ms("C(R):C(A)")
        rest = ms("Residual")
        A, B = dims[0], dims[1]
        if name == "split":
            terms = {"B within A": ([(1, rest)], r), "A within B": ([(B - 1, rest), (1, ea)], r * B)}
        elif name == "strip":
            terms = {"B within A": ([(A - 1, rest), (1, ms("C(R):C(B)"))], r * A), "A within B": ([(B - 1, rest), (1, ea)], r * B)}
        else:
            eb, C = ms("C(R):C(A):C(B)"), dims[2]
            terms = {"D within AB": ([(1, rest)], r), "B within AD": ([(C - 1, rest), (1, eb)], r * C),
                     "A within BD": ([(B * (C - 1), rest), (B - 1, eb), (1, ea)], r * B * C),
                     "A within B": ([(B - 1, eb), (1, ea)], r * B * C), "A within D": ([(C - 1, rest), (1, ea)], r * B * C),
                     "B within D": ([(C - 1, rest), (1, eb)], r * A * C), "B within A": ([(1, eb)], r * C),
                     "D within A": ([(1, rest)], r * B), "D within B": ([(1, rest)], r * A)}
        for s in tables(res):
            if " within " not in s["heading"] or "Group" not in s["columns"] or {x[-1] for x in s["rows"]} == {"—"}:
                continue
            title = s["heading"].split(" — ")[1].split(" (")[0].replace("each ", "").replace(" x ", "")
            lev, outer = title.split(" within ")
            tw, div = terms[f"{lev} within {''.join(ch for ch in outer if ch.isalpha())}"]
            tot = sum(w * e for w, (e, _) in tw)
            tcrit = sum(w * e * stats.t.ppf(0.975, df) for w, (e, df) in tw) / tot
            cd = tcrit * math.sqrt(2 * tot / div)
            if "C.D. = " in s["heading"]:
                assert f"C.D. = {cd:.4f}" in s["heading"]
            groups = {}
            for x in s["_raw"]:
                groups.setdefault(x[0] if len(x) == 4 else outer, []).append(x[-3:])
            for cell, members in groups.items():
                at = {w[0]: int(w[1:]) - 1 for w in cell.split()}
                for x in members:                                        # the mean of that cell from the raw plots
                    keys = {**at, lev: int(x[0][1:]) - 1}
                    sel = d
                    for f, v in keys.items():
                        sel = sel[sel[f] == v]
                    assert x[1] == near(sel.y.mean())
                for x, y in itertools.combinations(members, 2):
                    assert bool(set(x[2]) & set(y[2])) == (abs(x[1] - y[1]) < cd), (s["heading"], cell)
                    checked += 1
    assert checked > 100


# ---------------------------------------------------------------- letter groups
def brute_letters_ok(means, crit, tags):
    """Two means differ exactly when every range that contains both is significant."""
    o = sorted(range(len(means)), key=lambda i: -means[i])
    k = len(o)
    for x in range(k):
        for y in range(x + 1, k):
            differ = all(means[o[a]] - means[o[b]] >= crit(b - a + 1) for a in range(x + 1) for b in range(y, k))
            assert shares(tags, o[x], o[y]) != differ, (means, tags)


def test_duncan_example_that_stopped_at_the_first_gap():
    means = [3.14, -1.93, -1.99, -2.13, -2.88]
    crit = compare.critical_values("dmrt", 5, 8, 12, 3)
    q = lambda p: stats.studentized_range.ppf(0.95 ** (p - 1), p, 12) * math.sqrt(8 / 3)
    assert [crit(p) for p in range(2, 6)] == near([q(p) for p in range(2, 6)])
    assert means[0] - means[2] < q(3)                                      # inside its range, so not different
    tags = compare.letter_groups(means, crit)
    assert shares(tags, 0, 2) and shares(tags, 0, 1)
    brute_letters_ok(means, q, tags)


@pytest.mark.parametrize("method", ["lsd", "dmrt", "tukey"])
def test_letter_groups_against_brute_force(method):
    rng = np.random.default_rng(3)
    for _ in range(400):
        k = int(rng.integers(2, 9))
        means = list(rng.normal(0, rng.choice([1, 2.5, 5]), k).round(2))
        df, r = int(rng.choice([6, 12, 30])), 3
        crit = compare.critical_values(method, k, 8, df, r)
        brute_letters_ok(means, crit, compare.letter_groups(means, crit))


# ---------------------------------------------------------------- one-factor designs, pooled, augmented
def test_one_factor_designs_show_ns():
    rng = np.random.default_rng(11)
    square = [["ABCDE"[(i + j) % 5] for j in range(5)] for i in range(5)]
    hit = {True: 0, False: 0}
    for i in range(16):
        eff = rng.normal(0, 1, 5) * (0 if i % 2 else 3)
        Y = 20 + eff[:, None] + rng.normal(0, 1, (5, 4))
        d = pd.DataFrame([(a, b, Y[a, b]) for a in range(5) for b in range(4)], columns=["T", "R", "y"])
        cases = [(designs.rbd(Y.tolist()), aov(d, "y ~ C(R) + C(T)").loc["C(T)", "PR(>F)"]),
                 (designs.crd(Y.tolist()), aov(d, "y ~ C(T)").loc["C(T)", "PR(>F)"])]
        d2 = d.iloc[1:]
        cases.append((designs.crd([Y[0, 1:].tolist(), *Y[1:].tolist()]), aov(d2, "y ~ C(T)").loc["C(T)", "PR(>F)"]))
        Ym = Y.copy()
        Ym[0, 0] = np.nan
        cases.append((designs.missing_rbd(Ym), aov(d2, "y ~ C(R) + C(T)").loc["C(T)", "PR(>F)"]))
        L = np.array([[20 + eff["ABCDE".index(square[a][b])] + rng.normal() for b in range(5)] for a in range(5)])
        dl = pd.DataFrame([(a, b, square[a][b], L[a, b]) for a in range(5) for b in range(5)], columns=["r", "c", "T", "y"])
        cases.append((designs.latin_square(L.tolist(), square), aov(dl, "y ~ C(r)+C(c)+C(T)").loc["C(T)", "PR(>F)"]))
        Lm = L.copy()
        Lm[1, 2] = np.nan
        dm = dl[~((dl.r == 1) & (dl.c == 2))]
        cases.append((designs.missing_latin(Lm, square), aov(dm, "y ~ C(r)+C(c)+C(T)").loc["C(T)", "PR(>F)"]))
        for res, p in cases:
            t = cd_table(res)
            c5, c1 = t["columns"].index("C.D. (5%)"), t["columns"].index("C.D. (1%)")
            assert {r[c5] == "NS" for r in t["rows"]} == {bool(p >= 0.05)}, res.title
            assert {r[c1] == "NS" for r in t["rows"]} == {bool(p >= 0.01)}, res.title
            assert notes(res).count(CD_NOTE) == int(p >= 0.01)
            hit[bool(p < 0.05)] += 1
    assert min(hit.values()) > 10


def test_pooled_cds_have_their_own_gates():
    rng = np.random.default_rng(5)
    seen = set()
    for i in range(12):
        t_eff = rng.normal(0, 1, 5) * (i % 3)
        te = rng.normal(0, 1, (3, 5)) * (i % 2)
        E = 20 + t_eff[None, :, None] + te[:, :, None] + rng.normal(0, 1, (3, 5, 3))
        d = pd.DataFrame([(e, t, r, E[e, t, r]) for e in range(3) for t in range(5) for r in range(3)], columns=list("ETR") + ["y"])
        a = aov(d, "y ~ C(E) + C(E):C(R) + C(T) + C(T):C(E)")
        te_row = next(x for x in a.index if "C(T)" in x and "C(E)" in x)
        p_t, p_te = f_p(a, "C(T)", te_row)[1], f_p(a, te_row, "Residual")[1]
        rows = cd_table(designs.pooled_rbd(E.tolist()))["rows"]
        assert [rows[0][3] == "NS", rows[1][3] == "NS"] == [p_t >= 0.05, p_te >= 0.05]
        seen |= {(p_t < 0.05, p_te < 0.05)}
    assert len(seen) >= 3


def augmented(seed, b=4, c=3, n=9, spread=0.0):
    rng = np.random.default_rng(seed)
    recs = [(f"B{j + 1}", f"C{i + 1}", 30 + spread * i + rng.normal()) for j in range(b) for i in range(c)]
    return recs + [(f"B{j % b + 1}", f"N{j + 1}", 30 + spread * rng.normal() + rng.normal()) for j in range(n)]


def test_augmented_se_is_the_least_squares_standard_error():
    """SE(d) of all four comparisons from the covariance matrix of an OLS fit; test against check is
    sqrt(MSE (1 + 1/b + 1/c - 1/(bc))), not + 1/(bc)."""
    for seed, spread in ((1, 0.0), (2, 4.0)):
        recs = augmented(seed, spread=spread)
        d = pd.DataFrame(recs, columns=["blk", "ent", "y"])
        fit = smf.ols("y ~ C(blk) + C(ent) - 1", d).fit()

        def sed(e1, e2, fit=fit):
            v = pd.Series(0.0, index=fit.params.index)
            for e, s in ((e1, 1), (e2, -1)):
                if f"C(ent)[T.{e}]" in v:
                    v[f"C(ent)[T.{e}]"] += s
            return math.sqrt(v @ fit.cov_params() @ v)
        res = designs.augmented_rbd(recs)
        ref = [sed("C1", "C2"), sed("N1", "N5"), sed("N1", "N2"), sed("N3", "C2")]
        assert res.raw("se") == near(ref, 1e-9)
        assert ref[3] ** 2 / fit.mse_resid == near(1 + 1 / 4 + 1 / 3 - 1 / 12, 1e-9)
        a = sm.stats.anova_lm(smf.ols("y ~ C(blk) + C(ent)", d).fit())
        p_ent = a.loc["C(ent)", "PR(>F)"]
        chk = d[d.ent.str.startswith("C")]
        p_chk = aov(chk, "y ~ C(blk) + C(ent)").loc["C(ent)", "PR(>F)"]
        rows = cd_table(res)["rows"]
        assert [r[2] == "NS" for r in rows] == [p_chk >= 0.05] + [p_ent >= 0.05] * 3
        assert not any("Federer" in x and "SE(d)" in x for x in notes(res))


# ---------------------------------------------------------------- degenerate data
def test_zero_error_in_any_stratum_is_explained():
    rng = np.random.default_rng(0)
    rep, a_eff = np.array([0.0, 1.3, 2.1]), np.array([0.0, 2.7, 5.1])
    same_main = [[10 + a_eff[i] + rep[k] + x for k, x in enumerate(e)] for i in range(3)
                 for e in (lambda z: (z, -z))(rng.normal(0, 1, 3))]                    # sub-plot errors cancel in Error (a)
    additive = [[10 + a_eff[i] + 0.7 * j + rep[k] for k in range(3)] for i in range(3) for j in range(2)]
    for Y in (same_main, additive):
        with pytest.raises(ValueError, match=r"Error \(a\).* is zero"):
            designs.split_plot(Y, 3, 2)
        with pytest.raises(ValueError, match=r"Error \([abc]\).* is zero"):
            designs.strip_plot(Y, 3, 2)
    with pytest.raises(ValueError, match=r"Error \(a\).* is zero"):
        designs.split_split_plot([[10 + a_eff[i // 4] + rep[k] + (i % 4) for k in range(3)] for i in range(12)], 3, 2, 2)
    with pytest.raises(ValueError, match="environment E1 is zero"):
        designs.pooled_rbd([[[1 + i + k for k in range(3)] for i in range(3)], rng.normal(5, 1, (3, 3)).tolist()])
    one = rng.normal(5, 1, (4, 3)).tolist()
    with pytest.raises(ValueError, match="same amount in every environment"):
        designs.pooled_rbd([one, one])


CONSTANT = [
    lambda Y: designs.crd(Y), lambda Y: designs.rbd(Y), lambda Y: designs.factorial(Y, [3, 4]),
    lambda Y: designs.split_plot(Y, 3, 4), lambda Y: designs.strip_plot(Y, 3, 4), lambda Y: designs.split_split_plot(Y, 3, 2, 2),
    lambda Y: designs.pooled_rbd([Y, Y])]


@pytest.mark.parametrize("run", CONSTANT)
@pytest.mark.parametrize("value", [50000.1, 0.1, 1234567.89, 3e-5])
def test_constant_data_give_the_plain_message(run, value):
    with pytest.raises(ValueError, match="is zero"):
        run([[value] * 3 for _ in range(12)])


@pytest.mark.parametrize("run", CONSTANT[1:])
def test_one_replication_gives_a_plain_message(run):
    Y = [[float(v)] for v in np.random.default_rng(0).normal(10, 1, 12)]
    with pytest.raises(ValueError, match="two or more replications|at least 2 replications"):
        run(Y)


def test_very_small_units_are_analysed():
    rng = np.random.default_rng(9)
    Y = (3 + np.arange(4)[:, None] * 0.8 + rng.normal(0, 0.4, (4, 3))).round(3)
    for scale in (1e-5, 1e-8):
        small = (Y * scale).tolist()
        for f in (designs.rbd, designs.crd):
            a, b = f(small), f(Y.tolist())
            assert [r[4] for r in a.raw_rows("ANOVA")][:1] == near([r[4] for r in b.raw_rows("ANOVA")][:1], 1e-6)
            assert [r[-1] for r in a.raw_rows("Mean comparison")] == [r[-1] for r in b.raw_rows("Mean comparison")]
        d = long((Y * scale).tolist(), (4,), "A")
        assert designs.rbd(small).raw_rows("ANOVA")[1][4] == near(aov(d, "y ~ C(R) + C(A)").loc["C(A)", "F"], 1e-6)
        Ym = np.array(small)
        Ym[2, 1] = np.nan
        ref = Y.copy()
        ref[2, 1] = np.nan
        assert designs.missing_rbd(Ym).raw("estimates")[0] / scale == near(designs.missing_rbd(ref).raw("estimates")[0], 1e-6)


def test_latin_square_must_be_latin():
    Y = np.random.default_rng(2).normal(10, 1, (4, 4)).tolist()
    bad = [list("ABCD"), list("BADC"), list("CDAB"), list("DCAB")]              # A twice in column 3
    for f in (lambda: designs.latin_square(Y, bad), lambda: designs.missing_latin([[np.nan, *Y[0][1:]], *Y[1:]], bad)):
        with pytest.raises(ValueError, match="exactly once in every row and every column.*'A' occurs more than once in column 3"):
            f()


# ---------------------------------------------------------------- many characters and the write-up
def test_multichar_summary_shows_ns_once():
    rng = np.random.default_rng(4)
    big, flat = rng.normal(10, 1, (4, 3)) + 8 * np.arange(4)[:, None], rng.normal(10, 1, (4, 3))
    text = "Trt\tRep\tBig\tFlat\n" + "\n".join(f"T{i + 1}\t{k + 1}\t{big[i, k]:.3f}\t{flat[i, k]:.3f}" for i in range(4) for k in range(3))
    res = multichar.multi_character(text, 4, 3, 2, "rbd")
    t = cd_table(res)
    assert t["rows"][0][2] != "NS" and t["rows"][1][2] == "NS"
    assert notes(res).count(CD_NOTE) == 1
    w = writeup.build(res)["text"]
    assert "critical difference at 5% was NS" not in w and f"critical difference at 5% was {t['rows'][0][2]}" in w


def test_writeup_quotes_the_cd_of_the_right_factor():
    rng = np.random.default_rng(8)
    Y = (rng.normal(0, 1, (12, 3)) + np.repeat([0, 8, 16], 4)[:, None] + np.tile([0, 5, 10, 15], 3)[:, None] + 40).tolist()
    for names in (("Nitrogen source", "Nitrogen"), ("N", "N dose")):
        for res in (designs.factorial(Y, [3, 4], list(names)), designs.split_plot(Y, 3, 4, names), designs.strip_plot(Y, 3, 4, names)):
            cds = [r[3] for r in cd_table(res)["rows"][:2]]
            assert cds[0] != cds[1] and "NS" not in cds
            text = writeup.build(res)["blocks"][0]["paragraphs"][0]
            first, second = text.split(f"Levels of {names[1]} differed")
            assert f"critical difference at 5% was {cds[0]}." in first
            assert f"critical difference at 5% was {cds[1]}." in second


def test_writeup_keeps_the_citation_when_every_cd_is_ns():
    Y = np.random.default_rng(12).normal(10, 1, (4, 3)).tolist()
    res = designs.rbd(Y)
    assert cd_table(res)["rows"][0][3] == "NS"
    for form in (res, res.to_dict()):
        w = writeup.build(form)["text"]
        assert "Panse, V. G." in w and "critical difference at 5% was" not in w and "critical difference (C.D.)" in w


def test_cd_is_numeric_and_ns_only_at_its_level():
    assert Cd(2.5, 0.03, 0.05) + 1 == 3.5 and not Cd(2.5, 0.03, 0.05).ns and Cd(2.5, 0.03, 0.01).ns
