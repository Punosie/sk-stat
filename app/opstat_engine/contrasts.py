"""Planned comparisons of treatment means after a design ANOVA: Dunnett's test against a control, contrasts defined by
the user, and the trend (linear, quadratic, cubic) of the response over doses. Every test uses the error mean square and
error degrees of freedom of the design's own ANOVA (CRD, RBD, Latin square or factorial)."""
from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from . import designs
from .common import CD_NOTE, Cd, Result, clean_ss, f_test, is_p_column, p_words
from .compare import dunnett_crit, dunnett_pvalue

DESIGN_NAME = {"crd": "CRD", "rbd": "RBD", "lsd": "Latin square", "factorial": "factorial in RBD",
               "factcrd": "factorial in CRD"}
DEGREES = ("Linear", "Quadratic", "Cubic")


@dataclass
class Trial:
    """Treatment means of an analysed design with the error they are tested against."""
    design: str
    names: list[str]
    data: list[np.ndarray]           # the observations of each treatment
    anova: list[list]                # rows of the design's ANOVA table, unrounded
    checks: list[dict]               # the assumption-check sections of the design analysis
    p: float                         # F test of the treatments (treatment combinations in a factorial)
    levels: list[list[str]] | None = None
    factors: list[str] | None = None

    @property
    def error(self) -> tuple[float, int]:
        row = next(r for r in self.anova if r[0] == "Error")
        return row[2] / row[1], int(row[1])

    @property
    def reps(self) -> np.ndarray:
        return np.array([len(d) for d in self.data], float)

    @property
    def means(self) -> np.ndarray:
        return np.array([d.mean() for d in self.data])

    @property
    def centred_means(self) -> tuple[np.ndarray, float]:
        """Means measured from the grand mean, so that contrasts of large values keep their digits."""
        every = np.concatenate(self.data)
        c = every.mean()
        return np.array([(d - c).mean() for d in self.data]), c


def trial(design: str, data, names=None, trt=None, levels=None, factors=None, level_names=None) -> Trial:
    """Analyse the design and keep what planned comparisons need. data: one row of replications per treatment
    (rows may differ in length in a CRD), or the field grid of a Latin square with its treatment labels in trt."""
    lv = fn = None
    if design == "lsd":
        base = designs.latin_square(data, trt or [], "none")
        names, code = designs._latin_layout(np.asarray(data, float), trt)
        Y = np.asarray(data, float)
        first = list(dict.fromkeys(code.ravel().tolist()))        # treatments in the order of the first row of the grid
        groups, names = [Y[code == i] for i in first], [names[i] for i in first]
    else:
        groups = [np.asarray(row, float) for row in data]
        names = designs.labels("T", len(groups), names)
        if design == "crd":
            base = designs.crd(data, names, "none")
        elif design == "rbd":
            base = designs.rbd(data, names, "none")
        elif design in ("factorial", "factcrd"):
            if not levels:
                raise ValueError("Enter the number of levels of each factor, e.g. 2, 3 (first factor changing slowest).")
            base = designs.factorial(data, levels, factors, "crd" if design == "factcrd" else "rbd", "none", level_names)
            fn = factors if factors and len(factors) == len(levels) else [chr(65 + i) for i in range(len(levels))]
            lv = level_names or [[f"{fn[i]}{k + 1}" for k in range(n)] for i, n in enumerate(levels)]
        else:
            raise ValueError(f"Unknown design '{design}'.")
    check_names(names)
    anova = base.raw_rows("ANOVA")
    p = next(r for r in anova if r[0] in ("Treatments", "Treatment combinations"))[5]
    at = next((i for i, s in enumerate(base.sections) if "ssumption" in (s.get("heading") or "")), None)
    checks = [] if at is None else base.sections[at:at + 2]
    return Trial(design, list(names), groups, anova, checks, p, lv, fn)


def check_names(names):
    """Every treatment needs its own name."""
    twice = next((n for i, n in enumerate(names) if n in names[:i]), None)
    if twice is not None:
        raise ValueError(f"The treatment name '{twice}' occurs more than once. Give every treatment its own name; put the "
                         "replications of one treatment side by side in one row.")


def _plain(s: str) -> str:
    return re.sub(r"[^\w.+-]|_", "", str(s)).replace("×", "").casefold()


def find_treatment(names: list[str], wanted: str, what: str = "control") -> int:
    """Position of a treatment typed by the user (capitals and spaces do not matter; '0' also finds 'Dose 0')."""
    if not str(wanted or "").strip():
        raise ValueError(f"Enter the name of the {what} treatment, exactly as in the data (e.g. {names[0]}).")
    hit = [i for i, n in enumerate(names) if str(n).strip() == str(wanted).strip()] \
        or [i for i, n in enumerate(names) if _plain(n) == _plain(wanted)] \
        or [i for i, n in enumerate(names) if str(n).split()[-1:] == [str(wanted).strip()]]
    if len(hit) != 1:
        shown = ", ".join(map(str, names[:12])) + (" ..." if len(names) > 12 else "")
        raise ValueError(f"The {what} treatment '{wanted}' was not found in the data. The treatments are: {shown}. Type one "
                         "of these names.")
    return hit[0]


def _anova_table(res: Result, tr: Trial):
    res.table("ANOVA", designs.ANOVA_COLS, tr.anova)
    res.sections += tr.checks


# ---------------------------------------------------------------- Dunnett
def _dunnett_table(res, heading, label, names, means, reps, c, err, p):
    mse, dfe = err
    others = [i for i in range(len(names)) if i != c]
    ratios = [reps[i] / reps[c] for i in others]
    d5, d1 = dunnett_crit(ratios, dfe, 0.95), dunnett_crit(ratios, dfe, 0.99)
    rows = [[names[c] if "control" in names[c].casefold() else f"{names[c]} (control)", int(reps[c]), means[c]] + [None] * 6]
    for i in others:
        sed = math.sqrt(mse * (1 / reps[i] + 1 / reps[c]))
        diff = means[i] - means[c]
        rows.append([names[i], int(reps[i]), means[i], diff, sed, diff / sed, dunnett_pvalue(diff / sed, ratios, dfe),
                     Cd(d5 * sed, p, 0.05), Cd(d1 * sed, p, 0.01)])
    res.table(heading, [label, "Replications", "Mean", "Difference from control", "SE(d)", "t", "Adjusted p",
                        "Critical difference (5%)", "Critical difference (1%)"], rows)
    return [heading, len(others), d5, d1]


def dunnett(tr: Trial, control: str) -> Result:
    """Two-sided Dunnett comparisons of every treatment with the control; in a factorial also of the levels of each
    factor with the level the control combination has."""
    c = find_treatment(tr.names, control)
    err = tr.error
    res = Result(f"Dunnett's test: comparison with the control ({DESIGN_NAME[tr.design]})")
    _anova_table(res, tr)
    z, centre = tr.centred_means
    fact = tr.levels is not None
    effects = [("Treatment combinations" if fact else "Treatments", tr.p)]
    crit = [_dunnett_table(res, "Comparison with the control" + (" (treatment combinations)" if fact else ""),
                           "Combination" if fact else "Treatment", tr.names, list(z + centre), tr.reps, c, err, tr.p)]
    if fact:
        dims = [len(x) for x in tr.levels]
        pos = np.unravel_index(c, dims)
        grid = z.reshape(dims)
        r = tr.reps[0]
        for i, f in enumerate(tr.factors):
            m = grid.mean(axis=tuple(a for a in range(len(dims)) if a != i))
            p = next(row for row in tr.anova if str(row[0]).strip() == f and row[0] != f)[5]
            effects.append((f, p))
            crit.append(_dunnett_table(res, f"Comparison with the control: {f}", f, tr.levels[i], list(m + centre),
                                       np.full(dims[i], r * len(z) / dims[i]), int(pos[i]), err, p))
    ns = [f"{n} ({p_words(p)})" for n, p in effects if p >= 0.05]
    if ns or any(p >= 0.01 for _, p in effects):
        res.note(CD_NOTE.split(". ")[0] + ". " + (f"Not significant at 5%: {', '.join(ns)}. " if ns else "")
                 + "The adjusted p values are given in every case, because Dunnett's test controls the error rate by itself.", "NS")
    res.table("Dunnett critical values (two-sided)", ["Comparison", "Treatments compared", "d (5%)", "d (1%)"], crit)
    res.note("A treatment differs from the control when its adjusted p is below 0.05. The critical difference is d × SE(d); where "
             "it is given, a larger difference is significant. The adjusted p allows for all the comparisons in the table (exact "
             "two-sided Dunnett, 1955, with the error mean square and degrees of freedom of the ANOVA above). Treatments are "
             "not compared with each other.")
    return res


# ---------------------------------------------------------------- user-defined contrasts
def parse_contrasts(text: str, names: list[str]) -> list[tuple[str, list[Fraction]]]:
    """One contrast per line: 'Name: 3, -1, -1, -1' (the name may be left out; fractions such as 1/3 are allowed)."""
    out = []
    for line in str(text or "").splitlines():
        if not line.strip():
            continue
        name, _, body = line.rpartition(":")
        name = name.strip() or f"Contrast {len(out) + 1}"
        coef = []
        for tok in re.split(r"[,;\s]+", body.strip(" \t,;")):
            try:
                coef.append(Fraction(tok.replace("−", "-")))
            except (ValueError, ZeroDivisionError):
                raise ValueError(f"Contrast '{name}': '{tok}' is not a number. Write one contrast per line as a name, a colon "
                                 "and one coefficient per treatment, e.g. Control vs rest: 3, -1, -1, -1.") from None
        if len(coef) != len(names):
            raise ValueError(f"Contrast '{name}' has {len(coef)} coefficients but there are {len(names)} treatments "
                             f"({', '.join(names[:8])}{' ...' if len(names) > 8 else ''}). Give one coefficient per treatment "
                             "in this order, with 0 for a treatment that is left out.")
        if not any(coef):
            raise ValueError(f"Contrast '{name}': all coefficients are 0, so nothing is compared.")
        if sum(coef) != 0:
            raise ValueError(f"Contrast '{name}': the coefficients add up to {float(sum(coef)):g}, but they must add up to 0. "
                             "Example for a control against three treatments: 3, -1, -1, -1. Write thirds as 1/3, not 0.333.")
        if name in [n for n, _ in out]:
            raise ValueError(f"Two contrasts are called '{name}'. Give each contrast its own name.")
        out.append((name, coef))
    if not out:
        raise ValueError("Enter at least one contrast, e.g. Control vs rest: 3, -1, -1, -1 (one coefficient per treatment).")
    return out


def written_out(coef, names) -> str:
    """3, -1, -1 -> '3 × Control − FYM − Urea'."""
    text = ""
    for c, n in zip(coef, names):
        if c:
            size = "" if abs(c) == 1 else f"{abs(c)} × "
            text += (" − " if c < 0 else " + ") + size + n if text else ("−" if c < 0 else "") + size + n
    return text


def _contrast(c, z, reps, mse):
    """(estimate, SE, SS) of the contrast Σ c·mean."""
    est, w = float(c @ z), float((c * c / reps).sum())
    return est, math.sqrt(mse * w), est * est / w


def _split_treatments(tr: Trial, parts, rest_name):
    """ANOVA rows with the treatment SS split into parts [(name, SS)] of 1 df each and what they leave over."""
    mse, dfe = tr.error
    trow = next(r for r in tr.anova if r[0] in ("Treatments", "Treatment combinations"))
    entries = [(r[0], r[1], r[2], (mse, dfe) if r[4] is not None else None) for r in tr.anova]
    at = [e[0] for e in entries].index(trow[0]) + 1
    new = [("   " + n, 1, ss, (mse, dfe)) for n, ss in parts]
    if rest_name and trow[1] > len(parts):
        tss = tr.anova[-1][2]
        rest = max(0.0, clean_ss(trow[2] - sum(ss for _, ss in parts), tss, sum(float((d ** 2).sum()) for d in tr.data)))
        new.append(("   " + rest_name, trow[1] - len(parts), rest, (mse, dfe)))
    return designs._anova_rows(entries[:at] + new + entries[at:])


def contrasts(tr: Trial, text: str) -> Result:
    """t and F tests of contrasts typed by the user."""
    given = parse_contrasts(text, tr.names)
    mse, dfe = tr.error
    z, _ = tr.centred_means
    reps = tr.reps
    res = Result(f"Treatment contrasts ({DESIGN_NAME[tr.design]})")
    clash = [(a, b) for (a, ca), (b, cb) in itertools.combinations(given, 2)
             if sum(x * y / Fraction(int(n)) for x, y, n in zip(ca, cb, reps)) != 0]
    rows, parts = [], []
    for name, frac in given:
        c = np.array([float(x) for x in frac])
        est, se, ss = _contrast(c, z, reps, mse)
        F, p = f_test(ss, mse, 1, dfe)
        rows.append([name, est, est / c[c > 0].sum(), se, est / se, F, p])
        parts.append((name, ss))
    res.table("ANOVA", designs.ANOVA_COLS, _split_treatments(tr, parts, None if clash else "Remaining treatment variation"))
    res.sections += tr.checks
    res.table("Tests of the contrasts", ["Contrast", "Estimate Σc·mean", "Difference between the two sides", "SE of estimate",
                                         "t", "F", "p-value"], rows)
    res.table("Treatment means and coefficients", ["Treatment", "Replications", "Mean"]
              + [f"Contrast {n}" if is_p_column(n) else n for n, _ in given],
              [[n, int(r), m] + [float(f[i]) for _, f in given]
               for i, (n, r, m) in enumerate(zip(tr.names, reps, tr.means))])
    res.table("What each contrast compares", ["Contrast", "Coefficients with the treatment names"],
              [[n, written_out(c, tr.names)] for n, c in given])
    if tr.design == "lsd":
        res.note(f"The coefficients were taken in the order of the first row of the treatment grid: {', '.join(tr.names)}.",
                 "Order of the treatments")
    if len(given) == 1:
        res.note(f"One contrast with 1 df, tested against the error mean square on {dfe} df.")
    elif clash:
        shown = "; ".join(f"{a} and {b}" for a, b in clash[:4]) + (" ..." if len(clash) > 4 else "")
        res.note(f"The set is not orthogonal: {shown}. The contrasts share information, so their sums of squares do not add up "
                 "to a part of the treatment sum of squares. Each test is still valid by itself.", "Not orthogonal")
    else:
        full = len(given) == len(tr.names) - 1
        res.note("The set is orthogonal: the contrasts are independent questions"
                 + (" and their sums of squares add up exactly to the treatment sum of squares." if full else
                    ". What they leave of the treatment sum of squares is shown as remaining treatment variation."), "Orthogonal")
    res.note("The difference between the two sides is the weighted mean of the treatments with positive coefficients minus that "
             "of the treatments with negative coefficients. The p values are not adjusted for the number of contrasts; decide "
             "on the contrasts before you see the results.")
    return res


# ---------------------------------------------------------------- dose trends
def orthogonal_polynomials(x, w, degree: int) -> np.ndarray:
    """Rows of coefficients (degree 1, 2 ...) for doses x with replications w: polynomials in x, each orthogonal (weights w)
    to the constant and to the lower degrees. The doses may be at any spacing."""
    x, w = np.asarray(x, float), np.asarray(w, float)
    u = x - (w * x).sum() / w.sum()
    u /= abs(u).max()
    basis = [np.ones_like(u)]
    for _ in range(degree):
        v = basis[-1] * u
        for _ in range(2):                                        # a second pass removes what rounding leaves
            for b in basis:
                v = v - (w * v * b).sum() / (w * b * b).sum() * b
        basis.append(v / abs(v).max())
    return np.array(basis[1:])


def _tidy(c):
    """Whole-number coefficients (-3, -1, 1, 3) when the polynomial has them, otherwise scaled to a largest value of 1."""
    c = np.where(abs(c) < 1e-10 * abs(c).max(), 0.0, c)
    low = abs(c[c != 0]).min()
    for k in range(1, 61):
        t = c / low * k
        if abs(t).max() < 1000 and np.allclose(t, np.round(t), rtol=0, atol=1e-7):
            return np.round(t) + 0.0
    return c / abs(c).max()


def are_codes(values) -> bool:
    """1, 2, 3 ... or 0, 1, 2 ... in any order: level numbers, not doses."""
    return len(values) > 1 and sorted(values) in (list(range(len(values))), list(range(1, len(values) + 1)))


def typed_doses(typed: str) -> list[float]:
    out = []
    for tok in re.split(r"[,;\s]+", str(typed).strip(" \t\r\n,;")):
        try:
            out.append(float(tok))
        except ValueError:
            raise ValueError(f"Doses: '{tok}' is not a number. Type the doses separated by commas, e.g. 0, 40, 80, 120.") from None
    return out


def doses_of(labels_: list[str], typed: str | None) -> list[float]:
    """The dose of every treatment: typed by the user, or the number inside each treatment label (N40, 40 kg)."""
    found = [re.findall(r"(?:(?<![\w.])-)?\d+(?:\.\d+)?", str(x)) for x in labels_]
    read = [float(f[0]) for f in found] if all(len(f) == 1 for f in found) else None
    bare = read is not None and all(re.fullmatch(r"(dose\s+)?-?\d+(\.\d+)?", str(x).strip(), re.I) for x in labels_)
    codes = read is not None and are_codes(read)
    if str(typed or "").strip():
        out = typed_doses(typed)
        if len(out) != len(labels_):
            raise ValueError(f"{len(out)} doses were typed but the data has {len(labels_)} treatments (rows). Give one dose per "
                             "row, in the order of the rows.")
        if bare and not codes and read != out:
            raise ValueError("The doses typed are not the same as the doses in the first column of the data. Correct them, or "
                             "leave the Doses box empty to use the ones in the data.")
    elif read is None or codes:
        why = (f"The rows are labelled {', '.join(map(str, labels_[:3]))} ..., which look like level numbers and not doses. " if codes else "")
        raise ValueError(why + "Type the dose of each treatment in the Doses box, separated by commas in the order of the rows, "
                         "e.g. 0, 40, 80, 120.")
    else:
        out = read
    if not np.isfinite(out).all():
        raise ValueError("Every dose must be an ordinary number.")
    if len(set(out)) != len(out):
        raise ValueError("The same dose occurs more than once. Give each dose one row, with its replications side by side.")
    if len(out) < 3:
        raise ValueError("A trend needs at least 3 different doses.")
    return out


def _signed(v):
    return f"{'−' if v < 0 else '+'} {abs(v):.8g}"


def dose_trend(tr: Trial, doses: list[float], xname: str = "Dose") -> Result:
    """Linear, quadratic and cubic trend by orthogonal polynomials, with the lack of fit each degree leaves."""
    order = np.argsort(doses, kind="stable")
    x = np.asarray(doses, float)[order]
    z, centre = tr.centred_means
    z, reps = z[order], tr.reps[order]
    mse, dfe = tr.error
    k = min(3, len(x) - 1)
    P = orthogonal_polynomials(x, reps, k)
    ss = [_contrast(reps * c, z, reps, mse)[2] for c in P]
    names = DEGREES[:k]
    res = Result(f"Dose trend: linear{', quadratic and cubic' if k == 3 else ' and quadratic'} ({DESIGN_NAME[tr.design]})")
    table = _split_treatments(tr, list(zip(names, ss)), "Remainder (lack of fit)")
    res.table("ANOVA", designs.ANOVA_COLS, table)
    res.sections += tr.checks
    res.table("Dose means", [xname, "Replications", "Mean"], [[float(a), int(n), m + centre] for a, n, m in zip(x, reps, z)])
    trow = next(r for r in tr.anova if r[0] == "Treatments")
    raw, tss = sum(float((d ** 2).sum()) for d in tr.data), tr.anova[-1][2]
    fits, curves = [], []
    for d in range(1, k + 1):
        b = np.zeros(4)
        poly = np.polynomial.Polynomial.fit(x, z, d, w=np.sqrt(reps))
        co = poly.convert().coef
        b[:len(co)] = co
        curves.append(poly)
        left = max(0.0, clean_ss(trow[2] - sum(ss[:d]), tss, raw))
        df = trow[1] - d
        F, p = f_test(left / df, mse, df, dfe) if df else (None, None)
        fits.append([names[d - 1], b[0] + centre] + [b[j] if j <= d else None for j in (1, 2, 3)]
                    + [sum(ss[:d]) / trow[2] if trow[2] > 0 else None, df, F, p])
    res.table("Fitted equations and lack of fit", ["Model", "a", "b (x)", "c (x²)", "d (x³)", "R² of the dose means",
                                                   "Lack of fit df", "Lack of fit F", "p-value"], fits)
    res.table("Orthogonal polynomial coefficients", ["Trend"] + [f"{v:g}" for v in x],
              [[n] + [float(v) for v in _tidy(c)] for n, c in zip(names, P)])
    ps = [f_test(s, mse, 1, dfe)[1] for s in ss]
    top = max((i for i, p in enumerate(ps) if p < 0.05), default=None)
    if top is None:
        res.note("No linear, quadratic or cubic trend is significant at 5%.", "Trend")
    else:
        f = fits[top]
        eq = f"y = {f[1]:.10g} " + " ".join(f"{_signed(f[2 + j])}{t}" for j, t in enumerate(("x", "x²", "x³")[:top + 1]))
        text = f"The highest significant trend is {names[top].lower()} ({p_words(ps[top])}): {eq}, for doses from {x[0]:g} to {x[-1]:g}."
        if top == 1:
            best = -f[2] / (2 * f[3])
            if x[0] < best < x[-1]:
                res.data("turning_point", best)
                text += f" The fitted curve has its {'highest' if f[3] < 0 else 'lowest'} point at a dose of {best:.4g}."
        if f[8] is not None and f[8] < 0.05:
            text += (f" The lack of fit is still significant ({p_words(f[8])}), so this equation does not describe all the "
                     "differences between the doses.")
        res.note(text, "Trend")
    res.note("The treatment sum of squares is split into trends of 1 df each, tested against the error mean square of the ANOVA. "
             "The coefficients are calculated for the doses as given, so the doses need not be equally spaced"
             + ("; with unequal replication they are weighted by the replications." if len(set(reps)) > 1 else "."))
    show = curves[top if top is not None else 0]
    res.chart("xy", "Response to dose", {
        "xlabel": xname, "ylabel": "Mean",
        "series": [{"name": "Dose means", "points": [[float(a), float(m + centre)] for a, m in zip(x, z)]}],
        "curves": [{"name": f"{names[top or 0]} fit", "points": [[float(g), float(show(g) + centre)]
                                                                for g in np.linspace(x[0], x[-1], 80)]}]})
    return res
