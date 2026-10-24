"""Response surface, field layout randomization, power planning and the 3D PCA chart, validated against
statsmodels and against the defining properties of each design."""
import itertools
import math
from collections import Counter

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.power import FTestAnovaPower

from helpers import load
from opstat_engine import multivariate, planning, rsm


# ------------------------------------------------------------------ response surface (Heady et al. corn N x P)
@pytest.fixture(scope="module")
def heady():
    # Heady's design did not plant every N x P combination; untested cells are stored as missing yields
    return load("heady.corn").dropna(subset=["yield"])


def test_response_surface_matches_statsmodels(heady):
    rows = heady[["N", "P", "yield"]].to_numpy().tolist()
    res = rsm.response_surface(rows, ("N", "P"), "Yield")
    fit = smf.ols("Q('yield') ~ N + P + I(N**2) + I(P**2) + N:P", heady).fit()
    b = res.raw("beta")
    ref = [fit.params[k] for k in ("Intercept", "N", "P", "I(N ** 2)", "I(P ** 2)", "N:P")]
    assert np.allclose(b, ref, rtol=1e-8)
    coef = res.raw_rows("coefficients")
    assert np.allclose([r[2] for r in coef], [fit.bse[k] for k in ("Intercept", "N", "P", "I(N ** 2)", "I(P ** 2)", "N:P")], rtol=1e-8)
    # sequential SS: linear (N, P), quadratic, cross-product
    a1 = sm.stats.anova_lm(fit, typ=1)
    an = {r[0].strip(): r for r in res.raw_rows("ANOVA of the response surface")}
    assert an["Linear"][2] == pytest.approx(a1.sum_sq.iloc[0] + a1.sum_sq.iloc[1], rel=1e-9)
    assert an["Quadratic"][2] == pytest.approx(a1.sum_sq.iloc[2] + a1.sum_sq.iloc[3], rel=1e-9)
    assert an["Cross-product"][2] == pytest.approx(a1.sum_sq.iloc[4], rel=1e-9)
    # lack of fit: pure error from the replicate groups; statsmodels' cell-means fit is rank-deficient here
    # (untested N x P cells), which costs it ~6 significant digits, so it is only a loose cross-check
    pe = float(sum(((g - g.mean()) ** 2).sum() for _, g in heady.groupby(["N", "P"])["yield"]))
    ncell = heady.groupby(["N", "P"]).ngroups
    F_ref = ((fit.ssr - pe) / (ncell - 6)) / (pe / (len(heady) - ncell))
    got = res.raw("lof")
    assert got[2] == pytest.approx(F_ref, rel=1e-9)
    assert got[3] == pytest.approx(stats.f.sf(F_ref, ncell - 6, len(heady) - ncell), rel=1e-8)
    cells = smf.ols("Q('yield') ~ C(N):C(P)", heady).fit()
    assert got[2] == pytest.approx(sm.stats.anova_lm(fit, cells).F.iloc[1], rel=1e-4)
    # stationary point: gradient of the fitted surface is zero there
    xs = res.raw("stationary")
    gN = b[1] + 2 * b[3] * xs[0] + b[5] * xs[1]
    gP = b[2] + 2 * b[4] * xs[1] + b[5] * xs[0]
    assert abs(gN) < 1e-9 and abs(gP) < 1e-9
    assert xs[2] == pytest.approx(float(fit.predict(pd.DataFrame({"N": [xs[0]], "P": [xs[1]]})).iloc[0]), rel=1e-9)
    assert (np.array(res.raw("eig")) < 0).all()                      # a true maximum


def test_economic_optimum_satisfies_price_ratio(heady):
    rows = heady[["N", "P", "yield"]].to_numpy().tolist()
    price, c1, c2 = 1.2, 0.12, 0.10
    res = rsm.response_surface(rows, ("N", "P"), "Yield", price, (c1, c2))
    b = res.raw("beta")
    Bm = np.array([[b[3], b[5] / 2], [b[5] / 2, b[4]]])
    exact = np.linalg.solve(2 * Bm, np.array([c1, c2]) / price - np.array(b[1:3]))   # p·∂y/∂x = c
    econ = res.raw("econ")
    step = 320 / 200
    assert abs(econ[0] - exact[0]) <= step and abs(econ[1] - exact[1]) <= step     # grid resolution
    best = res.raw("best")
    assert econ[0] < best[0] and econ[1] < best[1]                   # costs pull the optimum below max yield


def test_response_surface_rejects_too_few_levels():
    with pytest.raises(ValueError, match="three levels"):
        rsm.response_surface([[0, 0, 1], [0, 1, 2], [1, 0, 3], [1, 1, 4], [0, 0, 1.2], [1, 1, 4.1], [0, 1, 2.2]])


# ------------------------------------------------------------------ field layouts
TRT = ["A", "B", "C", "D", "E"]


def _book(res):
    head = res.raw("head")
    return head, res.raw("book")


@pytest.mark.parametrize("seed", range(20))
def test_rbd_every_block_has_every_treatment_once(seed):
    head, book = _book(planning.field_layout("rbd", TRT, 4, seed))
    for b in range(1, 5):
        assert sorted(r[head.index("Treatment")] for r in book if r[1] == b) == TRT
    assert len({r[0] for r in book}) == 20                           # unique plot numbers


@pytest.mark.parametrize("seed", range(20))
def test_latin_square_rows_and_columns(seed):
    head, book = _book(planning.field_layout("lsd", TRT, 0, seed))
    ri, ci, ti = head.index("Row"), head.index("Column"), head.index("Treatment")
    for k in range(1, 6):
        assert sorted(r[ti] for r in book if r[ri] == k) == TRT
        assert sorted(r[ti] for r in book if r[ci] == k) == TRT


def test_crd_split_and_factorial_structure():
    head, book = _book(planning.field_layout("crd", TRT, 3, 7))
    assert Counter(r[head.index("Treatment")] for r in book) == {t: 3 for t in TRT}
    head, book = _book(planning.field_layout("split", ["N0", "N1", "N2"], 3, 7, ["V1", "V2"]))
    mi, si = head.index("Main plot"), head.index("Sub plot")
    for b in range(1, 4):
        plots = [r for r in book if r[1] == b]
        assert sorted((r[mi], r[si]) for r in plots) == sorted(itertools.product(["N0", "N1", "N2"], ["V1", "V2"]))
        mains = [r[mi] for r in sorted(plots, key=lambda r: r[3])]
        assert all(mains[i] == mains[i + 1] for i in (0, 2, 4))      # sub plots stay inside their main plot
    head, book = _book(planning.field_layout("factorial", ["N0", "N1"], 2, 7, ["V1", "V2", "V3"]))
    for b in (1, 2):
        assert len({r[head.index("Treatment")] for r in book if r[1] == b}) == 6


def test_layout_is_reproducible_and_random():
    a = planning.field_layout("rbd", TRT, 4, 123).raw("book")
    b = planning.field_layout("rbd", TRT, 4, 123).raw("book")
    assert a == b
    # position of treatment A in block 1 is uniform over 5 positions across many seeds
    pos = Counter()
    for s in range(3000):
        head, book = _book(planning.field_layout("rbd", TRT, 2, s))
        pos[next(r[3] for r in book if r[1] == 1 and r[4] == "A")] += 1
    chi = stats.chisquare(list(pos.values()))
    assert chi.pvalue > 0.001 and len(pos) == 5


def test_layout_input_errors():
    with pytest.raises(ValueError, match="two treatment"):
        planning.field_layout("rbd", ["A"], 3, 1)
    with pytest.raises(ValueError, match="different"):
        planning.field_layout("rbd", ["A", "A"], 3, 1)
    with pytest.raises(ValueError, match="sub-plot"):
        planning.field_layout("split", ["A", "B"], 3, 1, [])


# ------------------------------------------------------------------ power planning
@pytest.mark.parametrize("scenario", ["extremes", "one"])
def test_exact_power_matches_statsmodels_for_crd(scenario):
    t, mean, cv, diff = 4, 50.0, 15.0, 25.0
    res = planning.power_analysis("crd", t, mean, cv, diff, 0.05, 10, 4000, scenario, 11)
    sigma, d = cv / 100 * mean, diff / 100 * mean
    mu = np.zeros(t)
    if scenario == "one":
        mu[0] = d
    else:
        mu[0], mu[1] = d / 2, -d / 2
    f = math.sqrt(((mu - mu.mean()) ** 2).sum() / t) / sigma          # Cohen's f
    for row in res.raw("rows"):
        r = row[0]
        ref = FTestAnovaPower().power(effect_size=f, nobs=t * r, alpha=0.05, k_groups=t)
        assert row[3] == pytest.approx(ref, abs=1e-6)
        assert abs(row[4] - row[3]) <= 4 * row[5] + 1e-3                # simulation agrees with the exact value


def test_rbd_power_simulation_agrees_and_recommends():
    res = planning.power_analysis("rbd", 6, 45, 12, 20, 0.05, 15, 3000, "extremes", 5)
    rows = res.raw("rows")
    assert all(abs(r[4] - r[3]) <= 4 * r[5] + 1e-3 for r in rows)
    powers = [r[3] for r in rows]
    assert powers == sorted(powers)                                   # more replications, more power
    need80, need90 = res.raw("need")
    assert need80 and powers[need80 - 2] >= 0.8 > powers[need80 - 3]
    assert need90 >= need80


def test_lsd_pair_power_against_independent_simulation():
    t, r, mean, cv, diff = 5, 4, 40.0, 10.0, 15.0
    res = planning.power_analysis("rbd", t, mean, cv, diff, 0.05, r, 500, "extremes", 3)
    p_lsd = res.raw("rows")[-1][6]
    sigma, d = cv / 100 * mean, diff / 100 * mean
    rng = np.random.default_rng(99)
    n = 40000
    mu = np.zeros(t)
    mu[0], mu[1] = d / 2, -d / 2
    Y = mu[None, :, None] + rng.normal(0, sigma, (n, t, r)) + rng.normal(0, sigma, (n, 1, r))
    tm, bm, gm = Y.mean(2), Y.mean(1), Y.mean((1, 2))
    mse = ((Y - tm[:, :, None] - bm[:, None, :] + gm[:, None, None]) ** 2).sum((1, 2)) / ((t - 1) * (r - 1))
    tstat = (tm[:, 0] - tm[:, 1]) / np.sqrt(2 * mse / r)
    sim = (np.abs(tstat) > stats.t.ppf(0.975, (t - 1) * (r - 1))).mean()
    assert p_lsd == pytest.approx(sim, abs=4 * math.sqrt(sim * (1 - sim) / n) + 1e-3)


# ------------------------------------------------------------------ 3D PCA chart
def test_pca_carries_3d_scores_and_loadings():
    mb = load("mcleod.barley")
    cols = ["plants", "tillers", "heads", "grains", "weight", "yield"]
    res = multivariate.pca([list(mb[c]) for c in cols], cols, scores=True)
    chart = next(s for s in res.sections if s["type"] == "chart" and s["kind"] == "scatter3d")
    S = np.array(res.raw("scores"))
    assert [(p["x"], p["y"], p["z"]) for p in chart["spec"]["points"]] == [tuple(row[:3]) for row in S.tolist()]
    assert len(chart["spec"]["vectors"]) == len(cols)
