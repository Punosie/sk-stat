"""Draft text for the analyses whose report is not a plain design ANOVA: Dunnett, contrasts, dose trend, ANCOVA, repeated
measures, alpha lattice, AMMI and GGE. Same rule as writeup.py: every number is copied from a table as displayed, the
wording follows the unrounded p where there is one, and nothing is claimed that the tables do not show."""
from __future__ import annotations

import re
from typing import Any

from . import writeup as w

LISTED = 8                  # longer lists of names end in "and n others"

REF_DUNNETT = ("Dunnett, C. W. (1955). A multiple comparison procedure for comparing several treatments with a control. "
               "Journal of the American Statistical Association, 50(272), 1096–1121.")
REF_MAUCHLY = ("Mauchly, J. W. (1940). Significance test for sphericity of a normal n-variate distribution. The Annals of "
               "Mathematical Statistics, 11(2), 204–209.")
REF_GG = "Greenhouse, S. W., & Geisser, S. (1959). On methods in the analysis of profile data. Psychometrika, 24(2), 95–112."
REF_ALPHA = "Patterson, H. D., & Williams, E. R. (1976). A new class of resolvable incomplete block designs. Biometrika, 63(1), 83–92."
REF_REML = ("Patterson, H. D., & Thompson, R. (1971). Recovery of inter-block information when block sizes are unequal. "
            "Biometrika, 58(3), 545–554.")
REF_GAUCH = "Gauch, H. G. (1988). Model selection and validation for yield trials with interaction. Biometrics, 44(3), 705–715."
REF_GOLLOB = ("Gollob, H. F. (1968). A statistical model which combines features of factor analytic and analysis of variance "
              "techniques. Psychometrika, 33(1), 73–115.")
REF_PURCHASE = ("Purchase, J. L., Hatting, H., & van Deventer, C. S. (2000). Genotype × environment interaction of winter wheat "
                "(Triticum aestivum L.) in South Africa: II. Stability analysis of yield performance. South African Journal of "
                "Plant and Soil, 17(3), 101–107.")
REF_YAN = ("Yan, W., Hunt, L. A., Sheng, Q., & Szlavnics, Z. (2000). Cultivar evaluation and mega-environment investigation based "
           "on the GGE biplot. Crop Science, 40(3), 597–605.")


# ---------------------------------------------------------------- reading the tables
class Table:
    def __init__(self, sec: dict):
        self.heading, self.cols, self.rows = sec["heading"], sec["columns"], sec["rows"]
        self._raw, self._raw_cols = sec.get("_raw"), sec.get("_columns") or sec["columns"]

    def has(self, col: str) -> bool:
        return col in self.cols

    def s(self, i: int, col: str | int) -> str:
        """A cell as displayed; whole numbers held as decimals (doses, ranks) without the .0."""
        v = self.rows[i][col if isinstance(col, int) else self.cols.index(col)]
        return str(int(v)) if isinstance(v, float) and v.is_integer() and abs(v) < 1e15 else str(v)

    def v(self, i: int, col: str | int) -> float | None:
        v = self.rows[i][col if isinstance(col, int) else self.cols.index(col)]
        try:                                    # values below 0.0001 are displayed as text, 5.0000e-05
            return float(v) if not isinstance(v, bool) else None
        except ValueError:
            return None

    def p(self, i: int, col: str = "p-value") -> tuple[float, str] | None:
        """(p for the wording, 'p = ...' as displayed)"""
        shown = w._p_value(self.rows[i][self.cols.index(col)])
        if shown and self._raw and col in self._raw_cols:
            raw = w._num(self._raw[i][self._raw_cols.index(col)])
            if raw is not None:
                return raw, shown[1]
        return shown

    def row(self, label: str) -> int | None:
        return next((i for i, r in enumerate(self.rows) if str(r[0]).strip() == label), None)


class Part:
    """The tables and notes of one character."""
    def __init__(self, name: str | None, sections: list[dict]):
        self.name = name
        self.tables = [Table(s) for s in sections if s["type"] == "table"]
        self.notes = [s for s in sections if s["type"] == "note"]

    def find(self, start: str) -> Table | None:
        return next((t for t in self.tables if t.heading.startswith(start)), None)

    def get(self, start: str) -> Table:
        t = self.find(start)
        if t is None:
            raise ValueError(f"The write-up needs the table '{start}', which this result does not have.")
        return t

    def note(self, heading: str) -> str:
        return next((s.get("text", "") for s in self.notes if s.get("heading") == heading), "")

    @property
    def phrase(self) -> str:
        return self.name or "the character studied"


def _parts(res: Any, sections: list[dict]) -> list[Part]:
    chars = res.get("tabs") if isinstance(res, dict) else getattr(res, "tabs", None)
    if not chars:
        return [Part(None, sections)]
    own: dict[str, list[dict]] = {c: [] for c in chars}
    for s in sections:
        h = s.get("heading") or ""
        for c in sorted(chars, key=len, reverse=True):              # 'Grain yield' before 'Grain'
            cut = next((h[len(c + sep):] for sep in (": ", " — ") if h.startswith(c + sep)), None)
            if cut is not None:
                own[c].append({**s, "heading": cut})
                break
    return [Part(c, own[c]) for c in chars]


# ---------------------------------------------------------------- wording
def _list(items: list[str]) -> str:
    if len(items) > LISTED + 1:
        return ", ".join(items[:LISTED]) + f" and {len(items) - LISTED} others"
    return w._join(items)


def _was(p: float) -> str:
    return "was highly significant" if p < 0.01 else "was significant" if p < 0.05 else "was not significant"


def _differed(p: float) -> str:
    return "differed highly significantly" if p < 0.01 else "differed significantly" if p < 0.05 else "did not differ significantly"


def _f(t: Table, i: int, df2: str, f: str = "F cal.") -> str:
    p = t.p(i)
    return f"F({t.s(i, 'df')}, {df2}) = {t.s(i, f)}, {p[1] if p else ''}"


def _means(t: Table, mean: str | int, rows=None) -> list:
    """(name, value, value as displayed, letters) of a table of means, as writeup._at_par takes them."""
    letters = t.cols.index("Group") if "Group" in t.cols else None
    return [(t.s(i, 0), t.v(i, mean), t.s(i, mean), (t.s(i, letters).strip() or None) if letters is not None else None)
            for i in (rows if rows is not None else range(len(t.rows))) if t.v(i, mean) is not None]


def _ranking(means: list, sig: bool, cd=None, noun: str = "mean", lead: str = "") -> str:
    """Highest and lowest mean, and what is at par with the highest. Nothing is separated without a significant F."""
    top, low = max(means, key=lambda m: m[1]), min(means, key=lambda m: m[1])
    if not sig:
        return (f"{lead}Numerically, {top[0]} had the highest {noun} ({top[2]}) and {low[0]} the lowest ({low[2]}); these differences "
                "were not significant.")
    par = w._at_par(means, top, cd)
    s = f"{lead}{top[0]} recorded the highest {noun} ({top[2]})"
    if par:
        s += ", statistically at par with " + _list([f"{m[0]} ({m[2]})" for m in par])
    if low is not top and (par is None or low not in par):
        s += f", while {low[0]} recorded the lowest ({low[2]})" if par else f" and {low[0]} the lowest ({low[2]})"
    return s + "."


def _cd(t: Table | None, label: str) -> tuple[str, float] | None:
    i = t.row(label) if t else None
    return (t.s(i, "C.D. (5%)"), t.v(i, "C.D. (5%)")) if i is not None and t.v(i, "C.D. (5%)") is not None else None


def _cv(p: Part, table: str = "General", col: str = "C.V. (%)") -> list[str]:
    t = p.find(table)
    return [f"The coefficient of variation was {t.s(0, col)}%."] if t and t.has(col) and t.v(0, col) is not None else []


def _replication(t: Table, what: str = "treatments") -> str:
    """'4 treatments and 3 replications' from a table with a Replications column."""
    n = [t.v(i, "Replications") for i in range(len(t.rows)) if t.v(i, "Replications") is not None]
    return f"{len(n)} {what} and " + (f"{int(n[0])} replications" if len(set(n)) == 1 else f"unequal replication ({int(sum(n))} plots)")


def _error_df(t: Table, label: str = "Error") -> str:
    return t.s(t.row(label), "df")


def _anova(p: Part, whole: bool = True) -> tuple[Table, list[dict], list]:
    """The ANOVA with its effects; whole=False leaves out the indented parts of the treatment SS."""
    t = p.get("ANOVA")
    keep = [i for i, r in enumerate(t.rows) if whole or not str(r[0]).startswith("  ")]
    sec = {"rows": [t.rows[i] for i in keep], "_raw": [t._raw[i] for i in keep] if t._raw else None}
    return t, w._effects(sec), sec["rows"]


def _trial(title: str, p: Part, whole: bool, reps: Table) -> str:
    _, effects, rows = _anova(p, whole)
    design, has_reps = w._design(title, effects, rows)
    n = {reps.v(i, "Replications") for i in range(len(reps.rows))}
    return f"The experiment was laid out as a {design} with {w._layout(rows, effects, has_reps, len(n) > 1)}."


# ---------------------------------------------------------------- one function per analysis: (results text, methods text, references)
def _dunnett(p: Part, title: str):
    _, effects, _ = _anova(p)
    out = [w._effect_sentences(e, p.phrase, None, None, None)[0] for e in effects]
    tables = [t for t in p.tables if t.heading.startswith("Comparison with the control")]
    for t in tables:
        factor = t.heading.partition("control: ")[2]
        control = re.sub(r" \(control\)$", "", t.s(0, 0))
        groups: dict[str, list[str]] = {"higher": [], "lower": [], "": []}
        for i in range(1, len(t.rows)):
            pv = t.p(i, "Adjusted p")
            side = "" if pv is None or pv[0] >= 0.05 else "higher" if t.v(i, "Difference from control") > 0 else "lower"
            groups[side].append(f"{t.s(i, 0)} ({t.s(i, 'Mean')}{', adjusted ' + pv[1] if pv else ''})")
        base = (f"level {control} of {factor}, the level of the control" if factor else "the control" if control.casefold() == "control"
                else f"the control {control}") + f" ({t.s(0, 'Mean')})"
        said = [f"{_list(groups[k])} recorded {'a ' if len(groups[k]) == 1 else ''}significantly {k} mean{'' if len(groups[k]) == 1 else 's'}"
                for k in ("higher", "lower") if groups[k]]
        if groups[""]:
            said.append(f"{_list(groups[''])} did not differ significantly from it")
        out.append(f"Compared with {base}, " + "; ".join(said) + ".")
        cds = {t.s(i, "Critical difference (5%)") for i in range(1, len(t.rows))}
        if len(cds) == 1 and t.v(1, "Critical difference (5%)") is not None:
            out.append(f"The critical difference of Dunnett's test at 5% was {cds.pop()}.")
    methods = (_trial(title, p, True, tables[0]) + " The data were subjected to analysis of variance (Gomez and Gomez, 1984), and every "
               "treatment was compared with the control by Dunnett's two-sided test (Dunnett, 1955), which keeps the error rate of "
               + ("all the comparisons" if len(tables) == 1 else "each set of comparisons") + " together at 5%.")
    return out, methods, [w.REF_GOMEZ, REF_DUNNETT]


def _contrasts(p: Part, title: str):
    anova, effects, _ = _anova(p, False)
    out = [w._effect_sentences(e, p.phrase, None, None, None)[0] for e in effects]
    t, co = p.get("Tests of the contrasts"), p.get("Treatment means and coefficients")
    dfe = _error_df(anova)
    for i in range(len(t.rows)):
        pv = t.p(i)
        s = f"The contrast {t.s(i, 0)} {_was(pv[0])} (F(1, {dfe}) = {t.s(i, 'F')}, {pv[1]})"
        if pv[0] < 0.05:
            sides = []
            for sign in (1, -1):
                on = [k for k in range(len(co.rows)) if (co.v(k, 3 + i) or 0) * sign > 0]
                even = len({co.v(k, 3 + i) for k in on}) == 1
                sides.append(("" if len(on) == 1 else "average " if even else "weighted average ", _list([co.s(k, 0) for k in on])))
            (a, pos), (b, neg) = sides
            diff = t.s(i, "Difference between the two sides")
            s += (f": the {a or ''}mean of {pos} was {diff.lstrip('-')} {'lower' if diff.startswith('-') else 'higher'} than the "
                  f"{b}mean of {neg}")
        out.append(s + ".")
    k = len(t.rows)
    kind = "" if k == 1 else " orthogonal" if p.note("Orthogonal") else " non-orthogonal" if p.note("Not orthogonal") else ""
    methods = (_trial(title, p, False, co) + " The data were subjected to analysis of variance, and the treatments were compared by "
               + ("one contrast with a single degree of freedom" if k == 1 else f"{k}{kind} contrasts with a single degree of freedom each")
               + ", tested against the error mean square (Gomez and Gomez, 1984)."
               + (" The p values were not adjusted for the number of contrasts." if k > 1 else ""))
    return out, methods, [w.REF_GOMEZ]


def _trend(p: Part, title: str):
    anova, effects, _ = _anova(p, False)
    out = [w._effect_sentences(e, p.phrase, None, None, None)[0] for e in effects]
    fit, doses = p.get("Fitted equations"), p.get("Dose means")
    dfe, top = _error_df(anova), None
    said = []
    for i in range(len(fit.rows)):
        name = fit.s(i, 0)
        j = anova.row(name)
        said.append(f"the {name.lower()} component {_was(anova.p(j)[0])} ({_f(anova, j, dfe)})")
        top = i if anova.p(j)[0] < 0.05 else top
    s = w._join(said)
    out.append(s[0].upper() + s[1:] + ".")
    span = f"doses from {doses.s(0, 0)} to {doses.s(len(doses.rows) - 1, 0)}"
    if top is None:
        out.append(f"No linear, quadratic or cubic trend was found over {span}." if len(fit.rows) > 2 else f"No trend was found over {span}.")
    else:
        eq = f"y = {fit.s(top, 'a')}"
        for col, power in (("b (x)", "x"), ("c (x²)", "x²"), ("d (x³)", "x³"))[:top + 1]:
            b = fit.s(top, col)
            eq += f" − {b[1:]}{power}" if b.startswith("-") else f" + {b}{power}"
        r2 = fit.s(top, "R² of the dose means")
        out.append(f"The response is described by the {fit.s(top, 0).lower()} equation {eq} (R² of the dose means = {r2}), where x is "
                   f"{doses.cols[0]}, for {span}.")
        turn = re.search(r"has its (highest|lowest) point at a dose of ([-+.\de]*\d)", p.note("Trend"))
        if turn:
            out.append(f"The fitted curve has its {turn.group(1)} point at a dose of {turn.group(2)}.")
        lack = fit.p(top)
        if lack and lack[0] < 0.05:
            out.append(f"The lack of fit was still significant (F({fit.s(top, 'Lack of fit df')}, {dfe}) = {fit.s(top, 'Lack of fit F')}, "
                       f"{lack[1]}), so this equation does not describe all the differences between the doses.")
    names = w._join([fit.s(i, 0).lower() for i in range(len(fit.rows))])
    methods = (_trial(title, p, False, doses) + f" The data were subjected to analysis of variance, and the treatment sum of squares was "
               f"split into {names} trends by orthogonal polynomials calculated for the doses used (Gomez and Gomez, 1984).")
    return out, methods, [w.REF_GOMEZ]


def _ancova(p: Part, title: str):
    t, m, b = p.get("Analysis of covariance"), p.get("Adjusted means"), p.get("Regression coefficient")
    x, y = b.s(0, 0), m.cols[3].removeprefix("Mean ")
    of = "the response" if y == "Y" else y
    cov = "the covariate" if x == "X" else x
    dfe, i = _error_df(t), t.row("Treatments (adjusted)")
    pt, pb = t.p(i), b.p(0)
    out = [f"After adjustment for {cov}, treatments {_differed(pt[0])} for {of} ({_f(t, i, dfe)}).",
           _ranking(_means(m, 4), pt[0] < 0.05, noun="adjusted mean")]
    cd = _cd(p.find("SE(d) and C.D. between adjusted means"), "Adjusted treatment means")
    if cd:
        out.append(f"The average critical difference between adjusted means at 5% was {cd[0]}.")
    reg = next(i for i, r in enumerate(t.rows) if str(r[0]).startswith("Regression on "))
    out.append(f"The regression of {of} on {cov} {_was(pb[0])} (b = {b.s(0, 'b')}, {_f(t, reg, dfe)}).")
    slopes = p.find("Test for equal slopes")
    if slopes and slopes.p(0):
        ps, stat = slopes.p(0), _f(slopes, 0, slopes.s(1, "df"))
        out.append(f"The slopes did not differ significantly between treatments ({stat}), so a common slope was used." if ps[0] >= 0.05 else
                   f"The slopes differed significantly between treatments ({stat}), so the differences between adjusted means depend on "
                   f"the value of {cov} and should be interpreted with caution.")
    same = next((q for q in p.tables if q.heading.startswith("Do the treatments differ in")), None)
    if same and same.p(0) and same.p(0)[0] < 0.05:
        out.append(f"The treatments also differed in {cov} (F({same.s(0, 'df')}, {same.s(0, 'Error df')}) = {same.s(0, 'F')}, "
                   f"{same.p(0)[1]}), so the adjustment may remove part of their effect.")
    out += _cv(p)
    design, _ = w._design(title, [], t.rows)
    methods = (f"The experiment was laid out as a {design} with {_replication(m)}. The data were subjected to analysis of covariance with "
               f"{'one covariate' if x == 'X' else x + ' as the covariate'} (Gomez and Gomez, 1984). Treatment means were adjusted to the "
               "overall mean of the covariate and compared at the 5% level of significance by the least significant difference (LSD) test.")
    return out, methods, [w.REF_GOMEZ]


def _repeated(p: Part, title: str):
    a, b, m = p.get("Between plots"), p.get("Within plots"), p.get("Means of treatments at each time")
    fixed, mau, se = p.find("Corrected p values"), p.find("Mauchly"), p.find("SE and C.D.")
    i = a.row("Treatments")
    pt = a.p(i)
    corrected = fixed is not None and (mau is None or mau.p(0) is None or mau.p(0)[0] < 0.05)
    out = [f"Averaged over the times, treatments {_differed(pt[0])} for {p.phrase} ({_f(a, i, _error_df(a, 'Error (a)'))}).",
           _ranking(_means(m, len(m.cols) - 1, range(len(m.rows) - 1)), pt[0] < 0.05, _cd(se, "Treatments"))]
    ps = {}
    for name, subject in (("Time", "The effect of time"), ("Treatments x Time", "The treatment × time interaction")):
        j = b.row(name)
        pv, stat = b.p(j), _f(b, j, _error_df(b, "Error (b)"))
        if corrected:
            pv = fixed.p(fixed.row(name), "p (Greenhouse-Geisser)") or pv
            stat = stat.rsplit(", ", 1)[0] + f", Greenhouse-Geisser corrected {pv[1]}"
        ps[name] = pv[0]
        out.append(f"{subject} {_was(pv[0])} ({stat}).")
    if ps["Treatments x Time"] < 0.05:
        cd = _cd(se, "Treatments at one time")
        out.append("The differences between treatments therefore depended on the time of observation.")
        out += [_ranking(_means(m, c, range(len(m.rows) - 1)), True, cd, lead=f"At {m.cols[c]}, ") for c in range(2, len(m.cols) - 1)]
        if cd:
            out.append(f"The critical difference between treatments at one time was {cd[0]} at 5%.")
    if mau is not None and mau.p(0):
        out.append(f"Mauchly's test {'rejected' if corrected else 'did not reject'} sphericity (W = {mau.s(0, 0)}, {mau.p(0)[1]}).")
    g = p.find("General")
    if g:
        out.append(f"The coefficients of variation were {g.s(0, 1)}% for error (a) and {g.s(0, 2)}% for error (b).")
    design, _ = w._design(title, [], a.rows)
    methods = (f"The experiment was laid out as a {design} with {_replication(m)}, and every plot was observed at {len(m.cols) - 3} times. The "
               "data were subjected to repeated measures analysis of variance, as for a split plot in time (Gomez and Gomez, 1984): treatments were tested against the variation between plots, "
               "and time and the treatment × time interaction against the variation within plots."
               + (" Sphericity was examined with Mauchly's test (Mauchly, 1940)." if mau is not None else "")
               + (" As sphericity was not assumed, the degrees of freedom were corrected with the Greenhouse-Geisser epsilon (Greenhouse and "
                  "Geisser, 1959)." if corrected else "")
               + (" Means were compared using the critical difference (C.D.) at the 5% level of significance." if se else ""))
    return out, methods, [w.REF_GOMEZ] + ([REF_MAUCHLY] if mau is not None else []) + ([REF_GG] if corrected else [])


def _lattice(p: Part, title: str):
    d, t, m = p.get("Design"), p.get("Test of genotypes (REML"), p.get("Genotype means")
    sed, eff, cmp_ = p.find("SE(d) and C.D. of adjusted means"), p.get("Efficiency compared"), p.find("Mean comparison")
    pt = t.p(0)
    out = [f"Genotypes {_differed(pt[0])} for {p.phrase} ({_f(t, 0, t.s(0, 'Error df'))}).",
           _ranking(_means(cmp_, "Adjusted mean") if cmp_ else _means(m, "Adjusted mean (REML)"), pt[0] < 0.05, noun="adjusted mean")]
    cd = _cd(sed, "Average of all pairs")
    tukey = cmp_ is not None and "Tukey" in cmp_.heading
    if cd and not tukey:
        out.append(f"The average critical difference at 5% was {cd[0]}.")
    out.append(f"The efficiency of the lattice relative to a randomized block design was {eff.s(0, 'Relative efficiency over RBD (%)')}%.")
    out += _cv(p, "Efficiency compared")
    test = ("" if cmp_ is None else " Adjusted means were compared at the 5% level of significance by " +
            ("Tukey's honestly significant difference (HSD) test (Tukey, 1949)." if tukey else "the least significant difference (LSD) test."))
    methods = (f"The experiment was laid out as an alpha lattice (resolvable incomplete block) design (Patterson and Williams, 1976) with "
               f"{d.s(0, 'Genotypes')} genotypes in {d.s(0, 'Replications')} replications and blocks of {d.s(0, 'Block size')} plots. The data were "
               "analysed with a mixed model in which blocks within replications were random; the variance components were estimated by "
               "restricted maximum likelihood, REML (Patterson and Thompson, 1971). The error degrees of freedom are those of the intra-block "
               "analysis." + test)
    return out, methods, [REF_REML, REF_ALPHA] + ([w.REF_TUKEY] if tukey else [])


def _ammi(p: Part, title: str):
    t, share, ax = p.get("Combined ANOVA"), p.get("Share of the variation"), p.get("Interaction principal components")
    m, asv = p.get("Genotype means and IPCA"), p.find("AMMI stability value")
    env, gen, ge, rep = (t.row(x) for x in ("Environments", "Genotypes", "Genotypes x Env.", "Replications within Env."))
    dfe = _error_df(t, "Pooled error")
    pe, pg, pi = t.p(env), t.p(gen), t.p(ge)
    rest = f"genotypes {_was(pg[0])} ({_f(t, gen, dfe)}) and the genotype × environment interaction {_was(pi[0])} ({_f(t, ge, dfe)})."
    out = [f"The effect of environments {_was(pe[0])} for {p.phrase} ({_f(t, env, t.s(rep, 'df'))}), that of {rest}" if pe else
           f"For {p.phrase}, the effect of {rest} Environments could not be tested, because the replications within them do not differ.",
           f"Environments accounted for {share.s(0, 2)}%, genotypes for {share.s(1, 2)}% and the interaction for {share.s(2, 2)}% of the "
           "variation among the genotype × environment means.",
           _ranking(_means(m, "Mean"), pg[0] < 0.05, _cd(p.find("SE and C.D. of genotype means"), "Genotypes (vs pooled error)"),
                    lead="Over all environments, " if pg[0] < 0.05 else "")]
    if len(ax.rows) > 1:
        out.append(f"IPCA1 explained {ax.s(0, '% of GE SS')}% and IPCA2 {ax.s(1, '% of GE SS')}% of the interaction sum of squares, "
                   f"together {ax.s(1, 'Cumulative %')}%.")
    sig = [ax.s(i, 0) for i in range(len(ax.rows)) if ax.p(i) and ax.p(i)[0] < 0.05]
    out.append((f"{w._join(sig)} {'was' if len(sig) == 1 else 'were'} significant" if sig else "No axis was significant") + " at 5% (Gollob's F test).")
    if asv and pi[0] < 0.05:
        ysi = "Yield stability index (sum of ranks)"
        least = min(asv.v(i, ysi) for i in range(len(asv.rows)))
        both = [i for i in range(len(asv.rows)) if asv.v(i, ysi) == least]
        out.append(f"{asv.s(0, 0)} had the lowest AMMI stability value ({asv.s(0, 'ASV')}) and was the most stable genotype. "
                   f"{_list([asv.s(i, 0) for i in both])} had the lowest yield stability index ({asv.s(both[0], ysi)}), which combines the ranks for "
                   "mean and stability.")
    elif pi[0] >= 0.05:
        out.append("As the interaction was not significant, the genotypes are compared by their means over the environments and not by stability.")
    e = int(t.v(env, "df")) + 1
    methods = (f"The trial had {len(m.rows)} genotypes in {e} environments, each laid out as a randomized block design (RBD) with "
               f"{int(t.v(rep, 'df')) // e + 1} replications. The data were analysed with the additive main effects and multiplicative interaction "
               "(AMMI) model (Gauch, 1988), with environments as fixed effects and genotypes and the interaction tested against the pooled "
               "error. The interaction axes were tested as proposed by Gollob (1968)."
               + (" Stability was measured by the AMMI stability value, ASV (Purchase et al., 2000)." if asv and pi[0] < 0.05 else ""))
    return out, methods, [REF_GAUCH, REF_GOLLOB] + ([REF_PURCHASE] if asv and pi[0] < 0.05 else [])


def _gge(p: Part, title: str):
    pc, m, won, sec = p.get("Principal components"), p.get("Genotype means"), p.get("Which won where"), p.get("Sectors")
    e = len(won.rows)
    out = [f"The first two principal components explained {pc.s(0, 3)}% (PC1) and {pc.s(1, 3)}% (PC2) of the genotype plus genotype × "
           f"environment variation for {p.phrase}, together {pc.s(1, 'Cumulative %')}%."]
    if pc.v(1, "Cumulative %") < 60:
        out.append("As this is less than 60%, the biplot should be read with caution.")
    means = _means(m, "Mean")
    top = max(means, key=lambda x: x[1])
    out.append(f"{top[0]} had the highest mean over the environments ({top[2]}).")
    rows = [i for i in range(len(sec.rows)) if sec.v(i, "Number")]
    if len(rows) == 1:
        out.append(f"In the which-won-where view, {sec.s(rows[0], 0)} was the predicted winner in all {e} environments.")
    else:
        out.append("In the which-won-where view, the predicted winners were " +
                   _list([f"{sec.s(i, 0)} (in {sec.s(i, 'Environments won')})" for i in rows]) + ".")
    other = [won.s(i, 0) for i in range(e) if won.s(i, 1) != won.s(i, "Highest observed mean")]
    if other:
        out.append(f"In {_list(other)} another genotype had the highest observed mean.")
    methods = (f"The means of {len(m.rows)} genotypes in {e} environments were examined with a GGE biplot (Yan et al., 2000), based on the singular "
               "value decomposition of the environment-centred, unscaled means with symmetric scaling of the scores. The biplot is descriptive; "
               "it does not test the differences between genotypes.")
    return out, methods, [REF_YAN]


# how the title of the analysis begins -> its text
WRITERS = {"Dunnett's test": _dunnett, "Treatment contrasts": _contrasts, "Dose trend": _trend, "Analysis of covariance": _ancova,
           "Repeated measures ANOVA": _repeated, "Alpha Lattice Design": _lattice, "AMMI Analysis": _ammi, "GGE Biplot Analysis": _gge}
_SIGNED = {_dunnett, _contrasts, _trend, _ancova, _repeated, _lattice, _ammi}          # these word results by p


def build(res: Any) -> dict | None:
    """The write-up of one of these analyses; None when the result is of another kind."""
    title, sections = w._sections(res)
    write = next((f for start, f in WRITERS.items() if title.startswith(start)), None)
    if write is None:
        return None
    done = [(p, *write(p, title)) for p in _parts(res, sections)]
    methods = done[0][2]
    if write in _SIGNED:
        methods += " " + w.LEVELS
    refs = list(dict.fromkeys(r for d in done for r in d[3]))
    extra = [_differs(d[0].name, done[0][2], d[2]) for d in done[1:]]
    blocks = [{"heading": p.name or "Results", "paragraphs": [" ".join(s for s in out if s)]} for p, out, _, _ in done]
    return w.assemble(blocks, " ".join([methods, *filter(None, extra)]), refs)


def _differs(name: str, first: str, other: str) -> str:
    """What is different in the methods of a later character: missing plots, a sphericity correction, the ASV ..."""
    new = [s for s in re.split(r"(?<=\.) (?=[A-Z])", other) if s not in first]
    return f"For {name}: {' '.join(new)}" if new else ""
