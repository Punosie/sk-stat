"""AMMI and GGE biplot, against published R output (agricolae, metan) and independent NumPy computations.

plrv (28 genotypes x 6 environments x 3 replications), agricolae AMMI and index.AMMI output:
- https://myaseen208.github.io/agricolae/reference/AMMI.html and .../reference/index.AMMI.html
- https://cran.r-project.org/web/packages/agricolae/vignettes/tutorial.pdf (sections 7.3 and 7.4)
data_ge (10 x 14 x 3), metan performs_ammi output: https://tiagoolivoto.github.io/metan/articles/vignettes_ammi.html
yan.winterwheat (18 x 9 means): Yan & Kang (2002), from agridat."""
import numpy as np
import pandas as pd
import pytest
from helpers import DATA, load, table
from modules import BY_ID
from opstat_engine import ammi
from scipy import stats

TOL = 5e-5
# plrv and data_ge belong to GPL packages, so they are not in the repository. To run these tests save them from R:
# write.csv(plrv, "agricolae.plrv.csv", row.names = FALSE) and write.csv(data_ge, "metan.data_ge.csv", row.names = FALSE)
LOCAL = DATA / "local"
needs_r_data = pytest.mark.skipif(not (LOCAL / "agricolae.plrv.csv").exists() or not (LOCAL / "metan.data_ge.csv").exists(),
                                  reason="R package data not on this computer")


def blocks(d, env, gen, rep, y):
    d = d.assign(**{gen: d[gen].astype(str)})
    return ([x.pivot(index=gen, columns=rep, values=y).to_numpy() for _, x in d.groupby(env)],
            sorted(d[gen].unique()), sorted(d[env].unique()))


def plrv():
    return blocks(pd.read_csv(LOCAL / "agricolae.plrv.csv", dtype={"Genotype": str}), "Locality", "Genotype", "Rep", "Yield")


def data_ge():
    return blocks(pd.read_csv(LOCAL / "metan.data_ge.csv"), "ENV", "GEN", "REP", "GY")


def trial():
    """A made-up trial of the same size as data_ge: 10 genotypes x 14 environments x 3 replications, two characters."""
    rng = np.random.default_rng(14)
    g, e = rng.normal(0, .3, 10), rng.normal(0, 1, 14)
    ge = np.outer(rng.normal(0, .5, 10), rng.normal(0, 1, 14)) + rng.normal(0, .2, (10, 14))
    rows = [(f"E{j + 1:02}", f"G{i + 1:02}", k + 1, round(3 + g[i] + e[j] + ge[i, j] + rng.normal(0, .3), 3),
             round(48 + 2 * g[i] + e[j] + 3 * ge[i, j] + rng.normal(0, 1), 2)) for j in range(14) for i in range(10) for k in range(3)]
    return pd.DataFrame(rows, columns=["ENV", "GEN", "REP", "GY", "HM"])


def made_up():
    return blocks(trial(), "ENV", "GEN", "REP", "GY")


def wheat():
    w = load("yan.winterwheat").pivot(index="gen", columns="env", values="yield")
    return w


# ---------------------------------------------------------------- published output
@needs_r_data
def test_agricolae_plrv_published():
    res = ammi.ammi(*plrv())
    a = res.raw_rows("Combined ANOVA")
    printed = [(5, 122284, 24456.9, 257.0382, 9.08e-12), (12, 1142, 95.1, 2.5694, 0.002889), (27, 17533, 649.4, 17.5359, None),
               (135, 23762, 176.0, 4.7531, None)]
    for row, (df, ss, ms, f, p) in zip(a, printed):
        assert row[1] == df and round(row[2]) == ss and round(row[3], 1) == ms and row[4] == pytest.approx(f, abs=TOL)
        assert row[5] == pytest.approx(p, rel=5e-4) if p else row[5] < 2.2e-16
    assert a[4][1] == 324 and round(a[4][2]) == 11998 and round(a[4][3], 1) == 37.0
    ax = res.raw_rows("Interaction principal")
    printed = [(56.3, 56, 31, 13369, 431, 11.65, 0.0), (27.1, 83, 29, 6428, 222, 5.99, 0.0), (9.4, 93, 27, 2242, 83, 2.24, 0.0005),
               (4.3, 97, 25, 1028, 41, 1.11, 0.3286), (2.9, 100, 23, 696, 30, 0.82, 0.7059)]
    for row, (pct, acum, df, ss, ms, f, p) in zip(ax, printed):
        assert row[2] == df and round(row[3]) == ss and round(row[4]) == ms and round(row[5], 2) == f and round(row[9]) == acum
        assert row[8] == pytest.approx(pct, abs=0.0501)
        assert round(stats.f.sf(round(row[5], 2), df, 324), 4) == p       # agricolae takes p from F rounded to 2 decimals


@needs_r_data
def test_agricolae_index_ammi_published():
    """ASV, YSI, rank of ASV, rank of yield, mean: every genotype printed by index.AMMI."""
    printed = """402.7 0.2801470 20 1 19 27.47748;364.21 0.7236998 12 2 10 34.05974;506.2 0.7511331 14 3 11 33.26623
233.11 1.0582263 21 4 17 28.66655;427.7 1.1467970 12 5 7 36.19020;104.22 1.4627695 19 6 13 31.28887
241.2 1.6774241 29 7 22 26.34039;221.19 1.8014494 34 8 26 22.98480;317.6 2.1874274 18 9 9 35.32583
121.31 2.2937918 25 10 15 30.10174;406.12 2.5631734 23 11 12 32.68323;314.12 2.9170536 30 12 18 28.17335
342.15 2.9219360 37 13 24 26.01336;351.26 2.9786832 22 14 8 36.11581;Canchan 3.0975884 35 15 20 27.00126
450.3 3.1430174 22 16 6 36.19602;157.26 3.2923168 22 17 5 36.95181;320.16 3.3208950 39 18 21 26.34808
255.7 3.3289736 33 19 14 30.58975;102.18 3.3801820 43 20 23 26.31947;235.6 3.7647078 25 21 4 38.63477
Unica 3.8380782 24 22 2 39.10400;405.2 3.9832546 39 23 16 28.98663;163.9 4.4269636 51 24 27 21.41747
141.28 4.4672401 26 25 1 39.75624;346.2 5.1827747 51 26 25 23.84175;319.20 6.7164864 30 27 3 38.75767
Desiree 7.7833445 56 28 28 16.15569"""
    rows = ammi.ammi(*plrv()).raw_rows("stability value")
    want = [x.split() for line in printed.splitlines() for x in line.split(";")]
    assert len(rows) == len(want) == 28
    for row, (g, asv, ysi, rasv, ry, mean) in zip(rows, want):
        assert row[0] == g and row[3] == pytest.approx(float(asv), abs=1e-6) and row[1] == pytest.approx(float(mean), abs=1e-5)
        assert (row[5], row[4], row[2]) == (float(ysi), float(rasv), float(ry))


@needs_r_data
def test_metan_data_ge_published():
    envs, gens, enames = data_ge()
    res = ammi.ammi(envs, gens, enames)
    printed = [(13, 279.573552, 21.50565785, 62.325457), (28, 9.661516, 0.34505416, 3.568548), (9, 12.995044, 1.44389374, 14.932741),
               (117, 31.219565, 0.26683389, 2.759595)]
    a = res.raw_rows("Combined ANOVA")
    for row, (df, ss, ms, f) in zip(a, printed):
        assert row[1] == df and row[2:5] == pytest.approx([ss, ms, f], abs=1e-6)
    assert a[4][1:4] == pytest.approx([252, 24.366674, 0.09669315], abs=1e-6)
    # metan prints 389.035920 as Total: it adds the SS of the nine axes to the interaction they come from
    axes = sum((10.74914, 9.92392, 4.03918, 3.07377, 1.44644, 0.93224, 0.5667, 0.36232, 0.12586))
    assert a[5][2] == pytest.approx(389.035920 - axes, abs=1e-6)
    ax = [(21, 10.749140, 0.0, 34.4), (19, 9.923920, 0.0, 31.8), (17, 4.039180, 0.0014, 12.9), (15, 3.073770, 0.0096, 9.8),
          (13, 1.446440, 0.3176, 4.6), (11, 0.932240, 0.5606, 3.0), (9, 0.566700, 0.7535, 1.8), (7, 0.362320, 0.8037, 1.2),
          (5, 0.125860, 0.9345, 0.4)]
    rows = res.raw_rows("Interaction principal")
    assert len(rows) == 9
    for row, (df, ss, p, pct) in zip(rows, ax):
        assert row[2] == df and row[3] == pytest.approx(ss, abs=6e-6) and round(row[8], 1) == pct
        assert stats.f.sf(round(row[5], 2), df, 252) == pytest.approx(p, abs=6e-5)       # metan takes p from F rounded to 2 decimals
    # genotype scores PC1, PC2, PC3 as printed (the sign of an axis is arbitrary)
    want = {"G1": (0.3166, -0.04417, -0.03600), "G10": (-1.001, -0.5718, -0.1652), "G2": (0.1390, 0.1988, -0.7331),
            "G3": (0.04340, -0.1028, 0.2284), "G4": (-0.3251, 0.4782, -0.09073), "G5": (-0.3260, 0.2461, 0.2452),
            "G6": (-0.09836, 0.2429, 0.5607), "G7": (0.2849, 0.5871, -0.2068), "G8": (0.4995, -0.1916, 0.3191),
            "G9": (0.4668, -0.8427, -0.1217)}
    got = {r[0]: np.array(r[2:5]) for r in res.raw_rows("Genotype means and IPCA")}
    sign = np.sign(got["G10"] * np.array(want["G10"]))
    for g, w in want.items():
        assert [float(f"{abs(x):.4g}") for x in got[g]] == pytest.approx(np.abs(w), abs=1e-9)
        assert np.sign(got[g] * sign).tolist() == np.sign(w).tolist()


# ---------------------------------------------------------------- independent computations
def test_anova_matches_least_squares():
    envs, gens, enames = made_up()
    d = pd.DataFrame([(e, g, f"{e}{k}", envs[i][j, k]) for i, e in enumerate(enames) for j, g in enumerate(gens) for k in range(3)],
                     columns=["env", "gen", "rep", "y"])
    # the replication codes are unique (E1-1, E1-2 ...), so C(rep) alone spans the environments too
    dummies = {k: pd.get_dummies(v).to_numpy(float) for k, v in
               {"env": d.env, "rep": d.rep, "gen": d.gen, "cell": d.env + d.gen}.items()}

    def left(*terms):
        X = np.column_stack([np.ones(len(d))] + [dummies[k] for k in terms])
        return float(((d.y - X @ np.linalg.lstsq(X, d.y, rcond=1e-10)[0]) ** 2).sum())
    ssr = [left(), left("env"), left("rep"), left("rep", "gen"), left("rep", "cell")]
    want = dict(zip(("env", "rep", "gen", "ge", "error"), [*-np.diff(ssr), ssr[-1]]))
    res = ammi.ammi(envs, gens, enames)
    ss = res.raw("ss")
    for key, value in want.items():
        assert ss[key] == pytest.approx(value, abs=TOL), key
    row = res.raw_rows("SE and C.D.")[0]
    mse = want["error"] / 252
    assert row[2] == pytest.approx(np.sqrt(2 * mse / 42), abs=TOL)
    assert row[3] == pytest.approx(stats.t.ppf(0.975, 252) * np.sqrt(2 * mse / 42), abs=TOL)


@pytest.mark.parametrize("make", [pytest.param(plrv, marks=needs_r_data), pytest.param(data_ge, marks=needs_r_data), made_up])
def test_axes_match_residual_eigenvalues(make):
    """Eigenvalues and vectors of the interaction residuals' cross product, residuals from a least squares fit."""
    envs, gens, enames = make()
    res = ammi.ammi(envs, gens, enames)
    g, e, r = len(gens), len(enames), envs[0].shape[1]
    M = np.column_stack([b.mean(axis=1) for b in envs])
    X = np.column_stack([np.kron(np.eye(g), np.ones((e, 1))), np.kron(np.ones((g, 1)), np.eye(e))])
    R = (M.ravel() - X @ np.linalg.lstsq(X, M.ravel(), rcond=None)[0]).reshape(g, e)
    val, vec = np.linalg.eigh(R @ R.T)
    k = min(g, e) - 1
    val, vec = val[::-1][:k], vec[:, ::-1][:, :k]
    assert res.raw("axis_ss") == pytest.approx(r * val, abs=TOL)
    G, H = np.array(res.raw("genotype_scores")), np.array(res.raw("environment_scores"))
    assert np.abs(G) == pytest.approx(np.abs(vec * val ** 0.25), abs=TOL)
    assert G @ H.T == pytest.approx(R, abs=TOL)
    assert all(G[np.abs(G[:, n]).argmax(), n] > 0 for n in range(k))
    ge, err = res.raw("ss")["ge"], res.raw("ss")["error"] / (e * (r - 1) * (g - 1))
    assert sum(res.raw("axis_ss")) == pytest.approx(ge, abs=TOL)
    for n, row in enumerate(res.raw_rows("Interaction principal"), 1):
        df = g + e - 1 - 2 * n
        assert row[2] == df and row[5] == pytest.approx(r * val[n - 1] / df / err, abs=TOL)
        assert row[6] == pytest.approx(stats.f.sf(row[5], df, e * (r - 1) * (g - 1)), abs=TOL)
    ratio = val[0] / val[1]
    assert res.raw("asv") == pytest.approx(np.sqrt((ratio * G[:, 0]) ** 2 + G[:, 1] ** 2), abs=TOL)


def test_gge_matches_eigenvalues():
    w = wheat()
    res = ammi.gge([w.to_numpy()], list(w.index), list(w.columns))
    P = w - w.mean()
    val, vec = np.linalg.eigh(P.T.to_numpy() @ P.to_numpy())
    val, vec = val[::-1], vec[:, ::-1]
    assert res.raw("ss") == pytest.approx(val, abs=TOL)
    H, G = np.array(res.raw("environment_scores")), np.array(res.raw("genotype_scores"))
    assert np.abs(H) == pytest.approx(np.abs(vec * val ** 0.25), abs=TOL)
    assert G @ H.T == pytest.approx(P.to_numpy(), abs=TOL)
    rows = res.raw_rows("Principal components")
    assert [r[3] for r in rows] == pytest.approx(100 * val / val.sum(), abs=TOL)
    # winner of an environment: the largest value of the two-axis approximation, from projecting on the eigenvectors
    fitted = P.to_numpy() @ vec[:, :2] @ vec[:, :2].T
    assert res.raw("winners") == {e: w.index[fitted[:, j].argmax()] for j, e in enumerate(w.columns)}


def test_gge_polygon_is_the_convex_hull():
    from scipy.spatial import ConvexHull
    w = wheat()
    res = ammi.gge([w.to_numpy()], list(w.index), list(w.columns))
    P = np.array(res.raw("genotype_scores"))[:, :2]
    hull = ConvexHull(P)
    assert set(res.raw("hull")) == {w.index[i] for i in hull.vertices}
    spec = next(s["spec"] for s in res.sections if s["type"] == "chart" and "won where" in s["title"])
    # each ray is the outward normal of a side, and the winner in every environment is a corner of the side's sector
    sides = {tuple(np.round(eq[:2], 9)) for eq in hull.equations}
    assert {tuple(np.round(r, 9)) for r in spec["rays"]} == sides
    H = np.array(res.raw("environment_scores"))[:, :2]
    ang = np.sort(np.arctan2([r[1] for r in spec["rays"]], [r[0] for r in spec["rays"]]))
    sector = np.searchsorted(ang, np.arctan2(H[:, 1], H[:, 0])) % len(ang)
    won = list(res.raw("winners").values())
    assert all((sector[a] == sector[b]) == (won[a] == won[b]) for a in range(9) for b in range(9))


# ---------------------------------------------------------------- behaviour
def test_adding_a_million_changes_nothing():
    envs, gens, enames = made_up()
    a, b = (ammi.ammi([m + c for m in envs], gens, enames) for c in (0, 1e6))
    assert list(b.raw("ss").values()) == pytest.approx(list(a.raw("ss").values()), abs=TOL)
    for x, y in zip(a.raw_rows("Combined ANOVA")[:4], b.raw_rows("Combined ANOVA")[:4]):
        assert y[3:6] == pytest.approx(x[3:6], abs=TOL)
    assert np.array(b.raw("genotype_scores")) == pytest.approx(np.array(a.raw("genotype_scores")), abs=TOL)
    assert b.raw("asv") == pytest.approx(a.raw("asv"), abs=TOL)
    w = wheat().to_numpy()
    assert ammi.gge([w + 1e6]).raw("ss") == pytest.approx(ammi.gge([w]).raw("ss"), abs=TOL)


def test_cd_is_ns_when_genotypes_do_not_differ():
    rng = np.random.default_rng(1)
    res = ammi.ammi([rng.normal(50, 3, (6, 3)) for _ in range(4)])
    assert res.raw_rows("Combined ANOVA")[2][5] > 0.05
    shown = next(s for s in res.to_dict()["sections"] if s["type"] == "table" and s["heading"].startswith("SE and C.D."))
    assert shown["rows"][0][3:5] == ["NS", "NS"]


def test_gge_of_replicated_blocks_uses_their_means():
    envs, gens, enames = made_up()
    M = np.column_stack([b.mean(axis=1) for b in envs])
    a, b = ammi.gge(envs, gens, enames), ammi.gge([M], gens, enames)
    assert a.raw("ss") == pytest.approx(b.raw("ss"), abs=1e-12) and a.raw("winners") == b.raw("winners")


def test_unusable_data_is_explained():
    rng = np.random.default_rng(2)
    ok = [rng.normal(50, 3, (5, 3)) for _ in range(4)]
    for bad, message in ((ok[:2], "at least 3 environments"), (ok[:1], "from several environments"),
                         ([m[:, :1] for m in ok], "only one replication"), ([m[:2] for m in ok], "at least 3 genotypes"),
                         (ok[:3] + [ok[3][:4]], "same genotypes")):
        with pytest.raises(ValueError, match=message):
            ammi.ammi(bad)
    additive = [np.arange(5.0)[:, None] + np.array([0.1, 0.9, 0.4]) * (j + 1) for j in range(4)]
    with pytest.raises(ValueError, match="agree perfectly"):
        ammi.ammi(additive)
    noise = rng.normal(0, 1, (5, 3))
    with pytest.raises(ValueError, match="no genotype x environment interaction"):
        ammi.ammi([noise + 3 * j for j in range(4)])
    with pytest.raises(ValueError, match="at least 3 environments"):
        ammi.gge([rng.normal(0, 1, (5, 2))])
    with pytest.raises(ValueError, match="no second axis"):
        ammi.gge([np.outer(np.arange(5.0), np.ones(4))])


# ---------------------------------------------------------------- API
@pytest.mark.parametrize("mid", ["ammi", "gge"])
def test_api_examples(client, mid):
    f = {x["name"]: str(x.get("default", "")) for x in BY_ID[mid]["fields"]}
    r = client.post(f"/api/analyze/{mid}", json={"fields": f})
    assert r.status_code == 200
    charts = [s for s in r.json()["sections"] if s["type"] == "chart"]
    assert [c["kind"] for c in charts] == ["biplot", "biplot"]
    if mid == "gge":
        assert [r[0] for r in table(r.json(), "Which won where")["rows"]] == load("yan.winterwheat").env.unique().tolist()
        assert table(r.json(), "Genotype means")["rows"][0][0] == "Ann"


@pytest.mark.parametrize("published", [False, pytest.param(True, marks=needs_r_data)])
@pytest.mark.parametrize("mid", ["ammi", "gge"])
def test_api_one_row_per_plot_sheet_in_any_order(client, mid, published):
    full = pd.read_csv(LOCAL / "metan.data_ge.csv") if published else trial()
    d = full.sample(frac=1, random_state=1)
    text = "\n".join(["Genotype\tEnvironment\tReplication\tGY\tHM"]
                     + ["\t".join(map(str, r)) for r in d[["GEN", "ENV", "REP", "GY", "HM"]].itertuples(index=False)])
    r = client.post(f"/api/analyze/{mid}", json={"fields": {"data": text, "names": ""}})
    assert r.status_code == 200 and r.json()["tabs"] == ["GY", "HM"]
    if mid == "ammi" and not published:
        want = ammi.ammi(*made_up()).raw_rows("Interaction principal")
        assert [x[3] for x in table(r.json(), "GY: Interaction principal")["rows"]] == pytest.approx([x[3] for x in want], abs=TOL)
    elif mid == "ammi":
        rows = table(r.json(), "GY: Interaction principal")["rows"]
        assert rows[0][3] == pytest.approx(10.74914, abs=TOL)
        # HM: published ANOVA, GEN:ENV 1100.73 and F 3.31 (metan reference page of performs_ammi)
        row = table(r.json(), "HM: Combined ANOVA")["rows"][3]
        assert round(row[2], 2) == 1100.73 and round(row[4], 2) == 3.31
    missing = "\n".join(text.split("\n")[:-1])
    r = client.post(f"/api/analyze/{mid}", json={"fields": {"data": missing, "names": ""}})
    assert r.status_code == 400
