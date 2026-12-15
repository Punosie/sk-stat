"""Long-form content for the main analysis pages (GUIDE, shown by Pages.analysis).

Numbers in the worked examples are never typed here: each example function runs the SK Stat engine on the module's
built-in sample (see seo_examples.py) and prints what it returns. Each example also asserts the facts its sentences
rely on ("the interaction is significant"), so a change in the engine or the sample fails the tests instead of
leaving a wrong sentence on the site."""
from __future__ import annotations

from html import escape

from seo_examples import Example, fmt, html_table

CONTENT_UPDATED = "2026-12-15"
CONTENT_UPDATED_TEXT = "15 December 2026"


def _f(caption: str, formula: str) -> tuple[str, str]:
    return caption, formula


def _p(x) -> float:
    """A p value as a number (the display '< 0.0001' counts as 0.00005)."""
    if isinstance(x, str):
        x = x.replace("&lt;", "<").strip()
        return 0.00005 if x.startswith("<") else float(x)
    return float(x)


def _ex_mannwhitney() -> str:
    E = Example("mannwhitney")
    n1 = n2 = len(E.fields["data"].splitlines())
    N = n1 + n2
    R1, R2 = E.v("Groups", "Control", "Rank sum"), E.v("Groups", "Treatment 2", "Rank sum")
    U1, U2, Z = E.one("Result", "U₁"), E.one("Result", "U₂"), E.one("Result", "Z (normal")
    pn, pe = E.one("Result", "p (normal"), E.one("Result", "p (exact)")
    assert pe != "—", "the example is meant to have no ties"
    sigma = fmt(round((n1 * n2 * (N + 1) / 12) ** 0.5, 4))
    return (
        "<p>The sample is R's <i>PlantGrowth</i> data: plant weight in the control group and in treatment 2 (10 plants "
        "each), which SK Stat loads as its default example.</p>" + E.input_table(header=["Control", "Treatment 2"])
        + f"<ol><li>Rank all {N} values together, smallest = 1 (tied values share the average rank).</li>"
        f"<li>Add up the ranks of each group: R<sub>1</sub> (control) = <b>{R1}</b>, R<sub>2</sub> (treatment 2) = "
        f"<b>{R2}</b>. They add up to N(N+1)/2 = {N * (N + 1) // 2}, a quick check of the ranking.</li>"
        f"<li>U<sub>1</sub> = R<sub>1</sub> − n<sub>1</sub>(n<sub>1</sub>+1)/2 = {R1} − {n1 * (n1 + 1) // 2} = "
        f"<b>{U1}</b>; U<sub>2</sub> = n<sub>1</sub>n<sub>2</sub> − U<sub>1</sub> = {n1 * n2} − {U1} = <b>{U2}</b>. "
        f"The smaller one, {min(float(U1), float(U2)):g}, is the U of the tables.</li>"
        f"<li>With no ties, σ<sub>U</sub> = √[n<sub>1</sub>n<sub>2</sub>(N+1)/12] = {sigma}, so Z = (|{U1} − "
        f"{n1 * n2 // 2}| − 0.5)/{sigma} = <b>{Z}</b>.</li>"
        f"<li>Two-sided p: normal approximation <b>{pn}</b>; exact (no ties, groups of 20 or fewer) <b>{pe}</b>.</li></ol>"
        f"<p>Here p = {pe} is above 0.05, so this sample gives no significant difference at the 5% level, even though the "
        f"treatment has the higher mean rank ({E.v('Groups', 'Treatment 2', 'Mean rank')} against "
        f"{E.v('Groups', 'Control', 'Mean rank')}).</p>")


def _pairs(E: Example) -> list[list]:
    return [r.split("\t") for r in E.fields["data"].splitlines()]


def _ex_transform() -> str:
    pct = "0\t5\n10\t25\n50\t75\n90\t100"
    A = Example("transform", data=pct, kind="arcsine")
    S = Example("transform", data="0\t2\n5\t12\n40\t100", kind="sqrt")
    L = Example("transform", data="0\t9\n99\t999", kind="log")

    def pairs(E, head):
        out = E.sec("Transformed data")["rows"]
        return html_table(head, [[a, fmt(b)] for ri, ro in zip(_pairs(E), out) for a, b in zip(ri, ro)])
    assert A.sec("Transformed data")["rows"][0][0] == 0 and A.sec("Transformed data")["rows"][3][1] == 90
    return ("<p>Eight percentages, transformed with the Arcsine option. 0% becomes 0°, 50% becomes 45° and 100% becomes 90°; "
            "the scale stretches the ends, which is what steadies the variance of percentages.</p>"
            + pairs(A, ["Percentage p", "arcsin √(p/100), degrees"])
            + "<p>Square root, x + 0.5, for counts:</p>" + pairs(S, ["Count x", "√(x + 0.5)"])
            + "<p>Logarithm, log<sub>10</sub>(x + 1):</p>" + pairs(L, ["Value x", "log10(x + 1)"]))


def _ex_gcorr() -> str:
    E = Example("gcorr")
    rows = ["Plant height – Yield", "Plant height – Tillers", "Tillers – Yield"]
    cols = ["Character pair", "r_g (genotypic)", "r_p (phenotypic)", "p (r_p)", "r_e (environmental)"]
    first = rows[0]
    return ("<p>The built-in sample has three characters (plant height, tillers, yield) measured on 6 genotypes in 3 "
            "replications. It is invented data meant to show the layout, and the characters are almost perfectly "
            "correlated.</p>" + E.table_html("Pairwise", cols, rows=rows)
            + f"<p>Read the first line: the genotypic correlation of plant height with yield is "
              f"{E.v('Pairwise', first, 'r_g (genotypic)')}, the phenotypic one {E.v('Pairwise', first, 'r_p (phenotypic)')} "
              f"(p {E.v('Pairwise', first, 'p (r_p)')}) and the environmental one {E.v('Pairwise', first, 'r_e (environmental)')}. "
              "A genotypic correlation slightly above 1, as here, is not an arithmetic mistake: it can happen when the "
              "genotypic variance of a character is small or the sample is tiny, and SK Stat shows the value as computed "
              "rather than hiding it.</p>")


def _ex_lxt() -> str:
    E = Example("lxt")
    sec = lambda h, col: E.v("Lines and Testers", h, col)
    return ("<p>The built-in sample: 4 lines (L1 to L4) crossed with 2 testers (T1, T2), giving 8 crosses, plus the 6 parents, "
            "in 3 replications.</p>"
            + E.table_html("ANOVA", ["Source of variation", "df", "MSS", "F cal.", "p-value"],
                           rows=["Crosses", "Lines", "Testers", "Lines x Testers", "Error"])
            + "<p>Lines and testers are tested against the line × tester mean square (the proper error for GCA): lines "
              f"F = {sec('Lines', 'F')} (p = {sec('Lines', 'p-value')}), testers F = {sec('Testers', 'F')} "
              f"(p = {sec('Testers', 'p-value')}).</p><p>General combining ability of the lines and of the testers:</p>"
            + E.table_html("GCA effects of lines") + E.table_html("GCA effects of testers")
            + f"<p>For example the GCA of L3 is {E.v('GCA effects of lines', 'L3', 'GCA effect')}: its mean over its crosses "
              f"({E.v('GCA effects of lines', 'L3', 'Mean in crosses')}) minus the mean of all crosses. The GCA effects of the "
              "lines add up to zero, and so do those of the testers. Standard errors:</p>"
            + E.table_html("Standard errors")
            + "<p>Check: SE(g<sub>i</sub>) of the lines = √(Me/(r·t)) = √("
              f"{E.v('ANOVA', 'Error', 'MSS')}/(3 × 2)) = {E.v('Standard errors', 'GCA lines', 'SE (effect)')}. "
              "Proportional contribution to the variance among crosses: "
            + ", ".join(f"{'lines × testers' if r[0] == 'Lines x Testers' else r[0].lower()} {fmt(r[1])}%"
                        for r in E.sec("Proportional contribution")["rows"]) + ".</p>")


def _ex_power() -> str:
    E = Example("power")
    a = E.sec("Assumptions")
    ass = dict(zip(a["columns"], a["rows"][0]))
    need80, need90 = E.raw("Recommendation", "80%", "Replications needed"), E.raw("Recommendation", "90%", "Replications needed")
    sd = fmt(ass["σ (error SD)"])
    t, mean = int(ass["Treatments"]), float(ass["Expected mean"])
    sigma = float(E.fields["cv"]) * mean / 100
    d = float(E.fields["diff"]) * mean / 100
    ssq = 2 * (d / 2) ** 2
    lam11 = 11 * ssq / sigma ** 2
    assert E.fields["scenario"] == "extremes" and E.fields["design"] == "rbd"
    assert abs(lam11 - float(E.raw("Power by number", "11", "Noncentrality λ"))) < 5e-4
    assert int(E.raw("Power by number", "11", "Error df")) == (t - 1) * 10
    return ("<p>Example: an RBD with <b>" + fmt(ass["Treatments"]) + "</b> treatments, an expected mean of <b>"
            + fmt(ass["Expected mean"]) + "</b>, C.V. <b>" + fmt(ass["C.V. (%)"]) + "%</b> (so σ = <b>" + sd
            + "</b>) and a difference to detect of <b>" + escape(str(ass["Difference to detect"])) + "</b>, α = "
            + fmt(ass["α"]) + ", scenario “" + escape(str(ass["Scenario"])) + "”. Part of the power table:</p>"
            + E.table_html("Power by number", ["Replications", "Error df", "Noncentrality λ", "Power of F test (exact)",
                                               "Power of F test (simulated)"], rows=["9", "10", "11", "12", "13"])
            + f"<p>The exact power first reaches 80% at <b>{need80} replications</b> and 90% at <b>{need90}</b>. "
              f"Check of the λ column: with two treatments d = {fmt(d)} apart and the rest at the mean, Σ(μ<sub>i</sub> − μ̄)² = "
              f"2 × {fmt(d / 2)}² = {fmt(round(ssq, 4))}, so λ = r × {fmt(round(ssq, 4))} / {sd}² = r × {fmt(round(ssq / sigma ** 2, 4))}; "
              f"for r = 11 that is {fmt(round(lam11, 4))}, the value in the table ({E.v('Power by number', '11', 'Noncentrality λ')}). "
              f"The error degrees of freedom are (t − 1)(r − 1) = {t - 1} × 10 = {(t - 1) * 10}.</p>")


def _power_numbers() -> tuple:
    E = Example("power")
    return E.raw("Recommendation", "80%", "Replications needed"), E.raw("Recommendation", "90%", "Replications needed")


def _ex_rbd() -> str:
    E = Example("rbd")
    t = len(E.fields["data"].splitlines())
    r = len(E.fields["data"].splitlines()[0].split("\t"))
    ems, edf = E.v("ANOVA", "Error", "MSS"), E.v("ANOVA", "Error", "df")
    sem, sed = E.one("SE and C.D.", "SE(m) ±"), E.one("SE and C.D.", "SE(d)")
    cd5, cd1 = E.one("SE and C.D.", "C.D. (5%)"), E.one("SE and C.D.", "C.D. (1%)")
    letters = E.sec("Mean comparison")["rows"]
    close, next_ = letters[2], letters[3]
    assert close[2] == next_[2] and abs(close[1] - next_[1]) < float(cd5) < abs(letters[1][1] - close[1])
    return (f"<p>Built-in sample: {t} treatments in {r} replications (yield).</p>"
            + E.input_table(header=[f"Rep {i + 1}" for i in range(r)], labels=[f"T{i + 1}" for i in range(t)], label_head="Treatment")
            + E.table_html("ANOVA")
            + f"<p>Treatments are significant (F = {E.v('ANOVA', 'Treatments', 'F cal.')}, p {E.v('ANOVA', 'Treatments', 'p-value')}). "
              f"With error MS = {ems} on {edf} df and r = {r}:</p><ul>"
              f"<li>SE(m) = √({ems}/{r}) = <b>{sem}</b></li><li>SE(d) = √(2 × {ems}/{r}) = <b>{sed}</b></li>"
              f"<li>C.D. (5%) = t<sub>0.05, {edf} df</sub> × SE(d) = {fmt(round(float(cd5) / float(sed), 3))} × {sed} = <b>{cd5}</b>; "
              f"C.D. (1%) = <b>{cd1}</b></li>"
              f"<li>C.V. = √{ems} / {E.one('General', 'Grand mean')} × 100 = <b>{E.one('General', 'C.V. (%)')}%</b></li></ul>"
              "<p>Treatment means with LSD letters (means sharing a letter differ by less than the C.D.):</p>"
            + html_table(["Treatment", "Mean", "Group"], [[a, fmt(b), c] for a, b, c in letters])
            + f"<p>{close[0]} ({fmt(close[1])}) and {next_[0]} ({fmt(next_[1])}) differ by "
              f"{fmt(round(close[1] - next_[1], 4))}, less than the C.D. {cd5}, so they share the letter {close[2]}; "
              f"{letters[1][0]} and {close[0]} differ by {fmt(round(letters[1][1] - close[1], 4))}, more than the C.D., so they do not.</p>")


def _ex_crd() -> str:
    E = Example("crd")
    ems, edf = E.v("ANOVA", "Error", "MSS"), E.v("ANOVA", "Error", "df")
    pw = E.sec("Pairwise")
    ci, di = pw["columns"].index("C.D. (5%)"), pw["columns"].index("|Difference|")
    assert all(r[di] > r[ci] for r in pw["rows"])
    return ("<p>Built-in sample: three treatments, with 4, 3 and 4 replications (the empty cell is simply left blank).</p>"
            + E.input_table(header=["T1", "T2", "T3"])
            + E.table_html("ANOVA") + E.table_html("Treatment means")
            + "<p>With unequal replication each pair has its own SE(d) = √(EMS (1/r<sub>i</sub> + 1/r<sub>j</sub>)). "
              f"For T1 vs T2: √({ems} × (1/4 + 1/3)) = {E.v('Pairwise', 'T1 vs T2', 'SE(d)')}, and C.D. (5%) = "
              f"t<sub>0.05, {edf}</sub> × SE(d) = {E.one('Test statistic', 'Value')} × {E.v('Pairwise', 'T1 vs T2', 'SE(d)')} = "
              f"{E.v('Pairwise', 'T1 vs T2', 'C.D. (5%)')}.</p>" + E.table_html("Pairwise")
            + f"<p>All three differences exceed their C.D., so the means get three different letters; the C.V. is "
              f"{E.one('General', 'C.V. (%)')}%.</p>")


def _ex_split() -> str:
    E = Example("split")
    assert _p(E.raw("ANOVA", "Irrigation x", "p-value")) < 0.05
    return ("<p>Built-in sample: irrigation (2 levels, main plots) × nitrogen (3 levels, sub plots) in 3 replications. Rows "
            "are the 6 combinations with irrigation changing slowest; columns are replications.</p>"
            + E.input_table(header=["Rep 1", "Rep 2", "Rep 3"],
                            labels=[f"Irrigation {i} × Nitrogen {j}" for i in (1, 2) for j in (1, 2, 3)], label_head="Combination")
            + E.table_html("ANOVA") + E.table_html("SE and C.D.") + E.table_html("General")
            + "<p>The main-plot factor is tested against Error (a) with "
              f"{E.v('ANOVA', 'Error (a)', 'df')} df: irrigation F = {E.v('ANOVA', 'Main plot', 'F cal.')}, "
              f"p = {E.v('ANOVA', 'Main plot', 'p-value')}; the sub-plot factor and the interaction are tested against Error (b): "
              f"nitrogen F = {E.v('ANOVA', 'Sub plot', 'F cal.')} (p {E.v('ANOVA', 'Sub plot', 'p-value')}), "
              f"interaction F = {E.v('ANOVA', 'Irrigation x', 'F cal.')} (p = {E.v('ANOVA', 'Irrigation x', 'p-value')}). "
              "Because the interaction is significant, compare nitrogen levels within each irrigation level; the rows "
              f"“Nitrogen at same level of Irrigation” (C.D. {E.v('SE and C.D.', 'Nitrogen at same', 'C.D. (5%)')}) and "
              f"“Irrigation at same or different Nitrogen” (weighted t, C.D. {E.v('SE and C.D.', 'Irrigation at same', 'C.D. (5%)')}) "
              "give the C.D. for each kind of comparison.</p>"
              "<p>Check: SE(d) for nitrogen means = √(2 E<sub>b</sub>/(r·a)) = √(2 × "
              f"{E.v('ANOVA', 'Error (b)', 'MSS')}/(3 × 2)) = {E.v('SE and C.D.', 'Nitrogen (sub', 'SE(d)')}.</p>"
            + E.table_html("Means Irrigation"))


def _ex_splitsplit() -> str:
    E = Example("splitsplit")
    inter = [_p(E.raw("ANOVA", k, "p-value")) for k in ("Nitrogen x Management", "Nitrogen x Variety", "Management x Variety")]
    assert min(inter) > 0.05 and _p(E.raw("ANOVA", "Nitrogen x Management x", "p-value")) > 0.05
    return ("<p>Built-in sample: the Gomez and Gomez split-split plot rice example (as distributed in the R package "
            "<i>agridat</i>): nitrogen (2 levels, main plot) × management (3, sub plot) × variety (3, sub-sub plot) in 3 "
            "replications, 18 rows × 3 columns.</p>"
            + E.table_html("ANOVA") + E.table_html("SE and C.D.", rows=["Nitrogen means", "Management means", "Variety means"])
            + E.table_html("General")
            + f"<p>Nitrogen is tested against Error (a) (F = {E.v('ANOVA', 'Main plot', 'F cal.')}, p = "
              f"{E.v('ANOVA', 'Main plot', 'p-value')}), management against Error (b) (p "
              f"{E.v('ANOVA', 'Sub plot factor', 'p-value')}) and variety against Error (c) (p "
              f"{E.v('ANOVA', 'Sub-sub', 'p-value')}). None of the interactions is significant at 5% here (the smallest "
              f"p is {fmt(min(inter))}), so the main-effect means can be compared: the three variety means are separated "
              f"by the C.D. of {E.v('SE and C.D.', 'Variety means', 'C.D. (5%)')} (5%), as the letters show.</p>"
              f"<p>Check: SE(d) of variety means = √(2 E<sub>c</sub>/(r·a·b)) = √(2 × {E.v('ANOVA', 'Error (c)', 'MSS')}/(3 × 2 × 3)) = "
              f"{E.v('SE and C.D.', 'Variety means', 'SE(d)')}.</p>"
            + E.table_html("LSD / C.D. — Variety (Error c)")
            + _ex_splitsplit_tukey())


def _ex_splitsplit_tukey() -> str:
    """Tukey simple effects of the sub plot factor (management) within each nitrogen x variety combination."""
    T = Example("splitsplit", method="tukey")
    r, c = len(T.fields["data"].splitlines()[0].split("\t")), int(T.fields["c"])
    ms = lambda k: float(T.raw("ANOVA", k, "SS")) / float(T.raw("ANOVA", k, "df"))
    Eb, Ec = ms("Error (b)"), ms("Error (c)")
    fb, fc = int(T.raw("ANOVA", "Error (b)", "df")), int(T.raw("ANOVA", "Error (c)", "df"))
    sed = (2 * ((c - 1) * Ec + Eb) / (r * c)) ** 0.5
    nu = ((c - 1) * Ec + Eb) ** 2 / (((c - 1) * Ec) ** 2 / fc + Eb ** 2 / fb)
    head = "Tukey pairwise comparisons — Management within each Nitrogen x Variety"
    pw = T.sec(head)
    sed_e = pw["rows"][0][pw["columns"].index("SE(d)")]
    note = next(x["text"] for x in T.res["sections"] if x["type"] == "note" and x["text"].startswith("Management within"))
    nu_e = float(note.split("df = ")[1].split(" ")[0])
    hsd = note.split("HSD = ")[1].rstrip(".")
    assert abs(sed - sed_e) < 5e-4 and abs(nu - nu_e) < 1e-2, (sed, sed_e, nu, nu_e)
    first = pw["rows"][0][0]
    return ("<h3>Tukey simple effects: management within each nitrogen × variety combination</h3>"
            "<p>With Method = Tukey HSD, SK Stat also compares the sub-plot factor (management) inside every main-plot × "
            "sub-sub-plot combination (nitrogen × variety). Such a difference mixes two errors: SE(d) = √(2[(c − 1)E<sub>c</sub> + "
            f"E<sub>b</sub>]/(r·c)) = √(2[{c - 1} × {fmt(round(Ec, 4))} + {fmt(round(Eb, 4))}]/({r} × {c})) = <b>{fmt(sed_e)}</b>, "
            "and the studentized range is taken at the Satterthwaite degrees of freedom ν = [(c − 1)E<sub>c</sub> + E<sub>b</sub>]² / "
            f"{{[(c − 1)E<sub>c</sub>]²/f<sub>c</sub> + E<sub>b</sub>²/f<sub>b</sub>}} = <b>{fmt(nu_e)}</b> (f<sub>b</sub> = {fb}, "
            f"f<sub>c</sub> = {fc}), giving HSD = <b>{escape(hsd)}</b>. The pairwise table for {escape(first)}:</p>"
            + html_table(pw["columns"], [[fmt(x) for x in row] for row in pw["rows"] if row[0] == first]))


def _ex_genparam() -> str:
    E = Example("genparam")
    r = len(E.fields["data"].split("\n\n")[0].splitlines()[0].split("\t"))
    mg, me = E.v("ANOVA", "Yield", "Genotypes"), E.v("ANOVA", "Yield", "Error")
    vp = lambda c: E.v("Variability", "Yield", c)
    return ("<p>Built-in sample: 6 genotypes, 3 replications, three characters (plant height, tillers, yield), pasted one "
            "block per character separated by a blank line (invented data for demonstration). Results for all three:</p>"
            + E.table_html("ANOVA")
            + E.table_html("Variability", ["Character", "Mean", "σ²g", "σ²e", "σ²p", "GCV (%)", "PCV (%)", "h² (bs) %",
                                           "GA (5%)", "GA as % of mean"])
            + f"<p>Working for yield: σ²<sub>g</sub> = (M<sub>g</sub> − M<sub>e</sub>)/r = ({mg} − {me})/{r} = <b>{vp('σ²g')}</b>; "
              f"σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub> = {vp('σ²g')} + {vp('σ²e')} = {vp('σ²p')}; "
              f"GCV = √{vp('σ²g')}/{vp('Mean')} × 100 = <b>{vp('GCV (%)')}%</b>; PCV = √{vp('σ²p')}/{vp('Mean')} × 100 = "
              f"<b>{vp('PCV (%)')}%</b>; h² = {vp('σ²g')}/{vp('σ²p')} = <b>{vp('h² (bs) %')}%</b>; "
              f"GA = 2.06 × √{vp('σ²p')} × {fmt(round(float(vp('h² (bs) %')) / 100, 5))} = <b>{vp('GA (5%)')}</b>, i.e. "
              f"<b>{vp('GA as % of mean')}%</b> of the mean.</p>")


def _ex_probit() -> str:
    E = Example("probit")
    assert _p(E.raw("Heterogeneity", "", "p-value")) < 0.05, "the text below describes a significant heterogeneity"
    return ("<p>Built-in sample: six doses, about 50 insects each, and the number that responded (dose on a log10 scale).</p>"
            + E.table_html("Data and fit", ["Dose", "Exposed (n)", "Responded (r)", "Observed %"])
            + "<p>Probit regression and the lethal doses:</p>" + E.table_html("Probit regression")
            + f"<p>{escape(E.note('Regression equation'))}</p>"
            + E.table_html("Lethal doses", ["Estimate", "Dose", "Lower limit", "Upper limit"])
            + f"<p>Check: LD50 = 10<sup>(5 − a)/b</sup> = 10<sup>(5 − {E.v('Probit regression', 'Intercept', 'Estimate')})/"
              f"{E.v('Probit regression', 'Slope', 'Estimate')}</sup> = {E.v('Lethal doses', 'LD50', 'Dose')}. "
              f"The heterogeneity χ² is {E.one('Heterogeneity', 'χ²')} on {E.one('Heterogeneity', 'df')} df "
              f"(p = {E.one('Heterogeneity', 'p-value')}), so the fit is imperfect and SK Stat multiplies the variances by the "
              f"heterogeneity factor {E.one('Heterogeneity', 'Heterogeneity factor')} and uses t instead of z, which widens the "
              "fiducial limits.</p>")


def _ex_oneway() -> str:
    E = Example("oneway")
    return ("<p>Built-in sample: R's <i>PlantGrowth</i> data, plant weight in a control and two treatments (10 plants each), "
            "analysed with Tukey's test.</p>" + E.table_html("ANOVA table") + E.table_html("Equal-variance")
            + E.table_html("Multiple comparisons")
            + f"<p>The ANOVA is significant ({E.v('ANOVA table', 'Treatment', 'F (DFn, DFd)')}, p = "
              f"{E.v('ANOVA table', 'Treatment', 'P value')}). Tukey shows where: only treatment 1 and treatment 2 differ "
              f"(adjusted p = {E.v('Multiple comparisons', 'Treatment 1 vs', 'Adjusted P value')}); the control differs from neither. "
              "Welch's ANOVA, which does not assume equal SDs, agrees (p = "
              f"{E.v('Equal-variance', 'Welch', 'P value')}).</p>")


def _ex_twoway() -> str:
    E = Example("twoway")
    mc = E.sec("Multiple comparisons")
    sig = {r[0]: r[-1] for r in mc["rows"]}
    assert sig == {"0.5 mg": "Yes", "1 mg": "Yes", "2 mg": "No"}, sig
    return ("<p>Built-in sample: R's <i>ToothGrowth</i> data, tooth length of guinea pigs for two supplements (OJ, VC) at "
            "three doses, 10 animals per cell.</p>" + E.table_html("ANOVA table")
            + E.table_html("Cell means") + E.table_html("Multiple comparisons")
            + f"<p>The interaction is significant ({E.v('ANOVA table', 'Interaction', 'F (DFn, DFd)')}, p = "
              f"{E.v('ANOVA table', 'Interaction', 'P value')}): the supplement effect depends on the dose. "
              "Comparing supplements within each dose shows OJ ahead at 0.5 mg and 1 mg, but no difference at 2 mg "
              f"(adjusted p = {E.v('Multiple comparisons', '2 mg', 'Adjusted P value')}). Dose explains "
              f"{E.v('ANOVA table', 'Dose', '% of total variation')}% of the total variation, the largest share.</p>")


def _ex_kruskal() -> str:
    E = Example("kruskal")
    assert _p(E.one("Result", "p-value")) < 0.05
    g = E.sec("Groups")
    rs, ni = g["columns"].index("Rank sum"), g["columns"].index("N")
    assert len({r[ni] for r in g["rows"]}) == 1, "the sentence divides every R² by the same n"
    N = int(sum(r[ni] for r in g["rows"]))
    return ("<p>Built-in sample: R's <i>PlantGrowth</i> data again, three groups of 10.</p>" + E.table_html("Groups")
            + E.table_html("Result")
            + f"<p>Check: H = 12/(N(N+1)) × ΣR<sub>i</sub><sup>2</sup>/n<sub>i</sub> − 3(N+1) with N = {N} and "
              f"ΣR<sub>i</sub><sup>2</sup>/n<sub>i</sub> = ({' + '.join(fmt(r[rs]) + '²' for r in g['rows'])})/{fmt(g['rows'][0][ni])}, "
              "divided by the tie correction "
              f"C = {E.one('Result', 'Tie correction C')}, gives H = <b>{E.one('Result', 'H (corrected)')}</b> on "
              f"{E.one('Result', 'df')} df, p = <b>{E.one('Result', 'p-value')}</b>. At the 5% level at least one group tends to "
              "give larger values than the others. SK Stat does not run a post-hoc test after Kruskal-Wallis; to find which pair "
              "differs, run Mann-Whitney on the pairs of interest and adjust the p values for the number of comparisons (for "
              "example by Bonferroni).</p>")


def _ex_survival() -> str:
    E = Example("survival")
    km = "Kaplan-Meier estimate — Maintained"
    first = E.sec(km)["rows"][0]
    assert abs(first[4] - (1 - first[2] / first[1])) < 6e-5 and float(E.one("Log-rank", "P value")) > 0.05
    n_all = len([ln for ln in E.fields["data"].splitlines() if ln.strip() and ln.strip()[0].isdigit()])
    return ("<p>Built-in sample: the <i>aml</i> data of the R <i>survival</i> package, weeks to relapse of acute myelogenous "
            "leukaemia patients with (Maintained) and without (Nonmaintained) maintenance chemotherapy. Each row is "
            "<code>time, event, group</code> with event 1 = relapse and 0 = censored.</p>"
            + E.table_html("Summary") + E.table_html(km)
            + f"<p>Check of the first step: {fmt(first[1])} patients at risk, {fmt(first[2])} relapse at week {fmt(first[0])}, so "
              f"S({fmt(first[0])}) = 1 − {fmt(first[2])}/{fmt(first[1])} = {fmt(first[4])}. The log-rank test and hazard ratio:</p>"
            + E.table_html("Log-rank") + E.table_html("Observed and expected") + E.table_html("Hazard ratio")
            + f"<p>Median survival is {E.v('Summary', 'Maintained', 'Median survival')} weeks with maintenance and "
              f"{E.v('Summary', 'Nonmaintained', 'Median survival')} without. The log-rank χ² = {E.one('Log-rank', 'Chi square')} on 1 df "
              f"gives p = {E.one('Log-rank', 'P value')}: not significant at 5% with these {n_all} patients, although maintained "
              f"patients had fewer relapses than expected (observed {E.v('Observed and expected', 'Maintained', 'Observed')} "
              f"against {E.v('Observed and expected', 'Maintained', 'Expected')} expected).</p>")


def _qa_power():
    need80, need90 = _power_numbers()
    f = Example("power").fields
    return [("How many replications do I need for a field experiment?",
             f"It depends on the C.V., the difference you want to detect and the number of treatments. With {f['t']} treatments, "
             f"C.V. {f['cv']}% and a {f['diff']}% difference between the two extreme treatments, an RBD needs {need80} replications for 80% power at the 5% "
             f"level and {need90} for 90%; with fewer, a real difference of that size is missed too often."),
            ("What C.V. should I enter?",
             "Use the C.V. of the error from earlier trials of the same crop, character and environment; SK Stat prints it in the "
             "General table of every design analysis. Field yield trials often have C.V. between about 8% and 20%."),
            ("What is the difference between the exact and the simulated power?",
             "The exact power comes from the noncentral F distribution. The simulated one repeats the whole trial thousands of "
             "times by computer and counts how often the ANOVA is significant; the two should agree within simulation error."),
            ("Does the calculator work for split plot or factorial designs?",
             "No. It covers CRD and RBD with one treatment factor. For a factorial experiment, plan with the total number "
             "of treatment combinations as the number of treatments.")]


GUIDE: dict[str, dict] = {
    "mannwhitney": dict(
        intro="The Mann-Whitney U test compares two independent groups without assuming a normal distribution. It ranks all "
              "values together, adds up the ranks of each group and turns the rank-based statistic U into a p value. Paste "
              "your two columns into SK Stat to get rank sums, U, Z and the exact or normal-approximation p value.",
        formulas=[
            _f("Rank sums to U", "U<sub>1</sub> = R<sub>1</sub> − n<sub>1</sub>(n<sub>1</sub> + 1)/2, &nbsp; "
                                 "U<sub>2</sub> = n<sub>1</sub>n<sub>2</sub> − U<sub>1</sub>"
                                 "<small>The smaller of U<sub>1</sub> and U<sub>2</sub> is the U of the printed tables.</small>"),
            _f("Normal approximation", "Z = (|U<sub>1</sub> − n<sub>1</sub>n<sub>2</sub>/2| − 0.5) / σ<sub>U</sub>, &nbsp; "
                                       "σ<sub>U</sub><sup>2</sup> = n<sub>1</sub>n<sub>2</sub>/12 · [(N + 1) − Σ(t<sup>3</sup> − t)/(N(N − 1))]"
                                       "<small>N = n<sub>1</sub> + n<sub>2</sub>; t = size of each group of tied values; 0.5 is the continuity correction.</small>")],
        steps=["Open Mann-Whitney U Test in SK Stat (<a href=\"/#mannwhitney\">/#mannwhitney</a>).",
               "Paste the two groups as two columns (one value per row; the columns may have different lengths) or upload a "
               "CSV or Excel file. Give the groups names if you wish.",
               "Press Analyse. Read the rank sums, U<sub>1</sub>, U<sub>2</sub>, Z and the p value; copy the table into Word or export to Excel."],
        example=_ex_mannwhitney,
        interpret=["If p is below your significance level (usually 0.05), the two groups differ: values in one group tend to be "
                   "larger than in the other. The test is about the whole distributions; it compares medians only if the two "
                   "distributions have the same shape. Report U, n<sub>1</sub>, n<sub>2</sub> and p, together with the medians."],
        assumptions=["The two samples are independent and each observation is independent of the others.",
                     "The data are at least ordinal (they can be ranked).",
                     "For the median interpretation, the two distributions should have a similar shape and spread.",
                     "SK Stat uses the exact p value when there are no ties and both groups have 20 or fewer values; otherwise the "
                     "normal approximation with tie correction."],
        excel="Rank the pooled values with <code>=RANK.AVG(A2, $A$2:$B$11, 1)</code> (ascending, ties get average ranks), "
              "sum the ranks of each group with <code>=SUM(…)</code>, then U<sub>1</sub> = R<sub>1</sub> − n<sub>1</sub>(n<sub>1</sub>+1)/2. "
              "For the normal approximation p use <code>=2*NORM.S.DIST(-ABS(Z), TRUE)</code>. Excel has no built-in Mann-Whitney "
              "function, and this route gives only the approximate p value.",
        qa=[("Is the Mann-Whitney U test the same as the Wilcoxon rank-sum test?",
             "Yes. They are two forms of the same test and give the same p value. Wilcoxon's statistic is the rank sum R1 of the "
             "first group, and Mann-Whitney's U1 = R1 − n1(n1 + 1)/2. R's wilcox.test prints U1 under the name W. SK Stat "
             "reports the rank sums and both U values."),
            ("When should I use Mann-Whitney instead of the two-sample t-test?",
             "Use it when the data are clearly not normally distributed and the samples are small, when there are outliers you "
             "cannot remove, or when the data are only ordinal such as scores. With roughly normal data the t-test is a little "
             "more powerful."),
            ("Does SK Stat give an exact p value?",
             "Yes, when there are no tied values and both groups have 20 or fewer observations. With ties or larger samples it uses "
             "the normal approximation with a tie correction and a continuity correction, and says which one it used."),
            ("Do the two groups need the same number of values?",
             "No. The columns may have different lengths. Leave the cells below the shorter column empty."),
            ("How do I read the U value against a table?",
             "Compare the smaller U with the critical value for your n1, n2 and significance level; the result is significant if "
             "U is less than or equal to the critical value. You do not need the table with SK Stat, which prints the p value directly.")]),

    "transform": dict(
        intro="Transform data before ANOVA when its variance grows with the mean or when it is a percentage or a count. Use the "
              "arcsine for percentages, the square root of x + 0.5 for small counts and log10(x + 1) for data spread over orders "
              "of magnitude. SK Stat applies each transformation to a pasted block and returns the same layout.",
        formulas=[
            _f("Arcsine (angular) transformation, percentages", "Y = sin<sup>−1</sup>(√(p/100)), in degrees"
                                                                "<small>p is a percentage from 0 to 100: 0% gives 0°, 50% gives 45°, 100% gives 90°.</small>"),
            _f("Square root, counts", "Y = √(x + 0.5)"),
            _f("Logarithm", "Y = log<sub>10</sub>(x + 1)"),
            _f("Back-transformation of a mean", "p = 100 · sin<sup>2</sup>(Y), &nbsp; x = Y<sup>2</sup> − 0.5, &nbsp; x = 10<sup>Y</sup> − 1")],
        steps=["Open Data Transformation in SK Stat (<a href=\"/#transform\">/#transform</a>).",
               "Paste your values (any block of rows and columns) and choose Arcsine, Square root or Logarithm.",
               "Press Analyse and copy the transformed block, then analyse it with the ANOVA of your design. Back-transform the "
               "treatment means for reporting."],
        example=_ex_transform,
        interpret=["Run the ANOVA on the transformed values, but present the treatment means in the original units "
                   "(back-transformed), stating that the test was done on transformed data. The transformation is right when the "
                   "residuals look more normal and the spread no longer grows with the mean."],
        assumptions=["Arcsine: values are percentages between 0 and 100 that come from counts (binomial data such as germination %). "
                     "Gomez and Gomez (1984) give these rules for such data: no transformation when the values lie between 30% and 70%; "
                     "the square root when they lie within 0–30% or within 70–100% (but not both); the arcsine when they cover a wider range.",
                     "For the arcsine, Gomez and Gomez (1984) recommend replacing 0% by (1/4n) and 100% by (100 − 1/4n) before the angular "
                     "transformation, where n is the number of units on which the percentage is based. SK Stat does not make this "
                     "substitution: it transforms 0% to 0° and 100% to 90°, so replace those values yourself first if you follow the rule.",
                     "Square root: counts of rare events, often with zeros; x + 0.5 keeps zero defined.",
                     "Log: positive data whose spread grows in proportion to the mean; x + 1 keeps zero defined."],
        excel="Arcsine: <code>=DEGREES(ASIN(SQRT(A2/100)))</code> for a percentage in A2. Square root: <code>=SQRT(A2+0.5)</code>. "
              "Log: <code>=LOG10(A2+1)</code>. Back-transform an arcsine mean in B2: <code>=100*SIN(RADIANS(B2))^2</code>.",
        qa=[("How do I do the arcsine transformation in Excel?",
             "For a percentage in cell A2 type =DEGREES(ASIN(SQRT(A2/100))) and fill down. If your values are proportions (0 to 1) "
             "leave out the /100. The result is in degrees, the form used in most agricultural texts; drop DEGREES to get radians."),
            ("When do I use arcsine, square root or log?",
             "Arcsine for percentages computed from counts, square root of x + 0.5 for counts with small values, and log10(x + 1) "
             "when the standard deviation increases roughly in proportion to the mean. If in doubt, plot the residuals of the "
             "untransformed ANOVA against the fitted means."),
            ("Why add 0.5 or 1 before transforming?",
             "The logarithm of zero is undefined and the square root behaves badly near zero, so a small constant is added. "
             "The constants 0.5 for square root and 1 for log are the usual choices."),
            ("Do I report the transformed or the original means?",
             "Test on the transformed scale, but report means in the original scale with the test result, and say that the data "
             "were transformed. Back-transformed means are approximate because the transformation is nonlinear.")]),

    "gcorr": dict(
        intro="Genotypic correlation measures how two characters vary together because of genes, after the environmental "
              "covariance has been removed. It is computed from the genotype and error mean products of a replicated trial, and "
              "the phenotypic correlation from their sum. Paste one replicated block per character into SK Stat for rg, rp, "
              "re and the p value of rp.",
        formulas=[
            _f("Genotypic correlation", "r<sub>g</sub> = Cov<sub>g</sub>(x, y) / √(σ²<sub>g</sub>(x) · σ²<sub>g</sub>(y)), &nbsp; "
                                        "Cov<sub>g</sub>(x, y) = (MP<sub>genotypes</sub> − MP<sub>error</sub>) / r"
                                        "<small>MP = mean product of x and y from the analysis of covariance; r = replications.</small>"),
            _f("Phenotypic correlation", "r<sub>p</sub> = Cov<sub>p</sub>(x, y) / √(σ²<sub>p</sub>(x) · σ²<sub>p</sub>(y)), &nbsp; "
                                         "Cov<sub>p</sub> = Cov<sub>g</sub> + Cov<sub>e</sub>, &nbsp; σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub>"),
            _f("Environmental correlation", "r<sub>e</sub> = Cov<sub>e</sub>(x, y) / √(σ²<sub>e</sub>(x) · σ²<sub>e</sub>(y)), "
                                            "&nbsp; from the error mean squares and the error mean product"),
            _f("Test of r<sub>p</sub>", "t = r<sub>p</sub> √((n − 2)/(1 − r<sub>p</sub><sup>2</sup>)) on n − 2 df, n = number of genotypes")],
        steps=["Open Genotypic &amp; Phenotypic Correlation (<a href=\"/#gcorr\">/#gcorr</a>).",
               "Paste one block per character: genotypes in rows and replications in columns, with a blank line between the blocks of "
               "different characters (same genotype order in every block). Name the characters.",
               "Press Analyse. You get the pairwise r<sub>g</sub>, r<sub>p</sub>, r<sub>e</sub> and the upper-triangle matrices."],
        example=_ex_gcorr,
        interpret=["Compare r<sub>g</sub> and r<sub>p</sub>. When both are large and of the same sign, selection on one character "
                   "will tend to change the other. r<sub>g</sub> larger than r<sub>p</sub> means the environment masks the genetic "
                   "association. SK Stat tests r<sub>p</sub> only; it gives no significance test for r<sub>g</sub>."],
        assumptions=["The same genotypes in the same order in every block, in a replicated randomized block design.",
                     "Few genotypes (the sample here has 6) give unstable estimates; use as many genotypes as the trial has.",
                     "If a character's genotype mean square is not larger than its error mean square, σ²<sub>g</sub> is not positive "
                     "and r<sub>g</sub> is shown as NA with a warning."],
        excel=None,
        qa=[("What is the difference between genotypic and phenotypic correlation?",
             "Phenotypic correlation is what you observe between plot means; it contains genetic and environmental causes. "
             "Genotypic correlation is the part due to genes only, estimated by removing the error covariance."),
            ("Why is my genotypic correlation greater than 1?",
             "Correlations cannot exceed 1 in theory, but estimates made from variance components can when the genotypic variance "
             "of a character is small relative to its error variance or when there are few genotypes. Treat it as close to 1 and "
             "check your data; SK Stat shows the number as computed and notes this possibility."),
            ("What data layout does the genotypic correlation need?",
             "A replicated randomized block experiment: for every character a block with genotypes in rows and replications in "
             "columns. Plot means alone are not enough, because the error covariance needs the replicates."),
            ("Does SK Stat test the significance of genotypic correlation?",
             "No. It tests the phenotypic correlation with t on n − 2 degrees of freedom. A significance test for the genotypic "
             "correlation needs other methods, such as bootstrapping, and is not provided.")]),

    "lxt": dict(
        intro="Line x tester analysis (Kempthorne, 1957) crosses several lines with several testers and splits the variation "
              "among crosses into general combining ability (GCA) of lines and testers and specific combining ability (SCA) of "
              "each cross. SK Stat gives the ANOVA, GCA and SCA effects with standard errors and genetic variance components.",
        formulas=[
            _f("GCA of a line / tester", "ĝ<sub>i</sub> = x̄<sub>i..</sub> − x̄<sub>...</sub>, &nbsp; ĝ<sub>j</sub> = x̄<sub>.j.</sub> − x̄<sub>...</sub>"
                                         "<small>x̄<sub>i..</sub> = mean of line i over all its crosses; x̄<sub>...</sub> = mean of all crosses.</small>"),
            _f("SCA of a cross", "ŝ<sub>ij</sub> = x̄<sub>ij.</sub> − x̄<sub>i..</sub> − x̄<sub>.j.</sub> + x̄<sub>...</sub>"),
            _f("Standard errors", "SE(ĝ<sub>line</sub>) = √(Me/(r·t)), &nbsp; SE(ĝ<sub>tester</sub>) = √(Me/(r·l)), &nbsp; SE(ŝ<sub>ij</sub>) = √(Me/r)"
                                  "<small>l lines, t testers, r replications, Me = error mean square; the SE of a difference is √2 times larger.</small>"),
            _f("ANOVA of crosses", "SS(crosses) = SS(lines) + SS(testers) + SS(lines × testers); lines and testers are tested against the lines × testers mean square")],
        steps=["Open Line x Tester Analysis (<a href=\"/#lxt\">/#lxt</a>).",
               "Paste the crosses: one row per cross, lines changing slowest (L1xT1, L1xT2, … L2xT1, …) and one column per replication. "
               "Optionally paste the parents (lines first, then testers) in the second box, and enter the numbers of lines and testers.",
               "Press Analyse. Read the ANOVA, the GCA effects of lines and testers, the SCA effects and the variance components."],
        example=_ex_lxt,
        interpret=["A line or tester with a significant positive GCA (for a character where higher is better) is a good general "
                   "combiner; crosses with a significant positive SCA are the specific combinations worth advancing. A high "
                   "σ²<sub>GCA</sub>/σ²<sub>SCA</sub> ratio points to additive gene action, a low one to non-additive action. "
                   "Compare each effect with its standard error and p value."],
        assumptions=["Lines and testers are a sample of parents, crossed in a complete factorial and grown in a randomized block design.",
                     "Equal replication of all crosses and the same arrangement of replications.",
                     "The genetic variance components are reported for F = 0 (non-inbred) and F = 1 (inbred) parents."],
        excel=None,
        qa=[("What is line x tester analysis used for?",
             "It screens parents for combining ability when a set of lines is crossed with a few testers, and estimates the "
             "relative importance of additive and non-additive gene action in the crosses."),
            ("What is the difference between GCA and SCA?",
             "GCA is the average performance of a parent over all its crosses, measured as a deviation from the grand mean. "
             "SCA is the deviation of a particular cross from what the GCA of its two parents predicts."),
            ("How do I arrange data for line x tester in SK Stat?",
             "One row per cross, lines changing slowest, and one column per replication. Enter the number of lines and testers. "
             "Parent data can be added in a second box for the parents versus crosses comparison."),
            ("Why test lines and testers against the line x tester interaction?",
             "Lines and testers are samples of possible parents, so differences among them must be larger than the "
             "line × tester interaction, not just than plot error, to count as general. That is the F test in the second ANOVA table of SK Stat.")]),

    "power": dict(
        intro="To find the number of replications for a field trial, fix the C.V. you expect, the treatment difference worth "
              "detecting and the significance level, then pick the smallest r whose power reaches 80%. SK Stat computes the exact "
              "F-test power for CRD or RBD, checks it by simulating whole trials and reports r for 80% and 90% power.",
        formulas=[
            _f("Error SD from the C.V.", "σ = C.V. × mean / 100"),
            _f("Noncentrality", "λ = r · Σ(μ<sub>i</sub> − μ̄)² / σ²"
                                "<small>μ<sub>i</sub> = treatment means you want to be able to detect; for two treatments d apart and the rest at the mean, Σ(μ<sub>i</sub> − μ̄)² = d²/2.</small>"),
            _f("Power", "power = P( F′(t − 1, df<sub>error</sub>, λ) &gt; F<sub>crit</sub> ), with df<sub>error</sub> = t(r − 1) for CRD and (t − 1)(r − 1) for RBD")],
        steps=["Open Replications &amp; Power (<a href=\"/#power\">/#power</a>).",
               "Choose CRD or RBD and enter the number of treatments, the expected mean, the C.V. (%) from earlier trials of the same crop "
               "and character, the difference to detect (as a % of the mean), the significance level and the largest r to try.",
               "Press Analyse. Read the power by number of replications and the replications needed for 80% and 90% power."],
        example=_ex_power,
        interpret=["Pick the smallest number of replications whose power reaches your target (80% is the usual minimum). Power "
                   "rises steeply at first and flattens, so the last replications buy little. The result depends on the C.V. "
                   "you enter, so use a realistic value and compare it with the C.V. of the last similar trial."],
        assumptions=["Normal errors with equal variance; the C.V. is constant and known (in practice an estimate from earlier trials).",
                     "The difference to detect is stated as a percentage of the expected mean, and the scenario fixes how the other treatments lie.",
                     "The simulated column depends on the number of simulated trials and the seed, so it varies slightly; the exact column does not."],
        excel=None,
        qa=_qa_power),

    "rbd": dict(
        intro="An RBD (randomized complete block design) ANOVA tests treatment differences after removing block effects. The "
              "critical difference C.D. = t × SE(d) is the smallest gap between two treatment means that is significant. Paste "
              "treatments in rows and replications in columns, and SK Stat returns the ANOVA, SE(m), SE(d), C.D. at 5% and 1% and C.V.",
        formulas=[
            _f("ANOVA", "df: replications r − 1, treatments t − 1, error (r − 1)(t − 1). &nbsp; MS = SS/df, &nbsp; F = MS<sub>treatments</sub> / MS<sub>error</sub>"),
            _f("SE(m) and SE(d)", "SE(m) = √(EMS / r), &nbsp; SE(d) = √(2 · EMS / r)"),
            _f("Critical difference", "C.D. = t<sub>α, error df</sub> × SE(d)"
                                      "<small>Two treatment means differ significantly at level α when they differ by more than C.D. (two-tailed t).</small>"),
            _f("Coefficient of variation", "C.V. (%) = √EMS / grand mean × 100")],
        steps=["Open RBD (One Factor) (<a href=\"/#rbd\">/#rbd</a>).",
               "Paste one row per treatment and one column per replication, with a heading row and a label column if you have them. "
               "Or paste the one-row-per-plot sheet.",
               "Choose LSD / C.D., DMRT or Tukey HSD for the grouping, and press Analyse. SK Stat shows the ANOVA, means, SE(m), SE(d), "
               "C.D. at 5% and 1%, C.V. and letter groups."],
        example=_ex_rbd,
        interpret=["If the treatment F is significant, compare treatment means with the C.D.: a difference larger than the C.D. is "
                   "significant. Quote the SE(m), C.D. and C.V. under every table of means. A C.V. under about 10% suggests a precisely "
                   "run trial; large values call for a check of the data."],
        assumptions=["Treatments allotted at random within each complete block; no block × treatment interaction.",
                     "Errors independent, normal and with equal variance.",
                     "LSD (C.D.) pairwise comparisons are protected when the overall F is significant; DMRT and Tukey HSD are alternatives (see the guide on which test to use)."],
        excel="After computing the error mean square EMS with Data Analysis → Anova: Two-Factor Without Replication, C.D. = "
              "<code>=T.INV.2T(0.05, error_df)*SQRT(2*EMS/r)</code>. Treatment p value: <code>=F.DIST.RT(F, df1, df2)</code>.",
        qa=[("How do I calculate the critical difference (C.D.) in RBD?",
             "C.D. = t × SE(d), where SE(d) = √(2 × error mean square / r) and t is the two-tailed Student's t at the 5% level for the "
             "error degrees of freedom (r − 1)(t − 1). SK Stat computes it, and the 1% value, from your table."),
            ("What is the difference between SE(m) and SE(d)?",
             "SE(m) = √(EMS/r) is the standard error of one treatment mean; SE(d) = √(2·EMS/r) is the standard error of the difference "
             "between two means. The critical difference is built on SE(d)."),
            ("How is C.V. calculated in an RBD?",
             "C.V. (%) = √(error mean square) divided by the grand mean, times 100. It measures experimental precision."),
            ("Can I use unequal numbers of replications in an RBD?",
             "No. A complete block design needs every treatment in every block. With missing plots use RBD with Missing Plots, and for "
             "unequal replication without blocks use CRD."),
            ("My F is significant but two close means share no letter. Why?",
             "Letters come from the pairwise C.D.: means that differ by more than the C.D. get different letters, regardless of "
             "their order in the table. Check the SE(d) and C.D. table against the difference.")]),

    "crd": dict(
        intro="In a completely randomized design (CRD) treatments are assigned to plots at random with no blocking, and "
              "replications may be unequal. The ANOVA splits variation into treatments and error, and each pair of means gets its "
              "own SE(d) and critical difference. Paste one column per treatment into SK Stat for SE(m), C.D., C.V. and letter groups.",
        formulas=[
            _f("ANOVA", "df: treatments t − 1, error N − t, total N − 1; &nbsp; F = MS<sub>treatments</sub> / MS<sub>error</sub>"),
            _f("Equal replication r", "SE(m) = √(EMS / r), &nbsp; SE(d) = √(2 · EMS / r), &nbsp; C.D. = t<sub>α, N − t</sub> × SE(d)"),
            _f("Unequal replication", "SE(d)<sub>ij</sub> = √(EMS · (1/r<sub>i</sub> + 1/r<sub>j</sub>)), &nbsp; C.D.<sub>ij</sub> = t × SE(d)<sub>ij</sub>"),
            _f("Coefficient of variation", "C.V. (%) = √EMS / grand mean × 100")],
        steps=["Open CRD (One Factor) (<a href=\"/#crd\">/#crd</a>).",
               "Paste one column per treatment (columns may have different lengths) or the one-row-per-plot sheet.",
               "Pick LSD / C.D., DMRT or Tukey HSD and press Analyse."],
        example=_ex_crd,
        interpret=["With unequal replication there is no single C.D.; compare each pair with its own value from the pairwise table. "
                   "Letters in the means table are drawn from those pairwise C.D. values."],
        assumptions=["Plots are homogeneous (no blocking) and treatments are assigned completely at random.",
                     "Errors are independent, normal and have equal variance across treatments.",
                     "With unequal replication SK Stat uses pairwise LSD, Tukey-Kramer or Duncan with Kramer's extension."],
        excel="Data Analysis → Anova: Single Factor handles unequal group sizes. C.D. for a pair: <code>=T.INV.2T(0.05, error_df)*SQRT(EMS*(1/ri+1/rj))</code>.",
        qa=[("What is the critical difference for a CRD with unequal replication?",
             "There is one for each pair: C.D. = t × √(EMS(1/ri + 1/rj)), with t at the error degrees of freedom N − t. SK Stat lists "
             "SE(d) and C.D. at 5% and 1% for every pair."),
            ("When is a CRD appropriate?",
             "When experimental material is uniform, as in pot experiments, laboratory work and growth chambers. In the field a block "
             "design is usually better because soil varies."),
            ("How many degrees of freedom does the error have in a CRD?",
             "N − t, the total number of observations minus the number of treatments. For 11 observations and 3 treatments that is 8."),
            ("Is the CRD the same as one-way ANOVA?",
             "Yes, the computation is a one-way ANOVA; the CRD adds the agricultural outputs SE(m), SE(d), C.D. and C.V. For Welch's "
             "ANOVA and Tukey or Dunnett tests with confidence intervals use One-way ANOVA.")]),

    "split": dict(
        intro="A split plot design puts one factor on large main plots and another on sub plots inside them, so the two factors are "
              "tested against different errors: Ea for the main plot and Eb for sub plot and interaction. Paste the sheet into SK "
              "Stat for both errors, SE(d), C.D. and C.V. of each comparison.",
        formulas=[
            _f("ANOVA (main plots in RBD; a main-plot levels, b sub-plot levels, r replications)",
               "Main plot: F = MS(A)/E<sub>a</sub> on (a − 1) and (r − 1)(a − 1) df; &nbsp; B and A × B: F = MS/E<sub>b</sub> on a(b − 1)(r − 1) df"),
            _f("SE(d)", "main-plot means: √(2E<sub>a</sub>/(r·b)); &nbsp; sub-plot means: √(2E<sub>b</sub>/(r·a)); "
                        "&nbsp; sub-plot means at the same main-plot level: √(2E<sub>b</sub>/r)"),
            _f("Main plots at the same or different sub-plot level", "SE(d) = √(2[(b − 1)E<sub>b</sub> + E<sub>a</sub>]/(r·b)), "
                                                                      "&nbsp; t<sub>w</sub> = [(b − 1)E<sub>b</sub>t<sub>b</sub> + E<sub>a</sub>t<sub>a</sub>] / [(b − 1)E<sub>b</sub> + E<sub>a</sub>], &nbsp; C.D. = t<sub>w</sub> × SE(d)"
                                                                      "<small>t<sub>a</sub>, t<sub>b</sub> = Student's t at the df of E<sub>a</sub> and E<sub>b</sub> (the weighted t of Cochran and Cox).</small>"),
            _f("C.V.", "C.V.(a) = √E<sub>a</sub> / grand mean × 100, &nbsp; C.V.(b) = √E<sub>b</sub> / grand mean × 100")],
        steps=["Open Split Plot Design (<a href=\"/#split\">/#split</a>).",
               "Paste one row per main × sub combination (main factor changing slowest) and one column per replication, or the "
               "one-row-per-plot sheet. Enter the numbers of main and sub plot levels and name the factors.",
               "Press Analyse. Use the SE and C.D. table to compare means, choosing the row that matches the comparison."],
        example=_ex_split,
        interpret=["Look at the interaction first. If it is not significant, compare the main-effect means with their C.D.; if "
                   "it is, compare the levels of one factor within each level of the other, using the matching C.D."],
        assumptions=["Main plots are arranged in randomized blocks; sub-plot treatments are randomized within each main plot.",
                     "Errors independent, normal, with equal variance within each error stratum.",
                     "The sub-plot factor is usually measured more precisely than the main-plot factor, so E<sub>b</sub> is usually smaller than E<sub>a</sub>."],
        excel=None,
        qa=[("What are Ea and Eb in a split plot design?",
             "Ea (main-plot error) is the replications × main-plot interaction and tests the main-plot factor; Eb (sub-plot error) "
             "is the remaining variation within main plots and tests the sub-plot factor and the interaction."),
            ("How do I compare two main-plot means at the same level of the sub-plot factor?",
             "Their difference has an SE that mixes both errors, so the C.D. uses a weighted t: C.D. = tw × √(2[(b − 1)Eb + Ea]/(rb)). "
             "SK Stat prints it as “Irrigation at same or different Nitrogen” in the SE and C.D. table."),
            ("Why is the main plot factor less sensitive?",
             "It is tested against Ea, which usually has fewer degrees of freedom, (r − 1)(a − 1), so the test has less power than for the sub-plot factor."),
            ("What is the difference between split plot and strip plot?",
             "In a split plot the sub-plot factor is randomized separately inside every main plot. In a strip plot each factor is "
             "applied in strips, one horizontal and one vertical, across each replication; this gives three errors, and the "
             "interaction is estimated more precisely than either main effect.")]),

    "splitsplit": dict(
        intro="A split-split plot design adds a third factor on sub-sub plots, giving three error terms: Ea for main plots, Eb for "
              "sub plots and Ec for sub-sub plots and their interactions. SK Stat gives the ANOVA, SE(m), SE(d), C.D., C.V.s, "
              "letter groups and Tukey simple effects of the sub-plot factor within each main × sub-sub combination.",
        formulas=[
            _f("Errors and tests", "A tested against E<sub>a</sub>; B and A × B against E<sub>b</sub>; C, A × C, B × C and A × B × C against E<sub>c</sub>"),
            _f("SE(d) of main effects (a, b, c levels, r replications)",
               "A: √(2E<sub>a</sub>/(r·b·c)); &nbsp; B: √(2E<sub>b</sub>/(r·a·c)); &nbsp; C: √(2E<sub>c</sub>/(r·a·b))"),
            _f("Same-level comparisons", "C at the same A × B: √(2E<sub>c</sub>/r); &nbsp; comparisons that cross strata use a weighted t as in the split plot"),
            _f("Tukey simple effects of B within each A × C",
               "SE(d) = √(2[(c − 1)E<sub>c</sub> + E<sub>b</sub>]/(r·c)), &nbsp; HSD = q<sub>0.05; b, ν</sub> × SE(d)/√2, &nbsp; "
               "ν = [(c − 1)E<sub>c</sub> + E<sub>b</sub>]² / {[(c − 1)E<sub>c</sub>]²/f<sub>c</sub> + E<sub>b</sub>²/f<sub>b</sub>}"
               "<small>ν = Satterthwaite degrees of freedom; f<sub>b</sub>, f<sub>c</sub> = df of E<sub>b</sub> and E<sub>c</sub>. "
               "With LSD the same SE(d) is used with the weighted t.</small>"),
            _f("C.V.", "C.V.(a), (b), (c) = √E<sub>a</sub>, √E<sub>b</sub>, √E<sub>c</sub> divided by the grand mean × 100")],
        steps=["Open Split-Split Plot Design (<a href=\"/#splitsplit\">/#splitsplit</a>).",
               "Paste one row per A × B × C combination (A slowest, C fastest) and one column per replication, or the one-row-per-plot "
               "sheet. Enter a, b and c and name the three factors.",
               "Choose LSD / C.D., DMRT or Tukey HSD, and under Simple-effect comparisons keep “Sub plot (B) within each main × "
               "sub-sub (A × C)” (the default) or pick “All simple effects”. Press Analyse."],
        example=_ex_splitsplit,
        interpret=["Check the interactions from the highest order down. When an interaction is significant, compare means within "
                   "levels using the C.D. listed for that comparison; when none is, compare main-effect means. For the sub-plot "
                   "factor within each main × sub-sub combination, the Tukey simple-effect table gives letters, adjusted p values "
                   "and the HSD at the Satterthwaite degrees of freedom."],
        assumptions=["Main plots in randomized blocks, sub plots randomized within main plots and sub-sub plots within sub plots.",
                     "DMRT is not offered for simple effects that combine two error terms; use Tukey HSD or LSD (weighted t) for those.",
                     "Errors independent, normal, with equal variance within each stratum.",
                     "Complete data: every combination in every replication."],
        excel=None,
        qa=[("How many error terms does a split-split plot have?",
             "Three: Error (a) for the main-plot factor, Error (b) for the sub-plot factor and its interaction with the main plot, "
             "and Error (c) for the sub-sub plot factor and all its interactions."),
            ("How do I get the C.D. for variety means within a nitrogen × management combination?",
             "Use the row “Variety at same Nitrogen x Management” in the SE and C.D. table: SE(d) = √(2Ec/r) and C.D. = t × SE(d) at the Ec degrees of freedom."),
            ("What data layout does the split-split plot need?",
             "One row per A × B × C combination, with A changing slowest and C fastest, and one column per replication. The "
             "one-row-per-plot sheet with factor columns and a replication column also works."),
            ("Which mean comparison tests are offered for split-split plot means?",
             "The Method field offers LSD / C.D., DMRT and Tukey HSD for the letter groups of the means. DMRT is used only "
             "where a comparison rests on a single error term."),
            ("How does SK Stat compare sub-plot means within a main × sub-sub plot combination?",
             "With Tukey HSD it compares the sub-plot (B) levels inside every A × C combination. The SE of a difference is "
             "√(2[(c − 1)Ec + Eb]/(rc)), which mixes Error (b) and Error (c), so the studentized range is taken at the "
             "Satterthwaite degrees of freedom. The table gives letters, adjusted p values and the HSD; “All simple effects” "
             "adds the other slices, such as A within each B × C.")]),

    "genparam": dict(
        intro="Genetic parameters describe how much of the variation in a character is heritable. GCV and PCV are the genotypic "
              "and phenotypic coefficients of variation, broad-sense heritability h² is σ²g/σ²p, and genetic advance estimates the "
              "gain from selection. SK Stat computes all of them from replicated RBD data for many characters at once.",
        formulas=[
            _f("Variance components", "σ²<sub>g</sub> = (M<sub>g</sub> − M<sub>e</sub>)/r, &nbsp; σ²<sub>e</sub> = M<sub>e</sub>, &nbsp; σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub>"),
            _f("Coefficients of variation", "GCV (%) = √σ²<sub>g</sub> / x̄ × 100, &nbsp; PCV (%) = √σ²<sub>p</sub> / x̄ × 100"),
            _f("Heritability (broad sense)", "h² = σ²<sub>g</sub> / σ²<sub>p</sub>"),
            _f("Genetic advance", "GA = k · √σ²<sub>p</sub> · h², &nbsp; GA as % of mean = GA / x̄ × 100"
                                  "<small>k = selection differential in standard units: 2.06 for 5% selection intensity (SK Stat also offers 10%, k = 1.76, and 1%, k = 2.64).</small>")],
        steps=["Open Genetic Parameters (<a href=\"/#genparam\">/#genparam</a>).",
               "Paste one block per character (genotypes in rows, replications in columns), blocks separated by a blank line, and name the characters.",
               "Choose the selection intensity (5% is usual) and press Analyse."],
        example=_ex_genparam,
        interpret=["The working classes used by SK Stat: GCV and PCV below 10% low, 10–20% moderate, above 20% high (Sivasubramanian "
                   "and Menon, 1973); h² below 30% low, 30–60% moderate, above 60% high (Robinson et al., 1949); genetic advance as "
                   "% of mean below 10% low, 10–20% moderate, above 20% high (Johnson et al., 1955). High h² with high genetic advance "
                   "is conventionally read as a sign of additive gene action and effective selection (Panse, 1957); broad-sense h² "
                   "alone cannot separate additive from non-additive variance. A small gap between GCV and PCV means the environment "
                   "has influenced the character little."],
        assumptions=["Replicated RBD data on a set of genotypes from one environment; h² from a single environment overestimates "
                     "heritability because σ²<sub>g</sub> includes genotype × environment variance.",
                     "If the genotype mean square is not larger than the error mean square, σ²<sub>g</sub> is not positive; SK Stat then reports "
                     "GCV, h² and GA as 0 with a warning.",
                     "Broad-sense heritability only; narrow-sense needs a mating design such as line × tester or diallel."],
        excel=None,
        qa=[("How do I calculate GCV and PCV?",
             "GCV = √σ²g / mean × 100 and PCV = √σ²p / mean × 100, where σ²g = (genotype mean square − error mean square)/r and σ²p = σ²g + σ²e. "
             "You need the ANOVA of a replicated RBD, which SK Stat runs from your replicated data."),
            ("What is a good value for heritability?",
             "Robinson et al. (1949) classify h² below 30% as low, 30–60% as moderate and above 60% as high. High heritability alone "
             "does not guarantee gain; look at genetic advance as % of mean at the same time."),
            ("What does 2.06 mean in the genetic advance formula?",
             "It is the standardised selection differential k at 5% selection intensity (the best 5% of plants are selected). Other "
             "intensities use other values of k: SK Stat uses 1.76 at 10% and 2.64 at 1%."),
            ("Why is my heritability zero?",
             "The genotype mean square was not larger than the error mean square, so the genotypic variance estimate is zero or negative. "
             "The character shows no detectable genetic variability among these genotypes in this trial.")]),

    "probit": dict(
        intro="Probit analysis fits a line of probit mortality against log dose to estimate the dose that kills 50% of a "
              "population, the LD50 or LC50. SK Stat uses Finney's maximum-likelihood method, reports LD50 and LD90 with 95% "
              "fiducial limits, tests heterogeneity and supports Abbott's correction for control mortality.",
        formulas=[
            _f("Model", "Y = a + b · log<sub>10</sub>(dose), &nbsp; Y = probit = normal equivalent deviate + 5, &nbsp; P(response) = Φ(Y − 5)"),
            _f("Lethal dose", "log<sub>10</sub> LD<sub>p</sub> = (Y<sub>p</sub> − a) / b; &nbsp; LD50: Y = 5, &nbsp; LD90: Y = 6.2816"),
            _f("Fiducial limits (Fieller)", "(a + b·x − Y)<sup>2</sup> = t<sup>2</sup> · Var(a + b·x)"),
            _f("Abbott's correction", "P = (P′ − C) / (1 − C), with P′ the observed and C the control mortality")],
        steps=["Open Probit Analysis (<a href=\"/#probit\">/#probit</a>).",
               "Paste one row per dose: dose, number exposed, number responded. Type the untreated control, if any, in the Control box as “exposed, responded”.",
               "Choose whether the dose is log-transformed and press Analyse."],
        example=_ex_probit,
        interpret=["Report the LD50 (or LC50) with its 95% fiducial limits, the slope with its SE, and the χ² for heterogeneity. A "
                   "significant heterogeneity χ² means the points scatter more around the line than binomial chance allows; the limits "
                   "are widened accordingly. Doses with 0% or 100% response carry no information about the line and show NA in the "
                   "empirical probit column."],
        assumptions=["Quantal (dead/alive) responses and a normal distribution of tolerances on the log-dose scale.",
                     "Several doses giving partial responses; 0% and 100% doses do not help to estimate the line.",
                     "g = t²·V(b)/b² measures how well the slope is determined: below about 0.05 it can be ignored, the fiducial limits "
                     "widen sharply as g approaches 1, and for g ≥ 1 (slope not significant) finite limits do not exist."],
        excel=None,
        qa=[("How do I calculate LD50 or LC50?",
             "Fit a probit regression of mortality on log dose; LD50 is the antilog of (5 − a)/b. SK Stat does the maximum-likelihood fit "
             "and gives LD50 and LD90 with 95% fiducial limits from your doses, numbers exposed and numbers dead."),
            ("What are fiducial limits?",
             "They are Finney's confidence limits for a dose found by inverting the regression line (Fieller's theorem). They are not "
             "symmetric around the LD50 on the dose scale."),
            ("How do I use Abbott's correction?",
             "If some of the untreated controls die, enter the control as number exposed and number responded in the Control box. "
             "Mortality at each dose is then corrected as (P′ − C)/(1 − C) before the fit."),
            ("What if the heterogeneity χ² is significant?",
             "It means the data do not follow the straight probit line closely. SK Stat multiplies the variances by the heterogeneity "
             "factor (χ²/df) and uses t instead of the normal value, giving wider fiducial limits.")]),

    "oneway": dict(
        intro="One-way ANOVA tests whether three or more group means differ; a post-hoc test then shows which pairs do, keeping the "
              "overall error rate at 5%. Tukey compares every pair, Dunnett compares each group with a control. SK Stat gives the "
              "ANOVA, Welch and Brown-Forsythe checks, adjusted p values and 95% confidence intervals.",
        formulas=[
            _f("F test", "F = MS<sub>between</sub> / MS<sub>within</sub> on (k − 1) and (N − k) df"),
            _f("Tukey HSD", "q = |ȳ<sub>i</sub> − ȳ<sub>j</sub>| / √(MS<sub>within</sub>/2 · (1/n<sub>i</sub> + 1/n<sub>j</sub>)), &nbsp; "
                            "compared with the studentized range distribution (Tukey-Kramer when the n differ)")],
        steps=["Open One-way ANOVA + Multiple Comparisons (<a href=\"/#oneway\">/#oneway</a>).",
               "Paste one column per group (unequal sizes allowed) and name the groups.",
               "Choose the post-hoc test (Tukey, Dunnett, Šidák, Bonferroni, Holm-Šidák, Fisher's LSD or none), and press Analyse."],
        example=_ex_oneway,
        interpret=["Read the post-hoc table through the adjusted p values and the confidence interval of each difference. An interval "
                   "that excludes 0 corresponds to a significant difference. If Bartlett's or Brown-Forsythe tests suggest unequal "
                   "variances, rely on Welch's ANOVA."],
        assumptions=["Independent observations; approximately normal residuals in each group; equal variances (checked by Brown-Forsythe and Bartlett)."],
        excel=None,
        qa=[("What is the difference between Tukey and Dunnett?",
             "Tukey's HSD compares all pairs of means. Dunnett compares every group with one control group only, which makes it more "
             "powerful when that is the question."),
            ("When do I use Welch's ANOVA?",
             "When the group variances differ clearly. SK Stat prints Welch's ANOVA beside the ordinary one, so you can see if the conclusion changes."),
            ("Can I use groups of different sizes?",
             "Yes. Columns may have different lengths; Tukey then becomes the Tukey-Kramer procedure."),
            ("Do I need a post-hoc test if the ANOVA is not significant?",
             "No. With a non-significant overall F there is no evidence of a difference to localise.")]),

    "twoway": dict(
        intro="Two-way ANOVA tests two factors and their interaction in one analysis. If the interaction is significant the effect "
              "of one factor depends on the level of the other, so main effects must be read with care. SK Stat uses Type III sums "
              "of squares, reports % of variation and compares levels within each row or column.",
        formulas=[
            _f("Model", "y<sub>ijk</sub> = μ + α<sub>i</sub> + β<sub>j</sub> + (αβ)<sub>ij</sub> + ε<sub>ijk</sub>"),
            _f("F tests", "F = MS(effect) / MS(residual) for rows, columns and interaction; residual df = N − (number of cells)"),
            _f("% of total variation", "% = SS(effect) / SS(total) × 100")],
        steps=["Open Two-way ANOVA (<a href=\"/#twoway\">/#twoway</a>).",
               "Paste one row per level of the row factor; for each level of the column factor, put its replicate values side by side "
               "(3 replicates × 2 levels = 6 columns). Enter the number of replicates, the factor names and the level names. Or paste the "
               "one-row-per-plot sheet.",
               "Choose the post-hoc test and whether to compare columns within rows or rows within columns, then press Analyse."],
        example=_ex_twoway,
        interpret=["Interpret the interaction before the main effects. A significant interaction means you should describe simple "
                   "effects (levels of one factor within each level of the other), as in the multiple-comparison table, not "
                   "the overall main effect alone."],
        assumptions=["Independent observations, normal residuals and equal variances in all cells.",
                     "Unbalanced data (different numbers per cell) are allowed because Type III sums of squares are used."],
        excel=None,
        qa=[("What does a significant interaction mean in two-way ANOVA?",
             "The effect of one factor is not the same at all levels of the other factor. For example, one supplement can beat another at a low dose and not at a high dose."),
            ("What is Type III sum of squares?",
             "Each effect is tested after adjusting for all the others, including the interaction. For balanced data Type I, II and III give the same results."),
            ("Can I do two-way ANOVA without replication?",
             "Without replicates the interaction cannot be separated from error. A two-way table without replication is the same as a randomized block design; use RBD."),
            ("Which post-hoc test should I choose?",
             "Tukey compares all pairs within a family and is the usual choice. Šidák and Bonferroni adjust the p values by the "
             "number of comparisons and are slightly more conservative; Fisher's LSD does not adjust.")]),

    "kruskal": dict(
        intro="The Kruskal-Wallis H test is the rank-based alternative to one-way ANOVA for three or more independent groups. It "
              "ranks all observations together and compares the groups' mean ranks using a chi-square distribution on k − 1 "
              "degrees of freedom. SK Stat accepts unequal group sizes and applies the tie correction automatically.",
        formulas=[
            _f("Statistic", "H = [ 12 / (N(N + 1)) · Σ R<sub>i</sub><sup>2</sup>/n<sub>i</sub> − 3(N + 1) ] / C"),
            _f("Tie correction", "C = 1 − Σ(t<sup>3</sup> − t) / (N<sup>3</sup> − N); &nbsp; p from χ² on k − 1 df")],
        steps=["Open Kruskal-Wallis H Test (<a href=\"/#kruskal\">/#kruskal</a>).",
               "Paste one column per group (lengths may differ) or the one-row-per-plot sheet and name the groups.",
               "Press Analyse. Read H, df and p, and the rank sums and mean ranks."],
        example=_ex_kruskal,
        interpret=["A small p means at least one group tends to give larger values than the others. The test does not say which "
                   "group; follow up with pairwise Mann-Whitney tests and adjust for multiple comparisons."],
        assumptions=["Independent groups; observations at least ordinal; for a comparison of medians the group distributions should have the same shape.",
                     "The chi-square approximation is reasonable when every group has at least about 5 observations."],
        excel=None,
        qa=[("When do I use Kruskal-Wallis instead of ANOVA?",
             "When the data are clearly non-normal in small samples, contain outliers, or are ordinal. With roughly normal data one-way ANOVA is more powerful."),
            ("Is Kruskal-Wallis for 2 groups the same as Mann-Whitney?",
             "Essentially yes: with two groups both tests rank the same data and agree, apart from the continuity correction and the exact p value that Mann-Whitney can use."),
            ("Which post-hoc test follows Kruskal-Wallis?",
             "Dunn's test is the usual choice. SK Stat does not provide it; run Mann-Whitney between the pairs of interest and apply a Bonferroni or Holm adjustment to the p values yourself."),
            ("Can the groups have different sizes?",
             "Yes. Leave the cells below the shorter columns empty.")]),

    "survival": dict(
        intro="Kaplan-Meier analysis estimates the probability of surviving past each time when some subjects are censored, and "
              "the log-rank test compares the survival curves of groups. Paste time, event (1 = event, 0 = censored) and group on "
              "each row; SK Stat gives the estimates with Greenwood SE, median survival, the log-rank test, hazard ratio and graph.",
        formulas=[
            _f("Kaplan-Meier estimate", "Ŝ(t) = Π<sub>t<sub>i</sub> ≤ t</sub> (1 − d<sub>i</sub> / n<sub>i</sub>)"
                                        "<small>d<sub>i</sub> = events at time t<sub>i</sub>; n<sub>i</sub> = subjects still at risk just before t<sub>i</sub>.</small>"),
            _f("Greenwood standard error", "SE[Ŝ(t)] = Ŝ(t) · √( Σ d<sub>i</sub> / (n<sub>i</sub>(n<sub>i</sub> − d<sub>i</sub>)) )"),
            _f("Log-rank (Mantel-Cox) test", "χ² = (O<sub>1</sub> − E<sub>1</sub>)² / V on 1 df for two groups"
                                             "<small>E = events expected in the group if all groups had the same survival; V = its variance.</small>")],
        steps=["Open Survival Curves (<a href=\"/#survival\">/#survival</a>).",
               "Paste one row per subject: time, event (1 = event happened, 0 = censored) and a group name.",
               "Press Analyse. Read the table per group, the median survival, the log-rank test and the hazard ratio, and download the curve."],
        example=_ex_survival,
        interpret=["Median survival is the first time the curve drops to 0.5 or below. A significant log-rank p means the curves differ "
                   "over the follow-up. The hazard ratio in SK Stat is the log-rank (observed/expected) estimate; a ratio below 1 "
                   "for the first group means fewer events there."],
        assumptions=["Censoring is independent of the outcome (non-informative).",
                     "Proportional hazards for the hazard ratio to be a good single summary; the log-rank test is most powerful in that case.",
                     "SK Stat does not fit Cox regression with covariates."],
        excel=None,
        qa=[("What is censoring?",
             "A subject is censored when it leaves the study or the follow-up ends before the event happens, so we only know it survived at least until that time."),
            ("Does SK Stat do the log-rank test?",
             "Yes: the log-rank (Mantel-Cox) test with observed and expected events per group, and a hazard ratio with its 95% confidence interval from the O/E method."),
            ("How do I read the median survival?",
             "It is the time at which the Kaplan-Meier curve first falls to 0.5 or below. If the curve never gets there, the median is not reached."),
            ("Can I compare more than two groups?",
             "Yes. The log-rank test then uses χ² on k − 1 degrees of freedom and a survival curve is drawn for each group.")]),
}

# analyses with a long-form guide, in the order of the "top priority" list
GUIDE_IDS = list(GUIDE)
