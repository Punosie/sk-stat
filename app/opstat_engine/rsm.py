"""Response surface methodology for two factors (e.g. N and P fertilizer rates): full second-order model,
ANOVA with lack of fit, canonical analysis of the stationary point, the best point inside the tested region,
the economic optimum, and a 3D surface for the UI."""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .common import Result, sig_mark


def _design(x1, x2):
    return np.column_stack([np.ones_like(x1), x1, x2, x1 ** 2, x2 ** 2, x1 * x2])


def _fit(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ beta
    return beta, float(r @ r)


def _box_max(a, use_interior: bool):
    """Maximum of a₀ + a₁z₁ + a₂z₂ + a₁₁z₁² + a₂₂z₂² + a₁₂z₁z₂ on −1 ≤ z ≤ 1, exactly: the stationary point when it is
    inside, the stationary point of every edge, and the corners. Returns (z₁, z₂, value)."""
    a0, a1, a2, a11, a22, a12 = a
    pts = []
    if use_interior:
        z = np.linalg.solve([[2 * a11, a12], [a12, 2 * a22]], [-a1, -a2])
        if np.abs(z).max() <= 1:
            pts.append((float(z[0]), float(z[1])))
    for e in (-1.0, 1.0):
        if a22 < 0 and abs(a2 + a12 * e) <= -2 * a22:
            pts.append((e, -(a2 + a12 * e) / (2 * a22)))
        if a11 < 0 and abs(a1 + a12 * e) <= -2 * a11:
            pts.append((-(a1 + a12 * e) / (2 * a11), e))
    pts += [(-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)]
    val = [a0 + a1 * u + a2 * v + a11 * u * u + a22 * v * v + a12 * u * v for u, v in pts]
    k = int(np.argmax(val))
    return (*pts[k], float(val[k]))


def response_surface(rows: list[list[float]], names=("X1", "X2"), response: str = "Response",
                     price: float | None = None, costs: tuple[float, float] | None = None) -> Result:
    """rows: x1, x2, y per observation (replicated design points allowed)."""
    D = np.asarray(rows, float)
    if D.ndim != 2 or D.shape[1] != 3:
        raise ValueError("Each row needs three values: level of factor 1, level of factor 2, response.")
    if not np.isfinite(D).all():
        raise ValueError("All values must be numbers; remove rows with missing observations.")
    x1, x2, y = D[:, 0], D[:, 1], D[:, 2]
    n = len(y)
    pts = {(a, b) for a, b in zip(x1, x2)}
    if len(set(x1)) < 3 or len(set(x2)) < 3:
        raise ValueError("Each factor needs at least three levels to fit curvature (a quadratic surface).")
    if len(pts) < 6 or n < 7:
        raise ValueError("A second-order model needs at least 6 different design points and 7 observations.")
    A, B = names
    # fitted in coded units (−1 to 1 over the tested levels), so the size of the levels does not matter
    lo1, hi1, lo2, hi2 = (float(v) for v in (x1.min(), x1.max(), x2.min(), x2.max()))
    c1_, h1 = (lo1 + hi1) / 2, (hi1 - lo1) / 2
    c2_, h2 = (lo2 + hi2) / 2, (hi2 - lo2) / 2
    X = _design((x1 - c1_) / h1, (x2 - c2_) / h2)
    if np.linalg.matrix_rank(X, tol=1e-9 * math.sqrt(n)) < 6:
        raise ValueError("The tested combinations cannot separate the six terms of the quadratic surface (for example "
                         "all points lie on one circle or on two lines). Add other combinations of the two factors.")
    coded, sse = _fit(X, y)
    # original-unit coefficients = T · coded coefficients
    T = np.zeros((6, 6))
    T[0] = [1, -c1_ / h1, -c2_ / h2, (c1_ / h1) ** 2, (c2_ / h2) ** 2, c1_ * c2_ / (h1 * h2)]
    T[1, [1, 3, 5]] = 1 / h1, -2 * c1_ / h1 ** 2, -c2_ / (h1 * h2)
    T[2, [2, 4, 5]] = 1 / h2, -2 * c2_ / h2 ** 2, -c1_ / (h1 * h2)
    T[3, 3], T[4, 4], T[5, 5] = 1 / h1 ** 2, 1 / h2 ** 2, 1 / (h1 * h2)
    beta = T @ coded
    dfe = n - 6
    mse = sse / dfe
    sst = float(((y - y.mean()) ** 2).sum())
    cov = mse * T @ np.linalg.inv(X.T @ X) @ T.T
    se = np.sqrt(np.diag(cov))
    tv = beta / se
    pv = 2 * stats.t.sf(np.abs(tv), dfe)
    res = Result(f"Response Surface Analysis — {response} vs {A} and {B}")
    labels = ["Intercept", A, B, f"{A}²", f"{B}²", f"{A} × {B}"]
    res.table("Second-order model coefficients (original units)", ["Term", "Estimate", "SE", "t", "p-value", "Sig."],
              [[lab, b, s, t, p, sig_mark(p)] for lab, b, s, t, p in zip(labels, beta, se, tv, pv)])
    eq = (f"{response} = {beta[0]:.6g} {beta[1]:+.6g}·{A} {beta[2]:+.6g}·{B} {beta[3]:+.6g}·{A}² "
          f"{beta[4]:+.6g}·{B}² {beta[5]:+.6g}·{A}·{B}")
    res.note(eq, "Fitted equation")
    # sequential sums of squares: linear, quadratic, cross-product
    ss_lin = sst - _fit(X[:, :3], y)[1]
    ss_quad = _fit(X[:, :3], y)[1] - _fit(X[:, :5], y)[1]
    ss_cross = _fit(X[:, :5], y)[1] - sse
    rows_a = []
    for src, ss, df in (("Linear", ss_lin, 2), ("Quadratic", ss_quad, 2), ("Cross-product", ss_cross, 1)):
        F = (ss / df) / mse
        p = float(stats.f.sf(F, df, dfe))
        rows_a.append([src, df, ss, ss / df, F, p, sig_mark(p)])
    Freg = ((sst - sse) / 5) / mse
    preg = float(stats.f.sf(Freg, 5, dfe))
    rows_a.insert(0, ["Regression (total)", 5, sst - sse, (sst - sse) / 5, Freg, preg, sig_mark(preg)])
    rows_a.append(["Residual", dfe, sse, mse, None, None, None])
    # lack of fit against pure error when design points are replicated
    cells = {}
    for a, b, v in zip(x1, x2, y):
        cells.setdefault((a, b), []).append(v)
    df_pe = n - len(cells)
    lof = None
    if df_pe > 0 and len(cells) > 6:
        ss_pe = float(sum(((np.asarray(v) - np.mean(v)) ** 2).sum() for v in cells.values()))
        ss_lof = sse - ss_pe
        df_lof = len(cells) - 6
        F = (ss_lof / df_lof) / (ss_pe / df_pe) if ss_pe > 0 else float("nan")
        p = float(stats.f.sf(F, df_lof, df_pe)) if ss_pe > 0 else float("nan")
        lof = (ss_lof, df_lof, F, p)
        rows_a += [["   Lack of fit", df_lof, ss_lof, ss_lof / df_lof, F, p, sig_mark(p)],
                   ["   Pure error", df_pe, ss_pe, ss_pe / df_pe, None, None, None]]
    rows_a.append(["Total", n - 1, sst, None, None, None, None])
    res.table("ANOVA of the response surface", ["Source", "df", "SS", "MS", "F", "p-value", "Sig."], rows_a)
    r2 = 1 - sse / sst
    res.table("Fit", ["R²", "Adjusted R²", "Root MSE", "Observations", "Design points"],
              [[r2, 1 - (1 - r2) * (n - 1) / dfe, math.sqrt(mse), n, len(cells)]])

    # canonical analysis: gradient b + 2·Bm·x = 0
    Bm = np.array([[beta[3], beta[5] / 2], [beta[5] / 2, beta[4]]])
    eig = np.linalg.eigvalsh(Bm)
    # judged on the coded surface, where both factors run from −1 to 1: a curvature that is only rounding noise next
    # to the other one (or to the response) means a ridge
    Bc = np.array([[coded[3], coded[5] / 2], [coded[5] / 2, coded[4]]])
    ec = np.linalg.eigvalsh(Bc)
    ridge = np.abs(ec).min() <= max(1e-9 * np.abs(ec).max(), 1e-12 * np.abs(y).max())
    peak, trough = bool((ec < 0).all()), bool((ec > 0).all())
    stat_rows = []
    if not ridge:
        zs = np.linalg.solve(Bc, -coded[1:3] / 2)
        xs = [float(c1_ + h1 * zs[0]), float(c2_ + h2 * zs[1])]
        ys = float((_design(zs[:1], zs[1:]) @ coded)[0])
        nature = "maximum" if peak else "minimum" if trough else "saddle point"
        inside = np.abs(zs).max() <= 1
        stat_rows.append(["Stationary point", xs[0], xs[1], ys, nature, "Yes" if inside else "No (extrapolated)"])
        res.data("stationary", [xs[0], xs[1], ys])
    else:
        nature = "ridge (no unique stationary point)"
        stat_rows.append(["Stationary point", "NA", "NA", "NA", nature, "NA"])
    # best predicted response inside the tested region
    z1, z2, top = _box_max(coded, not ridge)
    best = (c1_ + h1 * z1, c2_ + h2 * z2, top)
    stat_rows.append(["Highest predicted response within tested levels", best[0], best[1], best[2], "", "Yes"])
    econ = None
    if price and costs:
        c1, c2 = costs
        net = price * coded - np.array([c1 * c1_ + c2 * c2_, c1 * h1, c2 * h2, 0, 0, 0])      # in coded units
        z1, z2, profit = _box_max(net, not ridge)
        econ = (c1_ + h1 * z1, c2_ + h2 * z2, float((_design(np.array([z1]), np.array([z2])) @ coded)[0]), profit)
        stat_rows.append([f"Economic optimum (price {price:g}; costs {c1:g}, {c2:g} per unit)", econ[0], econ[1], econ[2],
                          f"net return {econ[3]:.4f}", "Yes"])
    res.table("Optimum", ["Point", A, B, f"Predicted {response}", "Nature", "Inside tested region?"], stat_rows)
    res.table("Canonical analysis (eigenvalues of the quadratic part)", ["λ₁", "λ₂", "Interpretation"],
              [[float(eig[0]), float(eig[1]),
                "a value of (almost) zero: the surface is flat along one direction (a ridge)" if ridge else
                "both negative: the surface rises to a peak" if peak else
                "both positive: the surface falls to a trough" if trough else
                "opposite signs: saddle — the optimum lies on the boundary of the region"]])
    notes = ("Model: y = b₀ + b₁x₁ + b₂x₂ + b₁₁x₁² + b₂₂x₂² + b₁₂x₁x₂ fitted by least squares. The stationary point "
             "solves ∂y/∂x = 0; its nature follows from the eigenvalues. When it lies outside the tested levels, use "
             "the highest predicted point within the region instead of extrapolating.")
    if econ:
        notes += " The economic optimum maximises price × predicted response − cost of the two inputs over the tested region."
    if lof and lof[3] < 0.05:
        notes += " Lack of fit is significant: a quadratic surface may not describe the response adequately."
    res.note(notes)
    m = 31
    sx, sy = np.linspace(lo1, hi1, m), np.linspace(lo2, hi2, m)
    SX, SY = np.meshgrid(sx, sy)
    SZ = (_design((SX.ravel() - c1_) / h1, (SY.ravel() - c2_) / h2) @ coded).reshape(SX.shape)
    mean_pts = [[float(a), float(c), float(np.mean(v))] for (a, c), v in cells.items()]
    res.chart("surface3d", f"Response surface of {response}", {
        "x": sx.tolist(), "y": sy.tolist(), "z": SZ.tolist(), "points": mean_pts,
        "xlabel": A, "ylabel": B, "zlabel": response,
        "optimum": list(best), "optimum_label": "Highest predicted (within region)"})
    res.data("beta", beta.tolist())
    res.data("best", list(best))
    res.data("lof", list(lof) if lof else None)
    res.data("eig", eig.tolist())
    res.data("econ", list(econ) if econ else None)
    return res
