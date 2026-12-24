"""Basic statistics: descriptive, t-tests, chi-square, correlation, regression, transformations."""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .common import Result, clean_ss, fmt_p, labels, sig_mark


# ---------------------------------------------------------------- descriptive
def descriptive(columns: list[list[float]], names: list[str] | None = None) -> Result:
    """columns: each inner list is one variable."""
    names = labels("Var", len(columns), names)
    res = Result("Descriptive Statistics")
    rows = []
    for nm, col in zip(names, columns):
        x = np.asarray(col, float)
        n = len(x)
        mean = x.mean()
        sd = x.std(ddof=1) if n > 1 else float("nan")
        rows.append([
            nm, n, mean, float(np.median(x)), x.min(), x.max(), x.max() - x.min(),
            x.var(ddof=1) if n > 1 else float("nan"), sd, sd / math.sqrt(n),
            sd / mean * 100 if mean else float("nan"),
            float(stats.skew(x, bias=False)) if n > 2 else float("nan"),
            float(stats.kurtosis(x, bias=False)) if n > 3 else float("nan"),
            x.sum(),
        ])
    res.table("Summary", ["Variable", "N", "Mean", "Median", "Min", "Max", "Range", "Variance",
                          "SD", "SE", "CV (%)", "Skewness", "Kurtosis", "Sum"], rows)
    return res


# ---------------------------------------------------------------- t-tests
def _need(x, n_min: int, what: str):
    if len(x) < n_min:
        raise ValueError(f"{what} needs at least {n_min} values; it has {len(x)}.")


def _not_constant(x, what: str):
    if len(x) and np.ptp(x) == 0:
        raise ValueError(f"All values of {what} are the same ({x[0]:g}), so there is no variation and t cannot be "
                         "calculated. Check the data.")


def paired_diff(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """x − y without rounding noise: 4.6 − 4.8 and 6.0 − 6.2 differ in the 16th digit, which would hide ties and
    zeros. Differences are rounded to 12 significant digits of the largest value in the data."""
    scale = max(float(np.abs(x).max()), float(np.abs(y).max())) if len(x) else 0.0
    return x - y if scale == 0 else np.round((x - y) / scale, 12) * scale


def t_one_sample(x: list[float], mu: float = 0.0) -> Result:
    x = np.asarray(x, float)
    _need(x, 2, "The one-sample t-test")
    _not_constant(x, "the sample")
    t, p = stats.ttest_1samp(x, mu)
    res = Result("One-sample t-test")
    res.table("Result", ["N", "Mean", "SD", "SE", "Hypothesised mean", "t", "df", "p-value", "Sig."],
              [[len(x), x.mean(), x.std(ddof=1), x.std(ddof=1) / math.sqrt(len(x)), mu, t, len(x) - 1, p, sig_mark(p)]])
    res.data("t", float(t))
    return res


def t_two_sample(x: list[float], y: list[float]) -> Result:
    x, y = np.asarray(x, float), np.asarray(y, float)
    _need(x, 2, "Group 1")
    _need(y, 2, "Group 2")
    if np.ptp(x) == 0 and np.ptp(y) == 0:
        raise ValueError("Both groups have no variation (every value within each group is the same), so the t-test "
                         "cannot be calculated. Check the data.")
    res = Result("Two-sample (independent) t-test")
    res.table("Groups", ["Group", "N", "Mean", "Variance", "SD"],
              [["Group 1", len(x), x.mean(), x.var(ddof=1), x.std(ddof=1)],
               ["Group 2", len(y), y.mean(), y.var(ddof=1), y.std(ddof=1)]])
    v1, v2 = x.var(ddof=1), y.var(ddof=1)
    fv = max(v1, v2) / min(v1, v2)
    df_num = (len(x) if v1 >= v2 else len(y)) - 1
    df_den = (len(y) if v1 >= v2 else len(x)) - 1
    pf = min(1.0, 2 * stats.f.sf(fv, df_num, df_den))
    res.table("F-test for equality of variances", ["F", "df1", "df2", "p-value (two-tailed)", "Sig."],
              [[fv, df_num, df_den, pf, sig_mark(pf)]])
    tp, pp = stats.ttest_ind(x, y, equal_var=True)
    tw, pw = stats.ttest_ind(x, y, equal_var=False)
    n1, n2 = len(x), len(y)
    dfw = (v1 / n1 + v2 / n2) ** 2 / ((v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1))
    res.table("t-test", ["Assumption", "t", "df", "p-value", "Sig."],
              [["Equal variances (pooled)", tp, n1 + n2 - 2, pp, sig_mark(pp)],
               ["Unequal variances (Welch)", tw, dfw, pw, sig_mark(pw)]])
    res.note("Use the pooled test when the F-test is non-significant; otherwise use Welch's test.")
    res.data("t_pooled", float(tp))
    return res


def t_paired(x: list[float], y: list[float]) -> Result:
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = paired_diff(x, y)
    _need(d, 2, "The paired t-test")
    _not_constant(d, "the differences")
    t, p = stats.ttest_rel(x, y)
    res = Result("Paired t-test")
    res.table("Result", ["Pairs", "Mean diff.", "SD of diff.", "SE of diff.", "t", "df", "p-value", "Sig."],
              [[len(d), d.mean(), d.std(ddof=1), d.std(ddof=1) / math.sqrt(len(d)), t, len(d) - 1, p, sig_mark(p)]])
    return res


# ---------------------------------------------------------------- chi-square
def _check_counts(obs):
    if (obs < 0).any():
        raise ValueError("The table holds a negative number. Chi-square works on counts (frequencies), which cannot "
                         "be negative; check the data.")
    if obs.sum() == 0:
        raise ValueError("Every count in the table is zero, so there is nothing to test.")


def chi_contingency(table: list[list[float]], yates: bool = True) -> Result:
    obs = np.asarray(table, float)
    _check_counts(obs)
    if (obs.sum(axis=1) == 0).any() or (obs.sum(axis=0) == 0).any():
        raise ValueError("A whole row or column of the table is zero, so its expected frequencies are zero and "
                         "chi-square cannot be calculated. Remove that row or column.")
    use_yates = yates and obs.shape == (2, 2)
    chi2, p, dof, exp = stats.chi2_contingency(obs, correction=use_yates)
    res = Result("Chi-square test of independence (r x c contingency table)")
    r, c = obs.shape
    res.table("Expected frequencies", [""] + [f"C{j + 1}" for j in range(c)],
              [[f"R{i + 1}"] + list(exp[i]) for i in range(r)])
    res.table("Result", ["Chi-square", "df", "p-value", "Sig.", "Yates correction"],
              [[chi2, dof, p, sig_mark(p), use_yates]])
    if (exp < 5).any():
        res.note("Warning: some expected frequencies are below 5.")
    if not np.allclose(obs, np.round(obs)):
        res.note("Warning: the table holds non-whole numbers. The chi-square test is for counts (frequencies); "
                 "percentages, means or measurements give a meaningless chi-square.")
    res.data("chi2", float(chi2))
    return res


def chi_goodness(observed: list[float], ratio: list[float]) -> Result:
    obs = np.asarray(observed, float)
    _check_counts(obs)
    ratio = np.asarray(ratio, float)
    if (ratio <= 0).any():
        raise ValueError("Every number of the expected ratio must be more than 0 (for example 9:3:3:1). A class that "
                         "is expected to have no plants cannot be tested; remove that class or correct the ratio.")
    exp = ratio / ratio.sum() * obs.sum()
    chi2, p = stats.chisquare(obs, exp)
    res = Result("Chi-square goodness of fit")
    res.table("Classes", ["Class", "Observed", "Expected", "(O-E)^2/E"],
              [[f"Class {i + 1}", o, e, (o - e) ** 2 / e] for i, (o, e) in enumerate(zip(obs, exp))])
    res.table("Result", ["Chi-square", "df", "p-value", "Sig."], [[chi2, len(obs) - 1, p, sig_mark(p)]])
    if not np.allclose(obs, np.round(obs)):
        res.note("Warning: the observed values are not whole numbers. The chi-square test is for counts.")
    return res


# ---------------------------------------------------------------- correlation / regression
def correlation(columns: list[list[float]], names: list[str] | None = None) -> Result:
    names = labels("X", len(columns), names)
    X = np.asarray(columns, float)
    k, n = X.shape
    if n < 3:
        raise ValueError(f"Correlation needs at least 3 observations (rows); the data has {n}. With 2 points r is "
                         "always +1 or -1 and cannot be tested.")
    flat = [names[i] for i in range(k) if np.ptp(X[i]) == 0]
    if flat:
        raise ValueError(f"{', '.join(flat)} {'has' if len(flat) == 1 else 'have'} the same value in every row, so "
                         "no correlation can be calculated with it. Remove that column or check the data.")
    R = np.corrcoef(X)
    res = Result("Correlation matrix (Pearson)")
    rows, prows = [], []
    for i in range(k):
        row, prow = [names[i]], [names[i]]
        for j in range(k):
            if i == j:
                row.append("1")
                prow.append("")
            else:
                r = R[i, j]
                t = r * math.sqrt((n - 2) / max(1e-15, 1 - r * r))
                row.append(float(r))
                prow.append(fmt_p(2 * stats.t.sf(abs(t), n - 2)))
        rows.append(row)
        prows.append(prow)
    res.table("Correlation coefficients (r)", [""] + names, rows)
    res.table("p values of r (two-tailed)", [""] + names, prows)
    res.note(f"n = {n}; df = {n - 2}. r at 5% = {_r_crit(0.05, n):.4f}, r at 1% = {_r_crit(0.01, n):.4f}; "
             "an r is significant when its p value is below 0.05 (5%) or 0.01 (1%).")
    res.data("R", R.tolist())
    return res


def _r_crit(alpha, n):
    t = stats.t.ppf(1 - alpha / 2, n - 2)
    return t / math.sqrt(n - 2 + t * t)


def _check_x(X: np.ndarray, Z: np.ndarray, names: list[str]):
    """Plain error when an X is constant or an exact combination of the X variables before it. Z is centred X; the
    test uses the part of each column not explained by the others, relative to the column, so units do not matter."""
    for j, nm in enumerate(names):
        if np.ptp(X[:, j]) == 0:
            raise ValueError(f"{nm} has the same value in every row, so its effect cannot be estimated. Remove it.")
    U = Z / np.sqrt((Z ** 2).sum(axis=0))
    for j in range(1, len(names)):
        fit, *_ = np.linalg.lstsq(U[:, :j], U[:, j], rcond=None)
        if np.linalg.norm(U[:, j] - U[:, :j] @ fit) < 1e-10:
            raise ValueError(f"{names[j]} can be calculated exactly from the other X variables (for example a total of "
                             "other columns, or the same character in another unit), so separate coefficients cannot "
                             f"be estimated. Remove {names[j]} or one of the variables it is made of.")


def regression(y: list[float], xs: list[list[float]], names: list[str] | None = None) -> Result:
    """Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)."""
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in xs])
    n, p = X.shape
    names = ["Intercept"] + labels("X", p - 1, names)
    if n <= p:
        raise ValueError(f"Regression with {p - 1} X variable{'s' if p > 2 else ''} needs at least {p + 1} observations "
                         f"(rows); the data has {n}. Add rows or use fewer X variables.")
    if np.ptp(y) == 0:
        raise ValueError("Y has the same value in every row, so there is nothing to explain. Check the data.")
    # fitted on centred X scaled to length 1, so the units of X do not matter; then put back in the original units
    xbar = X[:, 1:].mean(axis=0)
    Z = X[:, 1:] - xbar
    _check_x(X[:, 1:], Z, names[1:])
    s = np.sqrt((Z ** 2).sum(axis=0))
    Q, R = np.linalg.qr(Z / s)
    slope = np.linalg.solve(R, Q.T @ (y - y.mean())) / s
    beta = np.r_[y.mean() - slope @ xbar, slope]
    resid = y - y.mean() - Z @ slope
    sst = float(((y - y.mean()) ** 2).sum())
    sse = clean_ss(float(resid @ resid), sst, float(y @ y))
    exact = sse == 0                                   # every point on the fitted line or plane
    ssr = sst - sse
    df_r, df_e = p - 1, n - p
    mse = sse / df_e
    Ri = np.linalg.inv(R) / s[:, None]                 # (Z'Z)⁻¹ = Ri Ri'
    se = np.sqrt(mse * np.r_[1 / n + ((xbar @ Ri) ** 2).sum(), (Ri ** 2).sum(axis=1)])
    tvals = [None] * p if exact else beta / se
    pvals = [None] * p if exact else 2 * stats.t.sf(np.abs(tvals), df_e)
    res = Result("Linear Regression" if p == 2 else "Multiple Linear Regression")
    res.table("Coefficients", ["Term", "Estimate", "SE", "t", "p-value", "Sig."],
              [[nm, b, s, t, pv, None if exact else sig_mark(pv)] for nm, b, s, t, pv in zip(names, beta, se, tvals, pvals)])
    F = None if exact else (ssr / df_r) / mse
    pF = None if exact else stats.f.sf(F, df_r, df_e)
    res.table("ANOVA", ["Source", "df", "SS", "MSS", "F", "p-value", "Sig."],
              [["Regression", df_r, ssr, ssr / df_r, F, pF, None if exact else sig_mark(pF)],
               ["Residual", df_e, sse, mse, None, None, None],
               ["Total", n - 1, sst, None, None, None, None]])
    r2 = ssr / sst
    adj = 1 - (1 - r2) * (n - 1) / df_e
    res.table("Fit", ["R²", "Adjusted R²", "Multiple R", "SE of estimate"], [[r2, adj, math.sqrt(r2), math.sqrt(mse)]])
    eq = " + ".join([f"{beta[0]:.4f}"] + [f"{b:.4f}·{nm}" for b, nm in zip(beta[1:], names[1:])])
    res.note(f"Y = {eq}", "Fitted equation")
    if exact:
        res.note("Y is reproduced exactly by the X variables (residual SS = 0), so F, t and p cannot be calculated. Check "
                 "that Y was not computed from X.", "Warning")
    res.data("beta", beta.tolist())
    return res


# ---------------------------------------------------------------- transformations
def transform(columns: list[list[float]], kind: str) -> Result:
    kind = kind.lower()
    X = np.asarray(columns, float)
    if kind == "sqrt":
        with np.errstate(invalid="ignore"):
            T = np.sqrt(X + 0.5)
        label = "Square root sqrt(x + 0.5)"
    elif kind == "log":
        with np.errstate(invalid="ignore", divide="ignore"):
            T = np.log10(X + 1)
        T[np.isinf(T)] = np.nan                       # x = −1: log 0
        label = "Logarithmic log10(x + 1)"
    elif kind == "arcsine":
        if (X < 0).any() or (X > 100).any():
            raise ValueError("Arcsine transformation needs percentages between 0 and 100.")
        T = np.degrees(np.arcsin(np.sqrt(X / 100)))
        label = "Angular arcsin(sqrt(p/100)) in degrees"
    else:
        raise ValueError("kind must be sqrt, log or arcsine")
    bad = int((np.isfinite(X) & ~np.isfinite(T)).sum())
    why = "the square root transformation sqrt(x + 0.5) needs values of -0.5 or more" if kind == "sqrt" else \
        "the logarithmic (log) transformation log10(x + 1) needs values above -1"
    if bad and not np.isfinite(T).any():
        raise ValueError(f"None of the values can be transformed: {why}. Check the data.")
    res = Result(f"Data transformation: {label}")
    rows = [list(r) for r in T.T]
    res.table("Transformed data (same layout as input rows)", [f"C{j + 1}" for j in range(T.shape[0])], rows)
    if bad:
        res.note(f"{bad} value{'s' if bad > 1 else ''} could not be transformed and {'are' if bad > 1 else 'is'} left "
                 f"blank: {why}. Check the data, or use another transformation.", "Warning")
    return res
