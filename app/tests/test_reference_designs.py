"""Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and the RBD relative efficiency
(Gomez & Gomez 1984, ch. 2-3) with the formulas coded here from scratch and t quantiles from scipy.
Unrounded engine values, abs <= 5e-5 or tighter."""
import math
import re

import numpy as np
import pytest
from scipy import stats

from opstat_engine import designs

RNG = np.random.default_rng(7)
T = lambda a, df: stats.t.ppf(1 - a / 2, df)


def _se_rows(res):
    return {r[0]: r for r in res.raw_rows("SE and C.D.")}


def _expect(row, sem, sed, cd5, cd1, df):
    assert row[1] == pytest.approx(sem, abs=1e-10) and row[2] == pytest.approx(sed, abs=1e-10)
    assert row[3] == pytest.approx(cd5, abs=1e-10) and row[4] == pytest.approx(cd1, abs=1e-10)
    assert row[5] == df or row[5] == "weighted t"


def _plain(row, E, n, df):
    sed = math.sqrt(2 * E / n)
    _expect(row, math.sqrt(E / n), sed, T(0.05, df) * sed, T(0.01, df) * sed, df)


def _weighted(row, terms, n):
    """terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w E)."""
    sed = math.sqrt(2 * sum(w * e for w, e, _ in terms) / n)
    out = []
    for a in (0.05, 0.01):
        tw = sum(w * e * T(a, d) for w, e, d in terms) / sum(w * e for w, e, _ in terms)
        out.append(tw * sed)
    _expect(row, sed / math.sqrt(2), sed, out[0], out[1], "weighted t")


# ------------------------------------------------------------------ CRD, RBD, Latin square
def test_crd_equal_replication():
    t, r = 5, 4
    Y = RNG.normal(20, 3, (t, r))
    res = designs.crd(Y.tolist())
    mse = ((Y - Y.mean(axis=1, keepdims=True)) ** 2).sum() / (t * (r - 1))
    _plain(_se_rows(res)["Treatments"], mse, r, t * (r - 1))
    assert res.raw_rows("General")[0][1] == pytest.approx(math.sqrt(mse) / Y.mean() * 100, abs=1e-10)


def test_crd_unequal_replication_pairwise_cd():
    sizes = [3, 5, 4, 6]
    groups = [RNG.normal(10 + i, 2, n) for i, n in enumerate(sizes)]
    res = designs.crd([g.tolist() for g in groups])
    dfe = sum(sizes) - len(sizes)
    mse = sum(((g - g.mean()) ** 2).sum() for g in groups) / dfe
    rows = res.raw_rows("Pairwise SE(d)")
    k = 0
    for i in range(4):
        for j in range(i + 1, 4):
            sed = math.sqrt(mse * (1 / sizes[i] + 1 / sizes[j]))
            r_ = rows[k]
            assert r_[1] == pytest.approx(sed, abs=1e-10) and r_[2] == pytest.approx(T(0.05, dfe) * sed, abs=1e-10)
            assert r_[3] == pytest.approx(T(0.01, dfe) * sed, abs=1e-10)
            assert r_[4] == pytest.approx(abs(groups[i].mean() - groups[j].mean()), abs=1e-12)
            k += 1
    for (nm, k_, m, se) , n in zip(res.raw_rows("Treatment means"), sizes):
        assert se == pytest.approx(math.sqrt(mse / n), abs=1e-10)


def test_rbd_se_cd_and_relative_efficiency():
    t, r = 6, 4
    Y = RNG.normal(30, 4, (t, r)) + np.arange(t)[:, None] * 1.5 + np.arange(r)[None, :] * 2.0
    res = designs.rbd(Y.tolist())
    resid = Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + Y.mean()
    dfe = (t - 1) * (r - 1)
    mse = (resid ** 2).sum() / dfe
    msr = t * ((Y.mean(axis=0) - Y.mean()) ** 2).sum() / (r - 1)
    _plain(_se_rows(res)["Treatments"], mse, r, dfe)
    # Gomez & Gomez: RE(RBD vs CRD) = [(r-1) E_b + r (t-1) E_e] / [(rt-1) E_e] x 100
    re_ = ((r - 1) * msr + r * (t - 1) * mse) / ((r * t - 1) * mse) * 100
    note = next(s["text"] for s in res.sections if s["type"] == "note" and "Relative efficiency" in s["text"])
    assert float(re.search(r"= ([\d.]+) %", note).group(1)) == pytest.approx(re_, abs=5e-5)
    assert re.search(r"= \d+\.\d{4} %", note)                             # four decimals shown


def test_latin_square_se_cd():
    m = 5
    L = np.array([[(i + j) % m for j in range(m)] for i in range(m)])
    Y = RNG.normal(50, 5, (m, m)) + L * 2.0
    res = designs.latin_square(Y.tolist(), [[chr(65 + v) for v in row] for row in L])
    tm = np.array([Y[L == k].mean() for k in range(m)])
    resid = Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) - tm[L] + 2 * Y.mean()
    dfe = (m - 1) * (m - 2)
    mse = (resid ** 2).sum() / dfe
    _plain(_se_rows(res)["Treatments"], mse, m, dfe)


# ------------------------------------------------------------------ split, strip and split-split plots
def test_split_plot_se_cd_and_weighted_t():
    a, b, r = 3, 4, 4
    Y = RNG.normal(40, 5, (a * b, r))
    res = designs.split_plot(Y.tolist(), a, b, ("A", "B"), method="none")
    Ea, Eb = res.raw("Ea"), res.raw("Eb")
    dfa, dfb = (r - 1) * (a - 1), a * (b - 1) * (r - 1)
    rows = list(_se_rows(res).values())
    _plain(rows[0], Ea, r * b, dfa)
    _plain(rows[1], Eb, r * a, dfb)
    _plain(rows[2], Eb, r, dfb)
    _weighted(rows[3], [(b - 1, Eb, dfb), (1, Ea, dfa)], r * b)


def test_strip_plot_se_cd_and_weighted_t():
    a, b, r = 3, 4, 3
    Y = RNG.normal(40, 5, (a * b, r))
    res = designs.strip_plot(Y.tolist(), a, b, ("A", "B"), method="none")
    Ea, Eb, Ec = res.raw("E")
    dfa, dfb, dfc = (r - 1) * (a - 1), (r - 1) * (b - 1), (r - 1) * (a - 1) * (b - 1)
    rows = list(_se_rows(res).values())
    _plain(rows[0], Ea, r * b, dfa)
    _plain(rows[1], Eb, r * a, dfb)
    _weighted(rows[2], [(a - 1, Ec, dfc), (1, Eb, dfb)], r * a)
    _weighted(rows[3], [(b - 1, Ec, dfc), (1, Ea, dfa)], r * b)


def test_split_split_plot_se_cd_and_weighted_t():
    a, b, c, r = 2, 3, 3, 3
    Y = RNG.normal(40, 5, (a * b * c, r))
    res = designs.split_split_plot(Y.tolist(), a, b, c, ("A", "B", "C"), method="none")
    Ea, Eb, Ec = res.raw("E")
    dfa, dfb, dfc = (r - 1) * (a - 1), a * (r - 1) * (b - 1), a * b * (r - 1) * (c - 1)
    R = list(_se_rows(res).values())
    _plain(R[0], Ea, r * b * c, dfa)
    _plain(R[1], Eb, r * a * c, dfb)
    _plain(R[2], Ec, r * a * b, dfc)
    _plain(R[3], Eb, r * c, dfb)
    _weighted(R[4], [(b - 1, Eb, dfb), (1, Ea, dfa)], r * b * c)
    _plain(R[5], Ec, r * b, dfc)
    _weighted(R[6], [(c - 1, Ec, dfc), (1, Ea, dfa)], r * b * c)
    _plain(R[7], Ec, r * a, dfc)
    _weighted(R[8], [(c - 1, Ec, dfc), (1, Eb, dfb)], r * a * c)
    _plain(R[9], Ec, r, dfc)
    _weighted(R[10], [(c - 1, Ec, dfc), (1, Eb, dfb)], r * c)
    _weighted(R[11], [(b * (c - 1), Ec, dfc), (b - 1, Eb, dfb), (1, Ea, dfa)], r * b * c)
