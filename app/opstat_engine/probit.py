"""Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis").

Maximum-likelihood probit regression of the response proportion on log10(dose) (or dose), fitted by
Fisher scoring with working probits; optional Abbott's correction for control (natural) mortality;
LD50 / LD90 with 95% fiducial limits by Fieller's theorem; heterogeneity χ² and factor.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .common import Result, sig_mark

Z90 = float(stats.norm.ppf(0.90))


def _fit(x: np.ndarray, n: np.ndarray, r: np.ndarray, tol: float = 1e-12, max_iter: int = 100):
    """ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, the
    information matrix and the final expected proportions."""
    p_obs = r / n
    # starting values: weighted LS on empirical NEDs (proportions clipped away from 0 and 1)
    y0 = stats.norm.ppf(np.clip(p_obs, 0.5 / n.max(), 1 - 0.5 / n.max()))
    b, a = np.polyfit(x, y0, 1, w=np.sqrt(n))
    for _ in range(max_iter):
        eta = a + b * x
        P = np.clip(stats.norm.cdf(eta), 1e-15, 1 - 1e-15)
        Z = stats.norm.pdf(eta)
        w = n * Z ** 2 / (P * (1 - P))
        y = eta + (p_obs - P) / Z                       # working probit (NED scale)
        X = np.column_stack([np.ones_like(x), x])
        info = X.T @ (w[:, None] * X)
        a_new, b_new = np.linalg.solve(info, X.T @ (w * y))
        done = abs(a_new - a) + abs(b_new - b) < tol * (1 + abs(a) + abs(b))
        a, b = a_new, b_new
        if not np.isfinite(a) or not np.isfinite(b) or abs(b) > 1e6:
            break
        if done:
            eta = a + b * x
            P = stats.norm.cdf(eta)
            Z = stats.norm.pdf(eta)
            w = n * Z ** 2 / (P * (1 - P))
            info = X.T @ (w[:, None] * X)
            return a, b, info, P
    raise ValueError("The probit fit did not converge — the responses probably jump from 0% to 100% "
                     "between two doses (no partial responses). Add intermediate doses.")


def _fieller(a: float, b: float, V: np.ndarray, z: float, tq: float):
    """Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x)."""
    c = a - z
    A = b * b - tq * tq * V[1, 1]
    B = 2 * (b * c - tq * tq * V[0, 1])
    C = c * c - tq * tq * V[0, 0]
    disc = B * B - 4 * A * C
    g = tq * tq * V[1, 1] / (b * b)
    if A <= 0 or disc < 0:
        return float("nan"), float("nan"), g
    lo, hi = sorted([(-B - math.sqrt(disc)) / (2 * A), (-B + math.sqrt(disc)) / (2 * A)])
    return lo, hi, g


def probit(rows: list[list[float]], control: tuple[float, float] | None = None, log_dose: bool = True) -> Result:
    """rows: dose, number exposed, number responding. control: (exposed, responding) at zero dose."""
    D = np.asarray(rows, float)
    if D.shape[1] != 3:
        raise ValueError("Each row needs exactly three values: dose, number exposed, number responding.")
    dose, n, r = D[:, 0], D[:, 1], D[:, 2]
    k = len(dose)
    if k < 3:
        raise ValueError("Probit analysis needs at least three dose levels.")
    if (n <= 0).any() or (r < 0).any() or (r > n).any():
        raise ValueError("Number exposed must be positive and number responding must be between 0 and the number exposed.")
    if log_dose and (dose <= 0).any():
        raise ValueError("Doses must be positive for log10 transformation. Enter the untreated control "
                         "separately in the 'Control' field.")
    if len(set(dose)) < 2:
        raise ValueError("At least two different doses are needed.")
    x = np.log10(dose) if log_dose else dose.copy()
    xlab = "log10(dose)" if log_dose else "dose"
    C = 0.0
    if control is not None:
        cn, cr = control
        if cn <= 0 or cr < 0 or cr >= cn:
            raise ValueError("Control: number exposed must be positive and responders fewer than exposed.")
        C = cr / cn
    p_obs = r / n
    p_cor = np.clip((p_obs - C) / (1 - C), 0, 1)        # Abbott (1925)
    r_cor = p_cor * n
    if (r_cor <= 0).all() or (r_cor >= n).all():
        raise ValueError("All (corrected) responses are 0% or all are 100%; no dose-response can be estimated.")
    a, b, info, P = _fit(x, n, r_cor)
    if b == 0:
        raise ValueError("The fitted slope is zero; there is no dose-response.")
    V0 = np.linalg.inv(info)
    exp_r = n * P
    chi = float(((r_cor - exp_r) ** 2 / (n * P * (1 - P))).sum())
    df = k - 2
    p_het = float(stats.chi2.sf(chi, df))
    hetero = p_het < 0.05
    h = chi / df if hetero else 1.0
    V = V0 * h
    tq = float(stats.t.ppf(0.975, df)) if hetero else float(stats.norm.ppf(0.975))
    se_a, se_b = math.sqrt(V[0, 0]), math.sqrt(V[1, 1])

    res = Result("Probit Analysis (Finney, maximum likelihood)")
    emp = ["NA" if pc <= 0 or pc >= 1 else float(stats.norm.ppf(pc)) + 5 for pc in p_cor]
    res.table("Data and fit", ["Dose", xlab, "Exposed (n)", "Responded (r)", "Observed %",
                               "Corrected %" if control is not None else "Response %", "Empirical probit",
                               "Expected probit", "Expected responders", "(r − nP)² / nP(1−P)"],
              [[dose[i], x[i], n[i], r[i], p_obs[i] * 100, p_cor[i] * 100, emp[i], a + 5 + b * x[i], exp_r[i],
                (r_cor[i] - exp_r[i]) ** 2 / (n[i] * P[i] * (1 - P[i]))] for i in range(k)])
    zb = b / se_b
    pb = float(2 * (stats.t.sf(abs(zb), df) if hetero else stats.norm.sf(abs(zb))))
    res.table("Probit regression (Y = probit = NED + 5)", ["Parameter", "Estimate", "SE", "z / t", "p-value", "Sig."],
              [["Intercept a (probit scale)", a + 5, se_a, None, None, None],
               [f"Slope b (per unit {xlab})", b, se_b, zb, pb, sig_mark(pb)]])
    res.note(f"Y = {a + 5:.4f} + {b:.4f}·x, where x = {xlab} and Y is the probit (normal equivalent deviate + 5).",
             "Regression equation")
    res.table("Heterogeneity (goodness of fit)", ["χ²", "df", "p-value", "Sig.", "Heterogeneity factor"],
              [[chi, df, p_het, sig_mark(p_het), chi / df]])

    def back(v):
        if math.isnan(v) or (log_dose and abs(v) > 300):
            return "NA"
        return 10 ** v if log_dose else v
    rows_ld = []
    lethal = {}
    for lab, z in (("50", 0.0), ("90", Z90)):
        m = (z - a) / b
        lo, hi, g = _fieller(a, b, V, z, tq)
        row = [f"LD{lab} / LC{lab}", back(m), back(lo), back(hi)]
        if log_dose:
            row += [m, "NA" if math.isnan(lo) else lo, "NA" if math.isnan(hi) else hi]
        rows_ld.append(row + [g])
        lethal[lab] = (m, lo, hi, g)
    res.table("Lethal doses with 95% fiducial limits (Fieller)",
              ["Estimate", "Dose", "Lower limit", "Upper limit"]
              + (["log10 dose", "Lower (log10)", "Upper (log10)"] if log_dose else []) + ["g"], rows_ld)
    notes = (f"Fitted by maximum likelihood (Fisher scoring on working probits; {k} doses). "
             "LD50 = antilog of m = (5 − a)/b on the probit scale; LD90 uses probit 6.2816. Fiducial limits solve "
             "(a + b·x − Y)² = t²·Var(a + b·x) (Fieller's theorem); g = t²·V(b)/b² should be well below 1 "
             "(g > 0.5 gives very wide limits; g ≥ 1 gives none). ")
    if control is not None:
        notes += (f"Control response {C * 100:.2f}% removed with Abbott's formula p' = (p − C)/(1 − C); the fit uses "
                  "corrected numbers responding (n·p'). ")
    if hetero:
        notes += (f"Heterogeneity is significant (p = {p_het:.4f}): variances are multiplied by the heterogeneity "
                  f"factor h = χ²/df = {h:.4f} and t on {df} df replaces the normal deviate 1.96.")
    else:
        notes += "Heterogeneity is not significant, so the normal deviate 1.96 is used for the limits."
    res.note(notes)
    if any(lethal[l][3] >= 1 for l in lethal):
        res.note("g ≥ 1: the slope is not significantly different from zero at 5%, so finite fiducial limits do "
                 "not exist (shown as NA).", "Warning")
    res.data("a", a)
    res.data("b", b)
    res.data("V", V.tolist())
    res.data("chi", chi)
    res.data("ld", lethal)
    return res
