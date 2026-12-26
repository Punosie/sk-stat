"""Alpha lattice analysis and layout, against published R output (lme4, agricolae) and statsmodels (OLS, MixedLM REML).

john.alpha: John & Williams (1995), p. 146, from agridat. Published results for it:
- https://schmidtpaul.github.io/DSFAIR/alpha_JohnWilliams1995.html (lme4 variance components to 8 decimals, mean SE(d))
- https://raw.githubusercontent.com/kwstat/agridat/main/man/john.alpha.Rd (genotype coefficients of lm and lmer)
Balanced 3 x 3 lattice with PBIB.test output: section 4.12 of
https://cran.r-project.org/web/packages/agricolae/vignettes/tutorial.pdf"""
import itertools
import warnings

import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf
from helpers import load, table
from modules import BY_ID
from opstat_engine import lattice, planning
from statsmodels.stats.anova import anova_lm

TOL = 5e-5


def john():
    d = load("john.alpha")
    return list(zip(d.rep, d.block, d.gen, d["yield"].astype(float)))


def tutorial():
    trt = [1, 8, 5, 5, 2, 9, 2, 7, 3, 6, 4, 9, 4, 6, 9, 8, 7, 6, 1, 5, 8, 3, 2, 7, 3, 7, 2, 1, 3, 4, 6, 4, 9, 5, 8, 1]
    y = [48.76, 10.83, 12.54, 11.07, 22, 47.43, 27.67, 30, 13.78, 37, 42.37, 39, 14.46, 30.69, 42.01, 22, 42.8, 28.28, 50, 24,
         24, 15.42, 30, 23.8, 19.68, 31, 23, 41, 12.9, 49.95, 25, 45.57, 30, 20, 18, 43.81]
    rep = [i for i in (1, 2, 3, 4) for _ in range(3)] * 3
    return [(str(a), str(b), str(c), v) for a, b, c, v in zip(rep, list(range(1, 13)) * 3, trt, y)]


def simulated(seed=3, t=20, k=5, r=3, block_sd=1.5, spread=2.0, uneven=False):
    rng = np.random.default_rng(seed)
    g, out = rng.normal(0, spread, t), []
    for i, rep in enumerate(lattice.alpha_design(t, k, r, rng)):
        if uneven:                                      # move one plot of the first block to the second
            rep[1].append(rep[0].pop())
        for j, block in enumerate(rep):
            b = rng.normal(0, block_sd)
            out += [(f"R{i + 1}", f"B{j + 1}", f"G{v + 1:02d}", 40 + g[v] + b + rng.normal()) for v in block]
    return out


def frame(records):
    d = pd.DataFrame(records, columns=["rep", "blk", "gen", "y"])
    d["rb"] = d.rep + ":" + d.blk
    return d


def reml(d):
    d = d.assign(y=d.y - d.y.mean())
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = smf.mixedlm("y ~ 0 + C(gen) + C(rep, Sum)", d, groups="rb").fit(
            reml=True, method=["nm", "bfgs"], maxiter=5000, xtol=1e-12, ftol=1e-14, gtol=1e-10)
    return fit


def gls(d, s2b, s2e):
    """Estimates and covariance of ~ 0 + gen + rep (replications sum to zero) with full matrices for given variances.
    MixedLM's own cov_params inverts the joint Hessian of fixed effects and variances, which is not the (X'V⁻¹X)⁻¹ that
    lme4, nlme and asreml report, so only its variances and estimates are used."""
    rep = pd.get_dummies(d.rep).to_numpy(float)
    X = np.column_stack([pd.get_dummies(d.gen).to_numpy(float), rep[:, :-1] - rep[:, -1:]])
    Z = pd.get_dummies(d.rb).to_numpy(float)
    W = np.linalg.inv(s2b * Z @ Z.T + s2e * np.eye(len(d)))
    C = np.linalg.inv(X.T @ W @ X)
    return C @ X.T @ W @ d.y.to_numpy(), C


def pair_se(V, t):
    v = np.diag(V)[:t]
    return np.sqrt(v[:, None] + v[None, :] - 2 * V[:t, :t])[np.triu_indices(t, 1)]


DATA = {"john": john, "simulated": simulated, "uneven blocks": lambda: simulated(8, uneven=True),
        "two replications": lambda: simulated(5, 24, 4, 2)}


# ---------------------------------------------------------------- published output
def test_john_williams_published_variance_components():
    m = lattice.fit(john())
    assert m["s2b"] == pytest.approx(0.06194388, abs=1e-8)
    assert m["s2e"] == pytest.approx(0.08522511, abs=1e-8)
    assert m["sed_intra_mean"] == pytest.approx(0.277, abs=5e-4)         # lm, blocks fixed; printed with 3 decimals
    # average variance of a difference of two adjusted means (asreml, blocks random): .07010875 in agridat's john.alpha.Rd
    assert (m["sed"][np.triu_indices(24, 1)] ** 2).mean() == pytest.approx(0.07010875, abs=1e-7)


def test_john_williams_published_genotype_effects():
    """Coefficients of ~ 0 + gen + rep hold for replication 1, so differences from the first genotype are compared."""
    ib = np.array([5.268742, 4.665389, 3.803790, 4.728175, 5.225708, 4.618234])
    mixed = np.array([5.146433, 4.517265, 3.537934, 4.528828, 5.075944, 4.575394])
    m = lattice.fit(john())
    assert m["genos"][:6] == ["G01", "G02", "G03", "G04", "G05", "G06"]
    assert m["intra"][:6] - m["intra"][0] == pytest.approx(ib - ib[0], abs=2e-6)
    assert m["adjusted"][:6] - m["adjusted"][0] == pytest.approx(mixed - mixed[0], abs=2e-6)


def test_agricolae_tutorial_lattice():
    """Printed: sqr 133 44 0.69 0.57361; trt.unadj 3749 469 7.24 0.00042; block/sqr 368 46 0.71 0.67917; Residual 1036 65."""
    rows = lattice.alpha_lattice(tutorial()).raw_rows("blocks adjusted for genotypes")
    printed = [(3, 133, 44, 0.69, 0.57361), (8, 3749, 469, 7.24, 0.00042), (8, 368, 46, 0.71, 0.67917)]
    for row, (df, ss, ms, f, p) in zip(rows, printed):
        assert row[1] == df and round(row[2]) == ss and round(row[3]) == ms
        assert round(row[4], 2) == f and round(row[5], 5) == p
    assert rows[3][1] == 16 and round(rows[3][2]) == 1036 and round(rows[3][3]) == 65


# ---------------------------------------------------------------- statsmodels
@pytest.mark.parametrize("name", [*DATA, "tutorial"])
def test_intra_block_matches_ols(name):
    rec = tutorial() if name == "tutorial" else DATA[name]()
    m, d = lattice.fit(rec), frame(rec)
    t = len(m["genos"])
    full = smf.ols("y ~ C(rb) + C(gen)", d).fit()
    a = anova_lm(full, typ=2)
    ssr = {rhs: smf.ols(f"y ~ {rhs}", d).fit().ssr for rhs in ("1", "C(rep)", "C(rb)", "C(rep) + C(gen)")}
    assert m["ss"]["trt_adj"] == pytest.approx(a.loc["C(gen)", "sum_sq"], abs=TOL)
    assert m["ss"]["blk_adj"] == pytest.approx(ssr["C(rep) + C(gen)"] - full.ssr, abs=TOL)
    assert m["ss"]["rep"] == pytest.approx(ssr["1"] - ssr["C(rep)"], abs=TOL)
    assert m["ss"]["blk_unadj"] == pytest.approx(ssr["C(rep)"] - ssr["C(rb)"], abs=TOL)
    assert m["ss"]["trt_unadj"] == pytest.approx(ssr["C(rep)"] - ssr["C(rep) + C(gen)"], abs=TOL)
    assert m["mse"] == pytest.approx(full.mse_resid, abs=TOL) and m["df"]["error"] == full.df_resid
    row = next(r for r in lattice.alpha_lattice(rec).raw_rows("(blocks fixed)") if r[0].startswith("Genotypes"))
    assert row[4] == pytest.approx(a.loc["C(gen)", "F"], abs=TOL) and row[5] == pytest.approx(a.loc["C(gen)", "PR(>F)"], abs=TOL)
    # differences from the first genotype and their standard errors
    names = [f"C(gen)[T.{g}]" for g in m["genos"][1:]]
    assert m["intra"][1:] - m["intra"][0] == pytest.approx(full.params[names].to_numpy(), abs=TOL)
    assert m["sed_intra"][0, 1:] == pytest.approx(full.bse[names].to_numpy(), abs=TOL)
    assert len(names) == t - 1


@pytest.mark.parametrize("name", DATA)
def test_reml_matches_statsmodels(name):
    rec = DATA[name]()
    m, fit = lattice.fit(rec), reml(frame(rec))
    t, mean = len(m["genos"]), np.mean([r[3] for r in rec])
    assert m["s2b"] > 0
    assert m["s2e"] == pytest.approx(fit.scale, abs=TOL)
    assert m["s2b"] == pytest.approx(float(fit.cov_re.iloc[0, 0]), abs=TOL)
    assert m["adjusted"] == pytest.approx(fit.fe_params.to_numpy()[:t] + mean, abs=TOL)
    b, V = gls(frame(rec), float(fit.cov_re.iloc[0, 0]), fit.scale)
    assert m["adjusted"] == pytest.approx(b[:t], abs=TOL)
    assert m["se"] == pytest.approx(np.sqrt(np.diag(V)[:t]), abs=TOL)
    se = pair_se(V, t)
    assert m["sed"][np.triu_indices(t, 1)] == pytest.approx(se, abs=TOL)
    assert (m["sed_mean"], m["sed_min"], m["sed_max"]) == pytest.approx((se.mean(), se.min(), se.max()), abs=TOL)
    L = np.eye(t)[1:] - np.eye(t)[0]
    wald = (L @ b[:t]) @ np.linalg.inv(L @ V[:t, :t] @ L.T) @ (L @ b[:t]) / (t - 1)
    assert m["f_reml"] == pytest.approx(wald, rel=TOL)
    rbd = smf.ols("y ~ C(rep) + C(gen)", frame(rec)).fit().mse_resid
    r = len(m["reps"])
    assert m["re"] == pytest.approx(100 * rbd / (r / 2 * (se ** 2).mean()), rel=TOL)


def test_reml_estimate_is_the_maximum_of_the_restricted_likelihood():
    """The likelihood written out with full matrices, independently of the engine's eigenvalue form."""
    rec = john()
    m, d = lattice.fit(rec), frame(rec)
    X = np.column_stack([pd.get_dummies(d.gen).to_numpy(float), pd.get_dummies(d.rep).to_numpy(float)[:, 1:]])
    Z, y = pd.get_dummies(d.rb).to_numpy(float), d.y.to_numpy()

    def loglik(b, e):
        V = b * Z @ Z.T + e * np.eye(len(y))
        W = np.linalg.inv(V)
        A = X.T @ W @ X
        res = y - X @ np.linalg.solve(A, X.T @ W @ y)
        return -0.5 * (np.linalg.slogdet(V)[1] + np.linalg.slogdet(A)[1] + res @ W @ res)
    top = loglik(m["s2b"], m["s2e"])
    for fb, fe in itertools.product((0.99, 1, 1.01), repeat=2):
        assert top >= loglik(m["s2b"] * fb, m["s2e"] * fe)


# ---------------------------------------------------------------- behaviour
def test_zero_block_variance_gives_the_rbd():
    rec = tutorial()
    m, d = lattice.fit(rec), frame(rec)
    rbd = smf.ols("y ~ C(rep) + C(gen)", d).fit()
    assert m["s2b"] == 0 and m["s2e"] == pytest.approx(rbd.mse_resid, abs=TOL)
    assert m["adjusted"] == pytest.approx(d.groupby("gen").y.mean().to_numpy(), abs=TOL)
    assert m["sed_mean"] == pytest.approx(np.sqrt(2 * rbd.mse_resid / 4), abs=TOL) and m["re"] == pytest.approx(100, abs=TOL)
    assert m["f_reml"] == pytest.approx(anova_lm(rbd, typ=2).loc["C(gen)", "F"], abs=TOL)
    notes = [s["heading"] for s in lattice.alpha_lattice(rec).sections if s["type"] == "note"]
    assert "Zero block variance" in notes


@pytest.mark.parametrize("make", [john, tutorial])
def test_adding_a_million_changes_nothing(make):
    rec = make()
    a, b = lattice.fit(rec), lattice.fit([(*r[:3], r[3] + 1e6) for r in rec])
    for key in ("s2b", "s2e", "mse", "f_reml", "p_reml", "sed_mean", "re"):
        assert b[key] == pytest.approx(a[key], abs=TOL), key
    assert list(b["ss"].values()) == pytest.approx(list(a["ss"].values()), abs=TOL)
    assert b["adjusted"] - 1e6 == pytest.approx(a["adjusted"], abs=TOL)


def test_cd_and_letters_follow_the_f_test():
    rec = john()
    res, m = lattice.alpha_lattice(rec), lattice.fit(rec)
    row = res.raw_rows("SE(d) and C.D.")[0]
    from scipy import stats
    assert row[2] == pytest.approx(stats.t.ppf(0.975, 31) * m["sed_mean"], abs=TOL) and not row[2].ns
    tags = {r[0]: set(r[2]) for r in res.raw_rows("Mean comparison")}
    t95 = stats.t.ppf(0.975, 31)
    for i, j in itertools.combinations(range(24), 2):
        differ = abs(m["adjusted"][i] - m["adjusted"][j]) >= t95 * m["sed"][i, j]
        assert differ == (not tags[m["genos"][i]] & tags[m["genos"][j]])
    q = lattice.alpha_lattice(rec, "tukey").raw_rows("Tukey")
    hsd = stats.studentized_range.ppf(0.95, 24, 31) / np.sqrt(2)
    tags = {r[0]: set(r[2]) for r in q}
    for i, j in itertools.combinations(range(24), 2):
        differ = abs(m["adjusted"][i] - m["adjusted"][j]) >= hsd * m["sed"][i, j]
        assert differ == (not tags[m["genos"][i]] & tags[m["genos"][j]])
    flat = lattice.alpha_lattice(simulated(2, spread=0.0))
    assert flat.raw("p_reml") > 0.05
    shown = next(s for s in flat.to_dict()["sections"] if s["type"] == "table" and s["heading"].startswith("SE(d)"))
    assert all(r[2] == "NS" and r[3] == "NS" for r in shown["rows"])
    assert {r[2] for r in flat.raw_rows("Mean comparison")} == {"—"}


def test_many_genotypes_are_fast_enough_and_lettered():
    res = lattice.alpha_lattice(simulated(4, 100, 10, 3))
    assert all(r[2] for r in res.raw_rows("Mean comparison"))


@pytest.mark.parametrize("change,message", [
    (lambda r: [x for x in r if x[0] == "R1"], "only one replication"),
    (lambda r: r[1:], "missing from replication R1"),
    (lambda r: r + r[:1], "entered 2 times"),
    (lambda r: [(a, "B1", c, d) for a, _, c, d in r], "ordinary randomized block design"),
])
def test_unusable_layouts_are_explained(change, message):
    with pytest.raises(ValueError, match=message):
        lattice.fit(change(john()))


def test_disconnected_design_and_no_error_df():
    same = [(r, b, g, v) for r, v in (("1", 1.0), ("2", 2.5)) for b, gs in (("1", "AB"), ("2", "CD")) for g in gs]
    with pytest.raises(ValueError, match="disconnected"):
        lattice.fit(same)
    saturated = [("1", "1", "A", 1.0), ("1", "1", "B", 2.0), ("1", "2", "C", 4.0),
                 ("2", "1", "A", 3.0), ("2", "2", "B", 2.0), ("2", "2", "C", 5.0)]
    with pytest.raises(ValueError, match="no degrees of freedom"):
        lattice.fit(saturated)
    with pytest.raises(ValueError, match="agree perfectly"):
        lattice.fit([(*r[:3], 5.0) for r in john()])


def test_reading_the_sheet():
    d = load("john.alpha")
    base = lattice.fit(john())["f_reml"]
    for cols, head in ((["rep", "block", "gen", "yield"], ["Rep", "Block", "Entry", "Yield"]),
                       (["plot", "gen", "block", "rep", "yield"], ["Plot No.", "Genotype", "Inc. block", "Replicate", "Yield"])):
        text = "\n".join(["\t".join(head)] + ["\t".join(map(str, r)) for r in d[cols].itertuples(index=False)])
        names, sets, _ = lattice.read_plots(text)
        assert names == ["Yield"] and lattice.fit(sets[0])["f_reml"] == pytest.approx(base, abs=1e-9)
    plain = "\n".join(f"{r},{b},{g},{v}" for r, b, g, v in john())
    assert lattice.fit(lattice.read_plots(plain)[1][0])["f_reml"] == pytest.approx(base, abs=1e-9)
    # labels written once per group
    seen, lines = set(), ["Rep\tBlock\tGenotype\tYield"]
    for r, b, g, v in john():
        lines.append("\t".join(["" if r in seen else r, "" if (r, b) in seen else b, g, str(v)]))
        seen |= {r, (r, b)}
    assert lattice.fit(lattice.read_plots("\n".join(lines))[1][0])["f_reml"] == pytest.approx(base, abs=1e-9)
    with pytest.raises(ValueError, match="no value for G05"):
        lattice.read_plots("Rep\tBlock\tGenotype\tYield\nR1\tB1\tG04\t4\nR1\tB1\tG05\t*")
    with pytest.raises(ValueError, match="No column heading was found for Genotype"):
        lattice.read_plots("Block\tRep\tX\tYield\n1\t1\tA\t4")


# ---------------------------------------------------------------- field layout
CASES = [(24, 4, 3), (30, 3, 2), (30, 5, 3), (16, 4, 5), (25, 5, 6), (36, 6, 3), (12, 4, 3), (12, 6, 3), (8, 4, 2), (8, 2, 2),
         (6, 2, 5), (9, 3, 4), (48, 12, 3), (60, 5, 4), (72, 8, 3), (100, 10, 3), (64, 8, 9)]


@pytest.mark.parametrize("t,k,r", CASES)
@pytest.mark.parametrize("seed", [1, 2])
def test_no_pair_meets_more_often_than_the_design_needs(t, k, r, seed):
    names = [f"V{i + 1}" for i in range(t)]
    res = planning.field_layout("alpha", names, r, seed, block_size=k)
    d = pd.DataFrame(res.raw("book"), columns=res.raw("head"))
    assert d.Plot.is_unique and len(d) == t * r
    assert all(sorted(x.Treatment) == sorted(names) for _, x in d.groupby("Replication"))       # resolvable
    assert (d.groupby("Block").size() == k).all() and (d.groupby("Block").Replication.nunique() == 1).all()
    met = {}
    for _, x in d.groupby("Block"):
        for pair in itertools.combinations(sorted(x.Treatment), 2):
            met[pair] = met.get(pair, 0) + 1
    # with s blocks per replication: once is enough when k <= s and a treatment has enough possible block mates
    s = t // k
    need = next(m for m in range(1, r + 1) if m == r or (t <= s ** (m + 1) and r * (k - 1) <= m * (t - 1)))
    assert max(met.values()) == need
    assert res.raw_rows("Alpha lattice")[0][2:4] == [need, sum(v == need for v in met.values())]
    # connected, so the trial can be analysed
    rng = np.random.default_rng(seed)
    if r * t - r * s - t + 1 > 0:
        lattice.fit([(str(a), str(b), g, rng.normal()) for a, b, g in zip(d.Replication, d.Block, d.Treatment)])


def test_efficiency_factor_is_the_average_pairwise_variance_ratio():
    rng = np.random.default_rng(1)
    assert lattice.efficiency_factor(lattice.alpha_design(9, 3, 4, rng), 9) == pytest.approx(0.75, abs=1e-12)  # agricolae: 0.75
    design = lattice.alpha_design(24, 4, 3, rng)
    X = np.zeros((72, 24 + 18))
    for i, (g, b) in enumerate((g, b) for b, block in enumerate(x for rep in design for x in rep) for g in block):
        X[i, [g, 24 + b]] = 1
    P = np.linalg.pinv(X.T @ X, rcond=1e-10, hermitian=True)
    assert lattice.efficiency_factor(design, 24) == pytest.approx((2 / 3) / (pair_se(P, 24) ** 2).mean(), abs=1e-9)


def test_layout_is_reproducible_and_explains_bad_sizes():
    names = [f"V{i}" for i in range(24)]
    a, b = (planning.field_layout("alpha", names, 3, 7, block_size=4).raw("book") for _ in range(2))
    assert a == b
    with pytest.raises(ValueError, match="Block sizes that fit 24 treatments: 2, 3, 4, 6, 8, 12"):
        planning.field_layout("alpha", names, 3, 7, block_size=5)
    with pytest.raises(ValueError, match="No block size fits 23"):
        planning.field_layout("alpha", names[:23], 3, 7, block_size=4)
    with pytest.raises(ValueError, match="needs the block size"):
        planning.field_layout("alpha", names, 3, 7)


# ---------------------------------------------------------------- API
def test_api_example_and_two_characters(client):
    f = {x["name"]: str(x.get("default", "")) for x in BY_ID["lattice"]["fields"]}
    r = client.post("/api/analyze/lattice", json={"fields": f})
    assert r.status_code == 200
    rows = table(r.json(), "Variance components")["rows"]
    assert rows[0][1] == pytest.approx(0.06194388, abs=TOL) and rows[1][1] == pytest.approx(0.08522511, abs=TOL)
    lines = f["data"].split("\n")
    two = "\n".join([lines[0] + "\tDouble"] + [ln + f"\t{2 * float(ln.split(chr(9))[3])}" for ln in lines[1:]])
    j = client.post("/api/analyze/lattice", json={"fields": {**f, "data": two}}).json()
    assert j["tabs"] == ["Yield", "Double"]
    assert table(j, "Double: Variance components")["rows"][0][1] == pytest.approx(4 * 0.06194388, abs=TOL)


def test_api_alpha_layout(client):
    f = {x["name"]: str(x.get("default", "")) for x in BY_ID["layout"]["fields"]}
    f.update(design="alpha", names=", ".join(f"V{i}" for i in range(1, 13)), k="3", reps="3")
    r = client.post("/api/analyze/layout", json={"fields": f})
    assert r.status_code == 200 and table(r.json(), "Alpha lattice")["rows"][0][2] == 1
    f["k"] = "5"
    r = client.post("/api/analyze/layout", json={"fields": f})
    assert r.status_code == 400 and "cannot be divided" in r.json()["detail"]
