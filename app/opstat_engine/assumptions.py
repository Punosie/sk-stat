"""Assumption checks for the main design analyses: normality of the residuals (Shapiro-Wilk) and equality of
variances across treatments (Levene with median centring = Brown-Forsythe, and Bartlett), plus Tukey's
one-degree-of-freedom test for non-additivity in a randomized block design.

Residual = observation - fitted value of the design's additive model. The table is inserted straight after the
ANOVA; the UI reads its "Verdict" column to offer a transformation or a non-parametric test."""
from __future__ import annotations

import warnings

import numpy as np
from scipy import stats

from .common import Result

ASSUMPTION_HEADING = "Assumption checks"
ASSUMPTION_COLS = ["Test", "Statistic", "p", "Verdict"]
ASSUMPTION_NOTE = ("Levene and Bartlett are computed on the raw observations grouped by treatment, not on the residuals "
                   "(Shapiro-Wilk uses the residuals). These checks guide, they don't decide; with few replications "
                   "tests have low power.")


def _verdict(p: float) -> str:
    if p is None or not np.isfinite(p):
        return "Not available"
    return "OK at 5%" if p >= 0.05 else "Check"


def _safe(fn, *args, **kw):
    """(statistic, p) or (nan, nan) when the test cannot be computed (too few or constant values)."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = fn(*args, **kw)
        s, p = float(r[0]), float(r[1])
        if np.isfinite(s) and s <= 0 and np.isnan(p):
            p = 1.0                                    # equal variances: SciPy gives no p for a statistic of -1e-17
        return (s, p) if np.isfinite(s) and np.isfinite(p) else (float("nan"), float("nan"))
    except (ValueError, ZeroDivisionError, FloatingPointError):
        return float("nan"), float("nan")


def tukey_nonadditivity(Y: np.ndarray):
    """Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks table.
    SS_N = (sum_ij y_ij a_i b_j)^2 / (sum a_i^2 sum b_j^2), a_i, b_j = row / column mean deviations;
    F = SS_N / ((SS_E - SS_N) / (dfe - 1)) on (1, dfe - 1) df. Returns (F, p) or (nan, nan)."""
    t, r = Y.shape
    dfe = (t - 1) * (r - 1)
    if dfe < 2:
        return float("nan"), float("nan")
    gm = Y.mean()
    a = Y.mean(axis=1) - gm
    b = Y.mean(axis=0) - gm
    resid = Y - gm - a[:, None] - b[None, :]
    sse = float((resid ** 2).sum())
    denom = float((a ** 2).sum() * (b ** 2).sum())
    if denom <= 0:
        return float("nan"), float("nan")
    ssn = float((Y * a[:, None] * b[None, :]).sum()) ** 2 / denom
    rest = sse - ssn
    if rest <= 1e-12 * max(sse, 1.0):
        return float("nan"), float("nan")
    f = ssn / (rest / (dfe - 1))
    return f, float(stats.f.sf(f, 1, dfe - 1))


def compute_checks(resid, groups, nonadditivity: tuple[float, float] | None = None):
    """Rows [test, statistic, p, verdict] for residuals (any shape) and observations grouped by treatment."""
    resid = np.asarray(resid, float).ravel()
    groups = [np.asarray(g, float).ravel() for g in groups]
    # differences this small are how the numbers are stored, not variation in the data
    noise = 8 * np.finfo(float).eps * max((float(np.abs(g).max()) for g in groups if g.size), default=0.0)
    rows = []
    w, p = _safe(stats.shapiro, resid) if resid.size >= 3 else (float("nan"), float("nan"))
    rows.append(["Shapiro-Wilk W (normality of residuals)", w, p, _verdict(p)])
    # with two replications both values are equally far from their median: Levene has nothing to compare
    spread = [np.ptp(np.abs(g - np.median(g))) for g in groups if g.size]
    if len(groups) >= 2 and max(spread, default=0.0) > noise:
        f, p = _safe(stats.levene, *groups, center="median")
    else:
        f, p = float("nan"), float("nan")
    rows.append(["Levene F, median-centred (equal variances across treatments)", f, p, _verdict(p)])
    if len(groups) >= 2 and all(len(g) >= 2 and np.ptp(g) > noise for g in groups):   # log(0) otherwise
        k, p = _safe(stats.bartlett, *groups)
    else:
        k, p = float("nan"), float("nan")
    rows.append(["Bartlett chi-square (equal variances across treatments)", k, p, _verdict(p)])
    if nonadditivity is not None:
        rows.append(["Tukey F (non-additivity of treatments and blocks)", nonadditivity[0], nonadditivity[1],
                     _verdict(nonadditivity[1])])
    return rows


def add_assumption_checks(res: Result, resid, groups, nonadditivity=None, note: str | None = None) -> None:
    """Insert the 'Assumption checks' table (and its note) right after the (pooled) ANOVA table of `res`."""
    rows = compute_checks(resid, groups, nonadditivity)
    before = len(res.sections)
    res.table(ASSUMPTION_HEADING, ASSUMPTION_COLS, rows)
    res.note((note + " " if note else "") + ASSUMPTION_NOTE)
    new = res.sections[before:]
    del res.sections[before:]
    at = next((i for i, s in enumerate(res.sections) if s["type"] == "table" and s["heading"] in ("ANOVA", "Pooled ANOVA")), None)
    at = len(res.sections) if at is None else at + 1
    res.sections[at:at] = new
