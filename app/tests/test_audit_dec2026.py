"""Defects found by the December 2026 audit. Each test compares the engine with an independent reference: SciPy,
statsmodels, NIST certified values, a published worked example, or the published formula coded here."""
import math

import numpy as np
import pytest
import statsmodels.api as sm
from helpers import load
from opstat_engine import basic, breeding, genetics, multivariate, nonparametric, planning, prism, rsm, thesis
from scipy import optimize, stats

TOL = dict(abs=5e-5)


def _notes(res, heading=None):
    return [s["text"] for s in res.sections if s["type"] == "note" and (heading is None or s["heading"] == heading)]


# ------------------------------------------------------------------ 1. stability C.D.
def _stability(spread):
    rng = np.random.default_rng(3)
    env = np.array([-4.0, -1.0, 2.0, 3.0])
    return [(30 + spread * np.arange(6)[:, None] + e + rng.normal(0, 1, (6, 1)) + rng.normal(0, 1, (6, 3))).tolist()
            for e in env]


@pytest.mark.parametrize("spread,shown", [(0.0, "NS"), (3.0, None)])
def test_stability_cd_is_ns_when_genotypes_are_not_significant(spread, shown):
    res = breeding.eberhart_russell(_stability(spread))
    p = res.raw_rows("Stability ANOVA")[0][5]
    assert (p >= 0.05) == (shown == "NS")
    raw = res.raw_rows("Comparison of genotype means")[0]
    Y = np.column_stack([np.mean(m, axis=1) for m in _stability(spread)])
    idx = Y.mean(axis=0) - Y.mean()
    ssr = sum(sm.OLS(y, sm.add_constant(idx)).fit().ssr for y in Y)
    want = stats.t.ppf(0.975, 12) * math.sqrt(2 * ssr / 12 / 4)
    assert raw[2] == pytest.approx(want, abs=1e-9)                              # the number itself is unchanged
    cell = next(s for s in res.sections if s.get("heading", "") and s["heading"].startswith("Comparison of"))["rows"][0][2]
    assert cell == (shown or pytest.approx(want, abs=5e-5))
    assert bool(_notes(res, "NS")) == (shown == "NS")


# ------------------------------------------------------------------ 2. ties in computed differences
WX = [2.3, 4.6, 7.8, 6.5, 6, 4.4, 5]
WY = [3.2, 4.8, 7.4, 7.2, 6.4, 5.4, 5.8]


def test_wilcoxon_finds_ties_in_decimal_data():
    row = nonparametric.wilcoxon_signed_rank(WX, WY).raw_rows("Result")[0]
    xi, yi = [round(10 * v) for v in WX], [round(10 * v) for v in WY]
    whole = nonparametric.wilcoxon_signed_rank(xi, yi).raw_rows("Result")[0]
    assert row[:4] == whole[:4] == [2.5, 25.5, 2.5, 7]
    ref = stats.wilcoxon(xi, yi, method="asymptotic", correction=True)
    assert row[5] == pytest.approx(ref.pvalue, abs=1e-12) and whole[5] == pytest.approx(ref.pvalue, abs=1e-12)


def test_wilcoxon_zero_difference_from_rounding_is_dropped():
    x, y = [0.3, 1.5, 2.7, 3.9, 4.1], [0.1 + 0.2, 1.1, 2.0, 3.0, 3.1]
    assert nonparametric.wilcoxon_signed_rank(x, y).raw_rows("Result")[0][3] == 4


@pytest.mark.parametrize("unit", [1e-6, 1.0, 1e7])
def test_wilcoxon_does_not_depend_on_the_unit(unit):
    row = nonparametric.wilcoxon_signed_rank([v * unit for v in WX], [v * unit for v in WY]).raw_rows("Result")[0]
    assert row[0] == 2.5 and row[3] == 7


def test_paired_t_rejects_differences_that_only_vary_by_rounding():
    with pytest.raises(ValueError, match="no variation"):
        basic.t_paired([1.1, 2.2, 3.3, 4.7], [1.0, 2.1, 3.2, 4.6])


# ------------------------------------------------------------------ 3. survival median
@pytest.mark.parametrize("n", [6, 10, 14, 22, 24, 28, 48, 50, 98])
def test_survival_median_is_first_time_survival_reaches_one_half(n):
    assert prism.survival([(t, 1, "A") for t in range(1, n + 1)]).raw("median") == [n // 2]


# ------------------------------------------------------------------ 4, 5. response surface
GRID3 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)] * 2


def _surface(f, c, h, noise=0.0, scale=1.0):
    rng = np.random.default_rng(11)
    return [[c[0] + h[0] * a, c[1] + h[1] * b, scale * (f(a, b) + noise * rng.normal())] for a, b in GRID3]


@pytest.mark.parametrize("c,h,scale", [((45000, 45000), (25000, 25000), 1.0), ((100, 60), (100, 60), 1e-4),
                                       ((100, 60), (100, 60), 1e6), ((2, 50000), (1, 20000), 1.0)])
def test_maximum_is_found_whatever_the_units(c, h, scale):
    rows = _surface(lambda a, b: 40 + 2 * a + b - 5 * a * a - 4 * b * b + a * b, c, h, 0.3, scale)
    res = rsm.response_surface(rows)
    D = np.array(rows)
    z1, z2 = (D[:, 0] - c[0]) / h[0], (D[:, 1] - c[1]) / h[1]
    X = np.column_stack([np.ones(18), z1, z2, z1 ** 2, z2 ** 2, z1 * z2])
    fit = sm.OLS(D[:, 2] / scale, X).fit()                                       # coded units, well conditioned
    b = fit.params
    z = np.linalg.solve([[2 * b[3], b[5]], [b[5], 2 * b[4]]], -b[1:3])
    row = res.raw_rows("Optimum")[0]
    assert row[4] == "maximum" and row[5] == "Yes"
    assert (row[1] - c[0]) / h[0] == pytest.approx(z[0], abs=1e-8)
    assert (row[2] - c[1]) / h[1] == pytest.approx(z[1], abs=1e-8)
    coef = res.raw_rows("coefficients")
    assert coef[3][2] == pytest.approx(fit.bse[3] * scale / h[0] ** 2, rel=1e-7)   # SE of the X1 squared term
    assert coef[5][3] == pytest.approx(fit.tvalues[5], abs=1e-6)


@pytest.mark.parametrize("c,h", [((0, 0), (1, 1)), ((45000, 45000), (25000, 25000)), ((100, 0.004), (100, 0.004))])
@pytest.mark.parametrize("f", [lambda a, b: 40 - 3 * (a - b) ** 2, lambda a, b: 5 + a + 2 * b])
def test_genuine_ridge_and_plane_have_no_stationary_point(f, c, h):
    row = rsm.response_surface(_surface(f, c, h)).raw_rows("Optimum")[0]
    assert "ridge" in row[4] and row[1] == "NA"


def test_design_points_that_cannot_support_a_quadratic_are_refused():
    circle = [[3, 4], [4, 3], [5, 0], [0, 5], [-3, 4], [-4, -3], [3, -4], [-5, 0]]      # all on x1² + x2² = 25
    with pytest.raises(ValueError, match="cannot separate"):
        rsm.response_surface([[a, b, a + b + 0.1 * a * b] for a, b in circle])


def _box_max(fun, lo, hi):
    """Global maximum of a smooth function on a box: bounded optimiser from many starts."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    g = lambda z: -fun(*(lo + z * (hi - lo)))
    best = min((optimize.minimize(g, [a, b], method="L-BFGS-B", bounds=[(0, 1)] * 2, options={"ftol": 1e-15, "gtol": 1e-10})
                for a in (0, .5, 1) for b in (0, .5, 1)), key=lambda r: r.fun)
    return lo + best.x * (hi - lo), -best.fun


def test_economic_and_best_dose_are_exact_not_grid_points():
    f = lambda n, p: 20 + 0.2 * n + 0.15 * p - 0.0006 * n * n - 0.0015 * p * p + 0.0001 * n * p
    rows = [[n, p, f(n, p) + e] for (n, p), e in zip([(a, b) for a in (0, 70, 200) for b in (0, 40, 90)] * 2,
                                                     np.random.default_rng(5).normal(0, .2, 18))]
    res = rsm.response_surface(rows, price=1.0, costs=(0.04, 0.05))
    b = res.raw("beta")
    A = [[2 * b[3], b[5]], [b[5], 2 * b[4]]]
    econ = np.linalg.solve(A, [0.04 - b[1], 0.05 - b[2]])
    best = np.linalg.solve(A, [-b[1], -b[2]])
    assert 0 < econ[0] < 200 and 0 < econ[1] < 90 and 0 < best[0] < 200 and 0 < best[1] < 90
    assert res.raw("econ")[:2] == pytest.approx(list(econ), abs=1e-7)
    assert res.raw("best")[:2] == pytest.approx(list(best), abs=1e-7)


@pytest.mark.parametrize("seed", range(12))
def test_best_point_on_edges_corners_and_saddles(seed):
    rng = np.random.default_rng(seed)
    co = rng.normal(0, [0, 3, 3, 2, 2, 2])
    f = lambda a, b: 50 + co[1] * a + co[2] * b + co[3] * a * a + co[4] * b * b + co[5] * a * b
    res = rsm.response_surface(_surface(f, (60, 30), (60, 30), 0.05), price=2.0, costs=(0.02, 0.03))
    b = res.raw("beta")
    y = lambda p, q: b[0] + b[1] * p + b[2] * q + b[3] * p * p + b[4] * q * q + b[5] * p * q
    _, top = _box_max(y, (0, 0), (120, 60))
    got = res.raw("best")
    assert got[2] == pytest.approx(top, abs=1e-7) and y(got[0], got[1]) == pytest.approx(got[2], abs=1e-8)
    assert 0 <= got[0] <= 120 and 0 <= got[1] <= 60
    _, net = _box_max(lambda p, q: 2 * y(p, q) - .02 * p - .03 * q, (0, 0), (120, 60))
    assert res.raw("econ")[3] == pytest.approx(net, abs=1e-7)


# ------------------------------------------------------------------ 6. one-way ANOVA without error variation; Dunnett
def test_one_way_without_variation_gives_a_plain_message():
    with pytest.raises(ValueError, match="within each group"):
        prism.one_way_anova([[1.1] * 3, [2.3] * 3, [3.7] * 3])
    with pytest.raises(ValueError, match="All the values are the same"):
        prism.one_way_anova([[4.2] * 3, [4.2] * 3])
    with pytest.raises(ValueError, match="within each combination"):
        prism.two_way_anova([[1, 1, 2, 2], [3, 3, 7, 7]], 2)


def test_one_way_with_one_constant_group_still_runs():
    gs = [[0.1, 0.1, 0.1], [0.2, 0.5, 0.4], [0.9, 0.7, 0.6]]
    res = prism.one_way_anova(gs)
    assert res.raw("anova")["F"] == pytest.approx(stats.f_oneway(*gs).statistic, abs=1e-9)
    assert not any("Welch" in s.get("heading", "") for s in res.sections if s["type"] == "table")


@pytest.mark.parametrize("control", [0, 4, -1])
def test_dunnett_control_must_exist(control):
    with pytest.raises(ValueError, match="control group"):
        prism.one_way_anova([[1, 2, 3], [2, 3, 5], [4, 5, 7]], posthoc="dunnett", control=control)


# ------------------------------------------------------------------ 7. dose-response with a missing concentration
def test_missing_concentration_is_not_a_zero_dose():
    x = [0, 1, float("nan"), 10, 100, 1000]
    ys = [[1.0, 1.2], [2, 2.2], [3, 3.1], [6, 6.3], [9, 9.2], [10, 10.1]]
    for xlog in (False, True):
        with pytest.raises(ValueError, match="Row 3 has no concentration"):
            prism.dose_response(x, ys, xlog)


# ------------------------------------------------------------------ 8. plot numbers
def test_plot_numbers_are_unique_in_large_blocks():
    names = [f"G{i}" for i in range(120)]
    book = planning.field_layout("rbd", names, 3, seed=1).raw("book")
    assert len({r[0] for r in book}) == 360 and book[0][0] == 1001 and book[-1][0] == 3120
    for d in ("split", "factorial"):
        res = planning.field_layout(d, names[:20], 2, seed=1, sub_treatments=list("abcdef"))
        assert len({r[0] for r in res.raw("book")}) == 240
    small = planning.field_layout("rbd", names[:99], 2, seed=1)
    assert [small.raw("book")[i][0] for i in (0, 98, 99, 197)] == [101, 199, 201, 299]       # unchanged
    assert "block × 1000" in " ".join(_notes(planning.field_layout("rbd", names, 2, seed=1)))


# ------------------------------------------------------------------ 9. regression rank and scaling
def test_regression_refuses_collinear_x():
    rng = np.random.default_rng(2)
    a, b = rng.normal(5, 1, 12).round(1), rng.normal(50, 9, 12).round(1)
    y = a + b + rng.normal(size=12)
    with pytest.raises(ValueError, match="C can be calculated exactly"):
        basic.regression(y, [a, b, a + b], ["A", "B", "C"])
    with pytest.raises(ValueError, match="C can be calculated exactly"):
        basic.regression(y, [a * 1e-6, b * 1e6, a + b], ["A", "B", "C"])
    with pytest.raises(ValueError, match="same value in every row"):
        basic.regression(y, [a, [3] * 12])
    with pytest.raises(ValueError, match="at least"):
        basic.regression(y[:3], [a[:3], b[:3]])


def test_regression_longley_nist_certified():
    d = sm.datasets.longley.load_pandas()
    rows = basic.regression(d.endog.tolist(), [d.exog[c].tolist() for c in d.exog]).raw_rows("Coefficients")
    est = [-3482258.63459582, 15.0618722713733, -0.358191792925910E-01, -2.02022980381683, -1.03322686717359,
           -0.511041056535807E-01, 1829.15146461355]                                    # NIST StRD, Longley
    se = [890420.383607373, 84.9149257747669, 0.334910077722432E-01, 0.488399681651699, 0.214274163161675,
          0.226073200069370, 455.478499142212]
    assert [r[1] for r in rows] == pytest.approx(est, rel=1e-8)
    assert [r[2] for r in rows] == pytest.approx(se, rel=1e-8)


def test_regression_badly_scaled_x_still_works():
    rng = np.random.default_rng(4)
    a, b = rng.uniform(1, 2, 20), rng.uniform(1, 2, 20)
    y = 3 + 2 * a - b + rng.normal(0, .1, 20)
    ref = sm.OLS(y, sm.add_constant(np.column_stack([a, b]))).fit()
    rows = basic.regression(y, [a * 1e-9, b * 1e9]).raw_rows("Coefficients")
    assert [r[3] for r in rows] == pytest.approx(list(ref.tvalues), abs=1e-7)
    yr = np.arange(2001.0, 2021)
    fit = sm.OLS(y, sm.add_constant(np.column_stack([yr - 2010, (yr - 2010) ** 2]))).fit()
    res = basic.regression(y, [yr, yr ** 2])
    assert res.raw_rows("Coefficients")[2][1] == pytest.approx(fit.params[2], rel=1e-7)
    assert res.raw_rows("Fit")[0][0] == pytest.approx(fit.rsquared, abs=1e-9)


# ------------------------------------------------------------------ 10. transformations, goodness of fit
def test_transform_names_values_it_cannot_transform():
    res = basic.transform([[4, -3, 9], [-2, 1, 0]], "sqrt")
    T = np.array(res.raw_rows("Transformed"), float).T
    assert np.isnan(T[0, 1]) and np.isnan(T[1, 0]) and T[0, 2] == pytest.approx(math.sqrt(9.5), abs=1e-12)
    note = _notes(res, "Warning")
    assert len(note) == 1 and "2 values" in note[0] and "square root" in note[0]
    note = _notes(basic.transform([[4, -1, 9]], "log"), "Warning")                      # log(0) is not a number
    assert "1 value " in note[0] and "log" in note[0]
    assert not _notes(basic.transform([[4, 0, 9]], "log"), "Warning")
    with pytest.raises(ValueError, match="None of the values"):
        basic.transform([[-4, -5]], "sqrt")


@pytest.mark.parametrize("ratio", [[9, 3, 0], [9, 3, -1]])
def test_goodness_of_fit_ratio_must_be_positive(ratio):
    with pytest.raises(ValueError, match="more than 0"):
        basic.chi_goodness([90, 30, 10], ratio)


# ------------------------------------------------------------------ 11. constant column; single values
def test_constant_column_normality_is_not_tested():
    x = [2.1, 3.3, 2.8, 4.0, 3.1, 2.2, 3.7, 2.9, 3.4]
    res = prism.column_stats([[0.1] * 9, x], ["flat", "ok"])
    row, ok = res.raw_rows("Normality")
    assert all(isinstance(c, str) and c.startswith("NA") for c in row[1:])
    assert ok[1] == pytest.approx(stats.shapiro(x).statistic, abs=1e-12)
    d = res.raw_rows("Descriptive")[0]
    assert d[9] == 0 and d[15] == d[16] == "NA"
    assert any("flat" in n and "could not be tested" in n for n in _notes(res))


def test_two_way_cell_of_one_value_shows_no_sd():
    nan = float("nan")
    cells = prism.two_way_anova([[1, 2, 4, nan], [3, 5, 6, 9]], 2).raw_rows("Cell means")
    assert cells[0][1] == "1.5000 ± 0.7071 (n=2)" and cells[0][2] == "4.0000 (n=1)"


# ------------------------------------------------------------------ 12. Tocher's method
# Vasconcelos et al. (2007), Pesq. agropec. bras. 42: 1421-1428, Table 2 (distances x 1000, upper triangle)
VASCONCELOS = """
1189 524 1055 1131 2083 1044 1915 1160 1524 1167 1740 988 1446 495 1429 1539 1897 1125 1765 1001 2367 1539 888 1578 1437 1312 1455 1287 1571
869 443 751 1412 356 1200 510 1333 1107 1399 951 1087 1155 869 916 1698 825 1201 903 2302 1005 1008 848 930 1699 1271 988 1091
777 930 1810 689 1735 857 1298 1039 1570 790 1320 533 1152 1184 1930 965 1409 791 2470 1194 726 1319 1146 1492 1450 1186 1268
407 1648 426 1523 356 1202 1178 1541 1082 993 1157 757 952 1715 1116 1307 1064 2321 1034 1169 1102 892 1744 1147 1099 1132
1843 674 1707 410 1103 1273 1457 1265 1208 1357 1095 1158 1676 1325 1520 1291 2197 1232 1365 1400 1049 1695 1197 1048 1259
1505 894 1603 1506 1363 1989 1361 1401 1922 1746 1164 1823 1543 1224 1365 2457 1182 1715 1427 1016 2168 1590 1831 884
1372 340 1153 983 1347 792 1138 1006 901 872 1588 903 1127 753 2187 942 853 826 902 1745 1219 1073 1009
1500 1816 1150 1844 1222 1612 1814 1694 1543 1580 1293 1695 1229 2221 1602 1576 1332 1371 1837 1698 1539 1354
1010 1120 1303 1031 1135 1238 996 900 1539 1120 1211 1028 2098 981 1119 1034 890 1784 1133 1044 1026
1311 1455 1307 1281 1598 1682 931 1564 1601 1134 1371 1985 917 1501 1591 804 1933 1097 1470 712
1748 452 1521 1148 1436 1412 1326 1267 1608 602 2041 1437 1088 1360 1148 1572 1485 1473 1123
1601 1998 1758 2207 1589 1877 1185 1658 1618 1892 1612 1362 1636 1724 1658 1783 844 1637
1413 809 1325 1217 1485 965 1350 180 2133 1228 674 1087 1095 1587 1436 1375 1053
1440 1063 815 1781 1431 1115 1363 2399 839 1527 1251 698 2037 685 1615 975
1387 1415 1964 951 1545 757 2471 1401 563 1338 1407 1532 1532 1419 1480
1159 2051 1529 1449 1256 2808 1237 1498 1153 1112 2296 1460 1781 1376
1837 1255 425 1170 2400 124 1279 1000 492 2119 1062 1474 539
1879 1975 1523 933 1869 1790 1603 1652 2159 1285 1876 1572
1365 901 2281 1277 645 1071 1341 1339 1520 836 1373
1279 2479 368 1325 1014 844 2351 1296 1707 720
2173 1181 590 948 1101 1669 1415 1400 1069
2415 2233 2200 2304 2377 1783 2120 2184
1272 1054 526 2128 1074 1518 532
1039 1370 1576 1539 1225 1341
1201 2243 1328 1567 1193
1932 938 1465 375
1972 1076 2009
1556 1058
1545
"""


def test_tocher_reproduces_the_published_worked_example():
    D = np.zeros((30, 30))
    D[np.triu_indices(30, 1)] = [int(v) / 1000 for v in VASCONCELOS.split()]
    D += D.T
    clusters, theta = multivariate.tocher(D)
    assert theta == 1.076
    figure1 = [[17, 23, 20, 30, 26, 14, 10, 7, 9, 4, 2, 5], [13, 21, 11, 24, 15, 3, 1, 19], [12, 29], [6, 8], [18, 22],
               [28], [25], [27], [16]]
    got = [[g + 1 for g in c] for c in clusters]
    assert got[:5] == [sorted(c) for c in figure1[:5]]
    assert sorted(got[5:]) == sorted(figure1[5:])                                # solitary genotypes, in any order


# ------------------------------------------------------------------ 13. further reference checks
def test_friedman_kendall_w_from_mean_spearman():
    Y = np.random.default_rng(8).normal(size=(6, 5))                            # W = (r̄ₛ(b − 1) + 1)/b without ties
    r = stats.spearmanr(Y).statistic
    rbar = r[np.triu_indices(5, 1)].mean()
    assert nonparametric.friedman(Y.tolist()).raw_rows("Result")[0][6] == pytest.approx((rbar * 4 + 1) / 5, abs=1e-10)


def test_column_stats_dagostino_k2():
    x = np.random.default_rng(9).gamma(3, 2, 30)
    row = prism.column_stats([x.tolist()]).raw_rows("Normality")[0]
    ref = stats.normaltest(x)
    assert row[4] == pytest.approx(ref.statistic, abs=1e-10) and row[5] == pytest.approx(ref.pvalue, abs=1e-10)


def test_hazard_ratio_is_the_observed_over_expected_ratio():
    """HR = (O1/E1)/(O2/E2) with 95% limits HR·exp(± z·√(1/E1 + 1/E2)); O and E from statsmodels' log-rank."""
    from statsmodels.duration.survfunc import survdiff
    rng = np.random.default_rng(12)
    t, e, g = rng.integers(1, 20, 40), rng.integers(0, 2, 40), np.repeat(["A", "B"], 20)
    res = prism.survival([(float(a), int(b), c) for a, b, c in zip(t, e, g)])
    chi, p = survdiff(t, e, g)
    assert res.raw("logrank")["chi"] == pytest.approx(chi, abs=1e-9) and res.raw("logrank")["p"] == pytest.approx(p, abs=1e-9)
    O = [e[g == k].sum() for k in "AB"]
    E = [sum(((t == u) & (e == 1)).sum() * ((t >= u) & (g == k)).sum() / (t >= u).sum() for u in set(t[e == 1]))
         for k in "AB"]
    hr = O[0] / E[0] / (O[1] / E[1])
    w = stats.norm.ppf(0.975) * math.sqrt(1 / E[0] + 1 / E[1])
    assert res.raw_rows("Hazard ratio")[0][1:] == pytest.approx([hr, hr * math.exp(-w), hr * math.exp(w)], abs=1e-9)


def test_two_way_intervals_and_percent_of_variation():
    rng = np.random.default_rng(14)
    Y = rng.normal(10, 2, (2, 3, 4)) + np.arange(3)[None, :, None]
    a, b, y = np.repeat([0, 1], 12), np.tile(np.repeat([0, 1, 2], 4), 2), Y.ravel()
    fit = sm.OLS.from_formula("y ~ C(a) * C(b)", {"y": y, "a": a, "b": b}).fit()
    d01 = fit.params.iloc[2]
    w01 = stats.t.ppf(0.975, 18) * fit.bse.iloc[2]
    res = prism.two_way_anova(Y.reshape(2, 12), 4, posthoc="fisher")
    aov = sm.stats.anova_lm(fit)
    sst = ((y - y.mean()) ** 2).sum()
    pct = [r[7] for r in res.raw_rows("ANOVA table")]
    assert pct == pytest.approx([aov.sum_sq["C(a):C(b)"] / sst * 100, aov.sum_sq["C(a)"] / sst * 100,
                                 aov.sum_sq["C(b)"] / sst * 100, aov.sum_sq["Residual"] / sst * 100], abs=1e-9)
    assert sum(pct) == pytest.approx(100, abs=1e-9)
    # first row: column level 1 v. 2 inside row 1, as a contrast of the fitted model
    row = res.raw_rows("Multiple comparisons")[0]
    assert [row[2], row[3], row[4]] == pytest.approx([-d01, -d01 - w01, -d01 + w01], abs=1e-9)
    diff = Y[0, 0].mean() - Y[0, 1].mean()
    tuk = prism.two_way_anova(Y.reshape(2, 12), 4, posthoc="tukey").raw_rows("Multiple comparisons")[0]
    h = stats.studentized_range.ppf(0.95, 3, 18) * math.sqrt(fit.mse_resid / 4)
    assert [tuk[3], tuk[4]] == pytest.approx([diff - h, diff + h], abs=1e-6)
    for name, adj in (("bonferroni", 0.05 / 3), ("sidak", 1 - 0.95 ** (1 / 3))):
        r = prism.two_way_anova(Y.reshape(2, 12), 4, posthoc=name).raw_rows("Multiple comparisons")[0]
        h = stats.t.ppf(1 - adj / 2, 18) * math.sqrt(2 * fit.mse_resid / 4)
        assert [r[3], r[4]] == pytest.approx([diff - h, diff + h], abs=1e-9)


def test_ec50_interval_from_the_analytic_jacobian():
    rg = load("ryegrass")
    xs = sorted(rg.conc.unique())
    res = prism.dose_response(xs, [rg[rg.conc == c].rootl.tolist() for c in xs])
    y = rg.rootl.to_numpy()
    pos = rg.conc.to_numpy() > 0
    lx = np.log10(np.where(pos, rg.conc, 1))
    B, T, L, H = res.raw("params")
    u = np.where(pos, 10 ** ((L - lx) * H), 0.0)                                 # Hill < 0: zero dose at Top
    ln = math.log(10)
    J = np.column_stack([1 - 1 / (1 + u), 1 / (1 + u), -(T - B) * u * ln * H / (1 + u) ** 2,
                         np.where(pos, -(T - B) * u * ln * (L - lx) / (1 + u) ** 2, 0)])
    r = y - (B + (T - B) / (1 + u))
    assert abs(J.T @ r).max() < 1e-4                                             # the fit is a stationary point
    se = math.sqrt(np.linalg.inv(J.T @ J)[2, 2] * (r @ r) / 20)
    row = next(v for v in res.raw_rows("Best-fit") if v[0] == "EC50")
    q = stats.t.ppf(0.975, 20)
    assert [row[1], row[3], row[4]] == pytest.approx([10 ** L, 10 ** (L - q * se), 10 ** (L + q * se)], abs=5e-5)


@pytest.mark.parametrize("method", [1, 2, 3, 4])
def test_diallel_p_values_and_components(method):
    """SCA and reciprocal p values, and the combining-ability F tests, from least squares on the plots."""
    rng = np.random.default_rng(20 + method)
    p, r = 5, 3
    cells = genetics._diallel_cells(p, method)
    Y = np.array([rng.normal(20, 2) + rng.normal(0, 1, r) for _ in cells])
    res = genetics.diallel([(i + 1, j + 1, list(v)) for (i, j), v in zip(cells, Y)], p, method)
    n = len(cells)
    resid = Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + Y.mean()
    dfe = (n - 1) * (r - 1)
    me = (resid ** 2).sum() / dfe / r
    m = Y.mean(axis=1)
    A = np.zeros((n, p))
    for k, (i, j) in enumerate(cells):
        A[k, i] += 1
        A[k, j] += 1
    pairs = [tuple(sorted(c)) for c in cells]
    S = np.array([[float(q == u) for u in sorted(set(pairs))] for q in pairs])
    proj = lambda X: X @ np.linalg.pinv(X)
    P0, Pg, Ps = np.full((n, n), 1 / n), proj(np.column_stack([np.ones(n), A])), proj(S)
    f = {"SCA": (m @ (Ps - Pg) @ m, S.shape[1] - p)}
    if method != 2:                                       # method 2: GCA is not orthogonal to the mean (own formula)
        f["GCA"] = (m @ (Pg - P0) @ m, p - 1)
    if method in (1, 3):
        f["Reciprocal"] = (m @ (np.eye(n) - Ps) @ m, p * (p - 1) // 2)
    table = {v[0]: v for v in res.raw_rows("Combining ability")}
    for src, (ss, df) in f.items():
        assert table[src][1] == df and table[src][2] == pytest.approx(ss, abs=1e-8)
        assert table[src][5] == pytest.approx(stats.f.sf(ss / df / me, df, dfe), abs=1e-9)
    idx = {c: k for k, c in enumerate(cells)}
    for row, (i, j) in zip(res.raw_rows("SCA effects"), [c for c in cells if c[0] < c[1]]):
        w = (Ps - Pg)[idx[i, j]]
        assert row[2] == pytest.approx(w @ m, abs=1e-9)
        assert row[3].p == pytest.approx(2 * stats.t.sf(abs(w @ m) / math.sqrt(me * w @ w), dfe), abs=1e-9)
    names = [v[0] for v in res.raw_rows("SCA effects")]
    assert len(names) == p * (p - 1) // 2 + (p if method in (1, 2) else 0)       # selfs once, after the crosses
    if method in (1, 3):
        for row, (i, j) in zip(res.raw_rows("Reciprocal effects"), [c for c in cells if c[0] < c[1]]):
            d = (m[idx[i, j]] - m[idx[j, i]]) / 2
            assert row[3] == pytest.approx(d, abs=1e-10)
            assert row[4].p == pytest.approx(2 * stats.t.sf(abs(d) / math.sqrt(me / 2), dfe), abs=1e-9)
    else:
        Mg, Ms = table["GCA"][3], table["SCA"][3]
        comp = [v[1] for v in res.raw_rows("Variance components")]
        assert comp[:2] == pytest.approx([(Mg - Ms) / (p + 2 if method == 2 else p - 2), Ms - me], abs=1e-9)


def test_diallel_method_2_gca_ss_griffing_formula():
    x = np.random.default_rng(30).normal(20, 2, (5, 5))
    x = np.triu(x) + np.triu(x, 1).T
    res = genetics.diallel([(i + 1, j + 1, [x[i, j] - .1 * (i + 1), x[i, j] + .1 * (i + 1)]) for i in range(5)
                            for j in range(i, 5)], 5, 2)
    tot = np.triu(x).sum()
    want = (sum((x[i].sum() + x[i, i]) ** 2 for i in range(5)) - 4 / 5 * tot ** 2) / 7      # Σ(Xᵢ. + xᵢᵢ)² − 4X²../p
    assert res.raw("ss")["gca"] == pytest.approx(want, abs=1e-8)


def test_thesis_set_genetics_equal_stand_alone_and_an_independent_calculation():
    rng = np.random.default_rng(40)
    g, r, chars = 8, 3, ["Height", "Tillers", "Yield"]
    base = rng.normal(0, 2, (g, 1, 3)) @ np.array([[1, .4, .5], [0, 1, .3], [0, 0, 1]])
    Y = (base + rng.normal(0, .7, (g, r, 3)) + [90, 12, 40]).round(2)            # genotype x replication x character
    text = "Genotype\tReplication\t" + "\t".join(chars) + "\n" + "\n".join(
        f"G{i + 1}\tR{j + 1}\t" + "\t".join(f"{v:.2f}" for v in Y[i, j]) for j in range(r) for i in range(g))
    res = thesis.thesis_set(text)
    blocks = [Y[:, :, k].tolist() for k in range(3)]
    corr = genetics.genetic_correlations(blocks, chars)
    alone = {"2. Genetic parameters": genetics.genetic_parameters(blocks, chars), "3. Correlations": corr,
             "4. Path analysis (genotypic)": genetics.path_analysis(corr.raw("Rg"), chars),
             "4. Path analysis (phenotypic)": genetics.path_analysis(corr.raw("Rp"), chars)}
    for part, one in alone.items():
        mine = [s["_raw"] for s in res.sections if s["type"] == "table" and s["heading"].startswith(part + " — ")]
        assert mine == [s["_raw"] for s in one.sections if s["type"] == "table"] and mine
    # independent: mean squares and products from projections
    c = Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + Y.mean(axis=(0, 1))
    E = np.einsum("ijk,ijl->kl", c, c) / ((g - 1) * (r - 1))
    G = np.cov(Y.mean(axis=1).T) - E / r
    P = G + E
    cor = lambda V: V / np.sqrt(np.outer(np.diag(V), np.diag(V)))
    assert np.allclose(res.raw("3. Correlations:Rg"), cor(G), atol=1e-9)
    assert np.allclose(res.raw("3. Correlations:Rp"), cor(P), atol=1e-9)
    for lvl, V in (("genotypic", G), ("phenotypic", P)):
        R = cor(V)
        assert res.raw(f"4. Path analysis ({lvl}):P") == pytest.approx(list(np.linalg.solve(R[:2, :2], R[:2, 2])), abs=1e-8)
    for k, row in enumerate(res.raw("2. Genetic parameters:rows")):
        h2 = G[k, k] / P[k, k]
        mean = Y[..., k].mean()
        assert row[4:] == pytest.approx([G[k, k], E[k, k], P[k, k], math.sqrt(G[k, k]) / mean * 100,
                                         math.sqrt(P[k, k]) / mean * 100, h2 * 100, 2.06 * math.sqrt(P[k, k]) * h2,
                                         2.06 * math.sqrt(P[k, k]) * h2 / mean * 100], abs=1e-9)
