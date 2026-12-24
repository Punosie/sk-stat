"""Step-by-step guides (/guides/<slug>). Worked-example numbers come from the SK Stat engine or from NumPy/SciPy
calculations that the example asserts agree with the engine; none are typed by hand."""
from __future__ import annotations

import numpy as np
from scipy import stats
from seo_examples import Example, fmt, html_table
from seo_guides import _p

UPDATED = "2026-12-15"


def _m(text: str) -> str:
    return text


def _grid(E: Example, field: str = "data") -> np.ndarray:
    rows = [[float(v) if v.strip() else np.nan for v in ln.split("\t")] for ln in E.fields[field].splitlines() if ln.strip()]
    return np.array(rows)


def r4(x) -> str:
    return fmt(round(float(x), 4))


# ---------------------------------------------------------------------------------------------------- examples
def ex_mann_whitney() -> str:
    data = "12\t14\n15\t19\n15\t21\n18\t22\n20\t25\n\t25"
    E = Example("mannwhitney", data=data, names="A, B")
    x, y = [12, 15, 15, 18, 20], [14, 19, 21, 22, 25, 25]
    allv = np.array(x + y, float)
    ranks = stats.rankdata(allv)
    order = np.argsort(allv, kind="stable")
    rows = [[fmt(float(allv[i])), "A" if i < len(x) else "B", fmt(float(ranks[i]))] for i in order]
    RA, RB = ranks[:5].sum(), ranks[5:].sum()
    assert RA == float(E.raw("Groups", "A", "Rank sum")) and RB == float(E.raw("Groups", "B", "Rank sum"))
    n1, n2 = 5, 6
    N = n1 + n2
    _, counts = np.unique(allv, return_counts=True)
    tie = float(((counts ** 3) - counts).sum())
    assert tie == 12, "the sentence below describes two tied pairs"
    sigma2 = n1 * n2 / 12 * ((N + 1) - tie / (N * (N - 1)))
    U1 = RA - n1 * (n1 + 1) / 2
    z = (abs(U1 - n1 * n2 / 2) - 0.5) / sigma2 ** 0.5
    assert abs(z - float(E.one("Result", "Z (normal"))) < 6e-4
    ref = stats.mannwhitneyu(x, y, method="asymptotic", use_continuity=True)
    assert abs(ref.pvalue - float(E.one("Result", "p (normal"))) < 6e-4
    return (
        "<p>Two small samples with tied values: A = 12, 15, 15, 18, 20 and B = 14, 19, 21, 22, 25, 25 (n<sub>1</sub> = 5, "
        "n<sub>2</sub> = 6). Order all 11 values and give each its rank; tied values share the average of the ranks they occupy.</p>"
        + html_table(["Value", "Group", "Rank"], rows)
        + f"<p>R<sub>A</sub> = <b>{fmt(float(RA))}</b>, R<sub>B</sub> = <b>{fmt(float(RB))}</b> (check: they add up to "
          f"{N * (N + 1) // 2}). U<sub>A</sub> = {fmt(float(RA))} − {n1 * (n1 + 1) // 2} = <b>{fmt(float(U1))}</b> and "
          f"U<sub>B</sub> = {n1 * n2} − {fmt(float(U1))} = {fmt(n1 * n2 - float(U1))}, so the U of the tables is "
          f"{fmt(min(float(U1), n1 * n2 - float(U1)))}.</p>"
          f"<p>Two pairs of values are tied (15 and 25, t = 2 each), so Σ(t³ − t) = {fmt(tie)} and "
          f"σ<sub>U</sub><sup>2</sup> = (5 × 6 / 12) × [12 − {fmt(tie)}/(11 × 10)] = {fmt(round(sigma2, 4))}. "
          f"Z = (|{fmt(float(U1))} − 15| − 0.5) / √{fmt(round(sigma2, 4))} = <b>{E.one('Result', 'Z (normal')}</b> and the two-sided "
          f"p = <b>{E.one('Result', 'p (normal')}</b>. Because of the ties SK Stat uses this normal approximation rather than the exact "
          "p value, and says so under the result. A p above 0.05 means these samples do not show a significant difference.</p>")


def ex_arcsine() -> str:
    pcts = [0, 4, 12, 35, 50, 88, 96, 100]
    E = Example("transform", data="\n".join(map(str, pcts)), kind="arcsine")
    out = [r[0] for r in E.sec("Transformed data")["rows"]]
    ref = np.degrees(np.arcsin(np.sqrt(np.array(pcts) / 100)))
    assert np.allclose(out, ref, atol=5e-5)
    xl = lambda i: f"=DEGREES(ASIN(SQRT(A{i + 2}/100)))"
    tab = html_table(["Percentage (A)", "Excel formula in column B", "Result in B"],
                     [[p, xl(i), fmt(o)] for i, (p, o) in enumerate(zip(pcts, out))])
    reps = [80, 85, 90, 95]
    ang = np.degrees(np.arcsin(np.sqrt(np.array(reps) / 100)))
    back = 100 * np.sin(np.radians(ang.mean())) ** 2
    A = Example("transform", data="\n".join(map(str, reps)), kind="arcsine")
    assert np.allclose([r[0] for r in A.sec("Transformed data")["rows"]], ang, atol=5e-5)
    return (
        "<p>Eight germination percentages in column A of an Excel sheet. SK Stat's Arcsine option gives the same results as the "
        "Excel formula in the second column:</p>" + tab
        + "<p>Back-transforming a treatment mean. Four replicates of one treatment: 80, 85, 90 and 95%. Their angles are "
        + ", ".join(fmt(round(float(a), 4)) for a in ang) + f"°, the mean angle is {fmt(round(float(ang.mean()), 4))}° and "
        f"<code>=100*SIN(RADIANS({fmt(round(float(ang.mean()), 4))}))^2</code> gives <b>{fmt(round(float(back), 2))}%</b>, close to but not the "
        f"same as the arithmetic mean of the percentages ({fmt(float(np.mean(reps)))}%). That is normal: report the back-transformed mean with the note "
        "that the test was run on angles.</p>")


def ex_cd() -> str:
    E = Example("rbd")
    ems, edf = float(E.raw("ANOVA", "Error", "MSS")), int(E.raw("ANOVA", "Error", "df"))
    r = len(E.fields["data"].splitlines()[0].split("\t"))
    t = stats.t.ppf(0.975, edf)
    tdf = [(d, fmt(round(float(stats.t.ppf(0.975, d)), 3)), fmt(round(float(stats.t.ppf(0.995, d)), 3))) for d in (4, 8, 12, 20, 30, 60, 120)]
    cd = t * (2 * ems / r) ** 0.5
    assert abs(cd - float(E.one("SE and C.D.", "C.D. (5%)"))) < 5e-4
    return (
        f"<p>The built-in RBD sample has 5 treatments in {r} replications. The ANOVA gives an error mean square of "
        f"<b>{fmt(ems)}</b> on <b>{edf}</b> error degrees of freedom.</p><ol>"
        f"<li>SE(m) = √(EMS/r) = √({fmt(ems)}/{r}) = <b>{E.one('SE and C.D.', 'SE(m) ±')}</b></li>"
        f"<li>SE(d) = √(2·EMS/r) = √(2 × {fmt(ems)}/{r}) = <b>{E.one('SE and C.D.', 'SE(d)')}</b></li>"
        f"<li>t at 5% (two-tailed) and {edf} df = {fmt(round(float(t), 3))}, so C.D. (5%) = {fmt(round(float(t), 3))} × "
        f"{E.one('SE and C.D.', 'SE(d)')} = <b>{E.one('SE and C.D.', 'C.D. (5%)')}</b>; at 1% C.D. = <b>{E.one('SE and C.D.', 'C.D. (1%)')}</b></li>"
        f"<li>C.V. = √{fmt(ems)} / {E.one('General', 'Grand mean')} × 100 = <b>{E.one('General', 'C.V. (%)')}%</b></li></ol>"
        "<p>Two-tailed Student's t values used for the critical difference (they fall as the error df grow, which is one reason "
        "more replications give a smaller C.D.):</p>" + html_table(["Error df", "t at 5%", "t at 1%"], [list(x) for x in tdf])
        + f"<p>Sentence for a thesis table: “SE(m) ± {E.one('SE and C.D.', 'SE(m) ±')}; C.D. (P = 0.05) {E.one('SE and C.D.', 'C.D. (5%)')}; "
          f"C.V. {E.one('General', 'C.V. (%)')}%.” Treatment means that differ by more than the C.D. are significantly different.</p>")


def ex_heritability() -> str:
    E = Example("genparam")
    cols = ["Character", "Mean", "σ²g", "σ²p", "GCV (%)", "PCV (%)", "h² (bs) %", "GA (5%)", "GA as % of mean"]
    classes = html_table(["Parameter", "Low", "Moderate", "High", "Source"], [
        ["GCV, PCV (%)", "below 10", "10 to 20", "above 20", "Sivasubramanian and Menon (1973)"],
        ["h² broad sense (%)", "below 30", "30 to 60", "above 60", "Robinson et al. (1949)"],
        ["Genetic advance, % of mean", "below 10", "10 to 20", "above 20", "Johnson et al. (1955)"]])
    for c in ("Plant height", "Tillers", "Yield"):
        gcv, pcv = float(E.raw("Variability", c, "GCV (%)")), float(E.raw("Variability", c, "PCV (%)"))
        assert gcv <= pcv
    return ("<p>Results from the built-in sample (6 genotypes, 3 replications, invented data):</p>"
            + E.table_html("Variability", cols)
            + f"<p>For tillers GCV = {E.v('Variability', 'Tillers', 'GCV (%)')}% and PCV = {E.v('Variability', 'Tillers', 'PCV (%)')}%: "
              f"moderate variability, with heritability {E.v('Variability', 'Tillers', 'h² (bs) %')}% (high) and genetic advance "
              f"{E.v('Variability', 'Tillers', 'GA as % of mean')}% of the mean (high). PCV is always at least as large as GCV, because "
              "σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub>; the closer they are, the less the environment has masked the genetic differences.</p>"
              "<p>Working classes used to read the three parameters:</p>" + classes)


def ex_gcorr() -> str:
    E = Example("gcorr")
    blocks = [np.array([[float(v) for v in ln.split("\t")] for ln in b.splitlines()]) for b in E.fields["data"].split("\n\n")]
    x, y = blocks[0], blocks[2]
    t, r = x.shape
    xi, yi = x.mean(1), y.mean(1)
    xm, ym = x.mean(), y.mean()
    ex = x - xi[:, None] - x.mean(0)[None, :] + xm
    ey = y - yi[:, None] - y.mean(0)[None, :] + ym
    mpg = r * ((xi - xm) * (yi - ym)).sum() / (t - 1)
    mpe = (ex * ey).sum() / ((t - 1) * (r - 1))
    msg = lambda z: r * ((z.mean(1) - z.mean()) ** 2).sum() / (t - 1)
    mse = lambda e: (e * e).sum() / ((t - 1) * (r - 1))
    covg, covp = (mpg - mpe) / r, (mpg - mpe) / r + mpe
    vgx, vgy = (msg(x) - mse(ex)) / r, (msg(y) - mse(ey)) / r
    rg = covg / (vgx * vgy) ** 0.5
    rp = covp / ((vgx + mse(ex)) * (vgy + mse(ey))) ** 0.5
    re = mpe / (mse(ex) * mse(ey)) ** 0.5
    pair = "Plant height – Yield"
    assert abs(rg - float(E.raw("Pairwise", pair, "r_g (genotypic)"))) < 6e-5 and abs(rp - float(E.raw("Pairwise", pair, "r_p (phenotypic)"))) < 6e-5
    assert abs(re - float(E.raw("Pairwise", pair, "r_e (environmental)"))) < 6e-5
    rows = [["Mean product, genotypes (MPg)", r4(mpg)],
            ["Mean product, error (MPe)", r4(mpe)],
            ["Cov(g) = (MPg − MPe)/r", r4(covg)], ["Cov(p) = Cov(g) + MPe", r4(covp)],
            ["σ²g plant height = (MSg − MSe)/r", r4(vgx)], ["σ²g yield", r4(vgy)],
            ["σ²p plant height = σ²g + σ²e", r4(vgx + mse(ex))], ["σ²p yield", r4(vgy + mse(ey))]]
    return ("<p>Plant height (x) and yield (y) of the built-in sample, 6 genotypes in 3 replications. Computed from the two "
            "analyses of variance and the analysis of covariance:</p>" + html_table(["Quantity", "Value"], rows)
            + f"<p>r<sub>g</sub> = {r4(covg)} / √({r4(vgx)} × {r4(vgy)}) = <b>{r4(rg)}</b>; "
              f"r<sub>p</sub> = {r4(covp)} / √({r4(vgx + mse(ex))} × {r4(vgy + mse(ey))}) = <b>{r4(rp)}</b>; "
              f"r<sub>e</sub> = MP<sub>e</sub> / √(MSe<sub>x</sub> × MSe<sub>y</sub>) = <b>{r4(re)}</b>. "
              f"These match the {E.v('Pairwise', pair, 'r_g (genotypic)')}, {E.v('Pairwise', pair, 'r_p (phenotypic)')} and "
              f"{E.v('Pairwise', pair, 'r_e (environmental)')} that SK Stat prints for the pair. A value just above 1 for r<sub>g</sub> is "
              "possible with such estimates; read it as essentially perfect genetic association.</p>")


def ex_lxt() -> str:
    E = Example("lxt")
    lab = [f"L{i}xT{j}" for i in range(1, 5) for j in (1, 2)]
    lay = E.input_table(header=["Rep 1", "Rep 2", "Rep 3"], labels=lab, label_head="Cross")
    sca = E.sec("SCA effects")
    best = max(sca["rows"], key=lambda r: r[2])
    gcaL = E.sec("GCA effects of lines")["rows"]
    gcaT = E.sec("GCA effects of testers")["rows"]
    ratio = float(E.raw("Genetic components", "σ²GCA / σ²SCA", "Estimate"))
    assert 0.5 < ratio < 2, "the sentence below says the two variances are of similar size"
    return ("<p>The built-in sample is a 4 lines × 2 testers experiment. Each row is a cross (lines change slowest), each column a "
            "replication; enter 4 for lines and 2 for testers.</p>" + lay
            + "<p>Reading order of the results:</p><ol>"
              "<li><b>ANOVA.</b> Is there variation among crosses, and do lines, testers and their interaction contribute? Here "
              f"crosses F = {E.v('ANOVA', 'Crosses', 'F cal.')} (p {E.v('ANOVA', 'Crosses', 'p-value')}) and lines × testers "
              f"F = {E.v('ANOVA', 'Lines x Testers', 'F cal.')} (p {E.v('ANOVA', 'Lines x Testers', 'p-value')}), so the specific "
              "combinations differ.</li>"
              f"<li><b>GCA effects.</b> The best general combiner among the lines is {max(gcaL, key=lambda r: r[2])[0]} "
              f"(GCA {fmt(max(r[2] for r in gcaL))}) and among the testers {max(gcaT, key=lambda r: r[2])[0]} "
              f"(GCA {fmt(max(r[2] for r in gcaT))}).</li>"
              f"<li><b>SCA effects.</b> The cross with the highest SCA is {best[0]} ({fmt(best[2])}, p = {fmt(best[3])}); compare "
              f"each SCA with its standard error, {E.v('Standard errors', 'SCA', 'SE (effect)')}.</li>"
              f"<li><b>Variance components.</b> σ²<sub>GCA</sub>/σ²<sub>SCA</sub> = {fmt(ratio)} here, so additive and non-additive "
              "variance are of similar size.</li></ol>" + E.table_html("SCA effects"))


def ex_rbd_manual() -> str:
    E = Example("rbd")
    Y = _grid(E)
    t, r = Y.shape
    G = Y.sum()
    CF = G ** 2 / (t * r)
    tss = (Y ** 2).sum() - CF
    rss = (Y.sum(0) ** 2).sum() / t - CF
    trss = (Y.sum(1) ** 2).sum() / r - CF
    ess = tss - rss - trss
    dfs = {"Replications": r - 1, "Treatments": t - 1, "Error": (r - 1) * (t - 1)}
    ms = {"Replications": rss / (r - 1), "Treatments": trss / (t - 1), "Error": ess / ((r - 1) * (t - 1))}
    ss = {"Replications": rss, "Treatments": trss, "Error": ess}
    for k in ss:
        assert abs(ss[k] - float(E.raw("ANOVA", k, "SS"))) < 6e-4, k
    F = ms["Treatments"] / ms["Error"]
    rows = [[k, dfs[k], r4(ss[k]), r4(ms[k]), r4(F) if k == "Treatments" else ""] for k in dfs]
    rows.append(["Total", t * r - 1, r4(tss), "", ""])
    return (f"<p>Built-in sample: {t} treatments in {r} replications. Row totals (treatments), column totals (replications) "
            f"and the grand total G = {fmt(round(float(G), 4))}:</p>"
            + E.input_table(header=[f"Rep {i + 1}" for i in range(r)], labels=[f"T{i + 1}" for i in range(t)], label_head="Treatment")
            + f"<ol><li>Correction factor CF = G²/(t·r) = {fmt(round(float(G), 4))}² / {t * r} = <b>{r4(CF)}</b></li>"
              f"<li>Total SS = ΣY² − CF = <b>{r4(tss)}</b></li>"
              f"<li>Replication SS = Σ(column totals)² / t − CF = <b>{r4(rss)}</b></li>"
              f"<li>Treatment SS = Σ(row totals)² / r − CF = <b>{r4(trss)}</b></li>"
              f"<li>Error SS = Total − Replication − Treatment = <b>{r4(ess)}</b></li></ol>"
            + html_table(["Source", "df", "SS", "MS", "F"], rows)
            + f"<p>Treatment F = {r4(F)} on {t - 1} and {(t - 1) * (r - 1)} df. SK Stat gives {E.v('ANOVA', 'Treatments', 'F cal.')} "
              "(p " + E.v("ANOVA", "Treatments", "p-value") + "), the same result.</p>")


def ex_split_manual() -> str:
    E = Example("split")
    Y = _grid(E)
    a, b = int(E.fields["a"]), int(E.fields["b"])
    r = Y.shape[1]
    arr = Y.reshape(a, b, r)
    G = Y.sum()
    CF = G ** 2 / (a * b * r)
    tss = (Y ** 2).sum() - CF
    rss = (arr.sum((0, 1)) ** 2).sum() / (a * b) - CF
    ass = (arr.sum((1, 2)) ** 2).sum() / (b * r) - CF
    cells_ar = (arr.sum(1) ** 2).sum() / b - CF
    ea = cells_ar - rss - ass
    bss = (arr.sum((0, 2)) ** 2).sum() / (a * r) - CF
    abss = (arr.sum(2) ** 2).sum() / r - CF - ass - bss
    eb = tss - rss - ass - ea - bss - abss
    ss = {"Replications": rss, "Main plot factor": ass, "Error (a)": ea, "Sub plot factor": bss, "Irrigation x": abss, "Error (b)": eb}
    for k, v in ss.items():
        assert abs(v - float(E.raw("ANOVA", k, "SS"))) < 6e-4, k
    df = [r - 1, a - 1, (r - 1) * (a - 1), b - 1, (a - 1) * (b - 1), a * (b - 1) * (r - 1)]
    names = ["Replications", "Irrigation (main plot, A)", "Error (a)", "Nitrogen (sub plot, B)", "Irrigation × Nitrogen", "Error (b)"]
    ms = [v / d for v, d in zip(ss.values(), df)]
    Fa, Fb, Fab = ms[1] / ms[2], ms[3] / ms[5], ms[4] / ms[5]
    rows = [[n, d, r4(v), r4(m), {1: r4(Fa), 3: r4(Fb), 4: r4(Fab)}.get(i, "")]
            for i, (n, d, v, m) in enumerate(zip(names, df, ss.values(), ms))]
    rows.append(["Total", a * b * r - 1, r4(tss), "", ""])
    return (f"<p>Built-in sample: irrigation A (a = {a}, main plot) × nitrogen B (b = {b}, sub plot), r = {r} replications; G = "
            f"{fmt(round(float(G), 4))} and CF = G²/(a·b·r) = <b>{r4(CF)}</b>.</p><ol>"
            f"<li>Total SS = ΣY² − CF = <b>{r4(tss)}</b></li>"
            f"<li>Replication SS = Σ(replication totals)²/(a·b) − CF = <b>{r4(rss)}</b></li>"
            f"<li>A SS = Σ(A totals)²/(b·r) − CF = <b>{r4(ass)}</b></li>"
            f"<li>Error (a) SS = Σ(replication × A totals)²/b − CF − Replication SS − A SS = <b>{r4(ea)}</b></li>"
            f"<li>B SS = Σ(B totals)²/(a·r) − CF = <b>{r4(bss)}</b></li>"
            f"<li>A × B SS = Σ(A × B totals)²/r − CF − A SS − B SS = <b>{r4(abss)}</b></li>"
            f"<li>Error (b) SS = Total − all the above = <b>{r4(eb)}</b></li></ol>" + html_table(["Source", "df", "SS", "MS", "F"], rows)
            + f"<p>F for A uses Error (a): {r4(ms[1])} / {r4(ms[2])} = {r4(Fa)}; F for B and for A × B uses Error (b). SK Stat's ANOVA "
              f"table gives A: {E.v('ANOVA', 'Main plot', 'F cal.')}, B: {E.v('ANOVA', 'Sub plot', 'F cal.')}, A × B: "
              f"{E.v('ANOVA', 'Irrigation x', 'F cal.')}. Comparisons use SE(d) = √(2·E<sub>b</sub>/(r·a)) for B means, "
              f"= √(2 × {r4(ms[5])}/({r} × {a})) = {E.v('SE and C.D.', 'Nitrogen (sub', 'SE(d)')}.</p>")


def ex_which_test() -> str:
    out = {}
    for m in ("lsd", "dmrt", "tukey"):
        E = Example("rbd", method=m)
        out[m] = E
    lsd_rows = out["lsd"].sec("Mean comparison")["rows"]
    dm = {r[0]: r[2] for r in out["dmrt"].sec("Mean comparison")["rows"]}
    tk = {r[0]: r[2] for r in out["tukey"].sec("Mean comparison")["rows"]}
    E0 = out["lsd"]
    ems, edf = float(E0.raw("ANOVA", "Error", "SS")) / float(E0.raw("ANOVA", "Error", "df")), int(E0.raw("ANOVA", "Error", "df"))
    k, r = len(lsd_rows), len(E0.fields["data"].splitlines()[0].split("\t"))
    sem = (ems / r) ** 0.5
    hsd = stats.studentized_range.ppf(0.95, k, edf) * sem
    cd = stats.t.ppf(0.975, edf) * (2 * ems / r) ** 0.5
    rows = [[n, fmt(mean), g, dm[n], tk[n]] for n, mean, g in lsd_rows]
    assert abs(cd - float(E0.one("SE and C.D.", "C.D. (5%)"))) < 5e-4
    means = [m for _, m, _ in lsd_rows]
    diffs = [abs(a - b) for i, a in enumerate(means) for b in means[i + 1:]]
    n_lsd, n_tk = sum(d > cd for d in diffs), sum(d > hsd for d in diffs)
    assert n_lsd > n_tk and len(diffs) == k * (k - 1) // 2
    crit = html_table(["Method", "Critical difference for two means", "Basis"], [
        ["LSD (C.D.)", fmt(round(float(cd), 4)), f"t(0.05, {edf} df) × SE(d)"],
        ["Tukey HSD", fmt(round(float(hsd), 4)), f"q(0.05; {k}, {edf} df) = {fmt(round(float(stats.studentized_range.ppf(0.95, k, edf)), 4))} × SE(m)"],
        ["DMRT", "from " + fmt(round(float(stats.studentized_range.ppf(0.95, 2, edf) * sem), 4)) + " (adjacent means) to "
         + fmt(round(float(stats.studentized_range.ppf(0.95 ** (k - 1), k, edf) * sem), 4)) + " (extremes)",
         "q at protection level (0.95)^(p−1) × SE(m), p = number of steps apart"]])
    return (f"<p>The same RBD sample ({k} treatments, {r} replications, error MS " + fmt(round(ems, 4)) + f" on {edf} df, SE(m) = "
            + fmt(round(float(sem), 4)) + ") analysed with each method; means sharing a letter are not significantly different:</p>"
            + html_table(["Treatment", "Mean", "LSD", "DMRT", "Tukey HSD"], rows) + "<p>The critical values behind the letters:</p>" + crit
            + f"<p>Here LSD declares {n_lsd} of the {len(diffs)} pairs different and Tukey {n_tk}: Tukey's one wide critical difference "
              f"guards against false positives over all {len(diffs)} pairs. All three agree on the clearly different treatments; they differ on the borderline pairs.</p>")


def ex_transform_choice() -> str:
    groups = {"T1": [2, 3, 1, 4], "T2": [10, 14, 8, 12], "T3": [40, 52, 35, 48]}
    rows = []
    sd_raw, sd_sqrt = [], []
    for k, v in groups.items():
        v = np.array(v, float)
        s = np.sqrt(v + 0.5)
        sd_raw.append(v.std(ddof=1)), sd_sqrt.append(s.std(ddof=1))
        rows.append([k, fmt(float(v.mean())), r4(v.std(ddof=1)), r4(s.mean()), r4(s.std(ddof=1))])
    assert max(sd_raw) / min(sd_raw) > 3 * max(sd_sqrt) / min(sd_sqrt)
    chk = Example("transform", data="\n".join(f"{a}\t{b}\t{c}" for a, b, c in zip(*groups.values())), kind="sqrt")
    assert abs(chk.sec("Transformed data")["rows"][0][0] - float(np.sqrt(2.5))) < 5e-5
    return ("<p>Insect counts for three treatments with four replicates each: the larger the mean, the larger the spread.</p>"
            + html_table(["Treatment", "Mean", "SD of counts", "Mean of √(x + 0.5)", "SD of √(x + 0.5)"], rows)
            + f"<p>On the original scale the SD is about {fmt(round(max(sd_raw) / min(sd_raw), 1))} times larger in T3 than in T1, "
              f"which breaks the equal-variance assumption of ANOVA. After √(x + 0.5) the largest and smallest SD differ only by a factor of "
              f"{fmt(round(max(sd_sqrt) / min(sd_sqrt), 1))}, so the transformed data suit ANOVA better.</p>")


def ex_normality() -> str:
    E = Example("colstats")
    raw = [1, 1, 2, 2, 3, 4, 6, 10, 25, 60]
    S = Example("colstats", data="\n".join(map(str, raw)), names="Skewed counts")
    L = Example("transform", data="\n".join(map(str, raw)), kind="log")
    logged = [r[0] for r in L.sec("Transformed data")["rows"]]
    S2 = Example("colstats", data="\n".join(map(str, logged)), names="log10(x + 1)")
    assert _p(S.raw("Normality", "Skewed", "p")) < 0.05 and S.raw("Normality", "Skewed", "Passed?") == "No"
    assert S2.raw("Normality", "log10", "Passed?") == "Yes"
    return ("<p>Built-in sample (R's <i>PlantGrowth</i> weights, 10 plants per group), tested with SK Stat's Column Statistics:</p>"
            + E.table_html("Normality", ["Column", "Shapiro-Wilk W", "p", "Passed?", "Anderson-Darling A²", "p", "Passed?"])
            + "<p>All three groups are consistent with a normal distribution (every p above 0.05). Now a strongly skewed sample, "
              "1, 1, 2, 2, 3, 4, 6, 10, 25, 60:</p>"
            + S.table_html("Normality", ["Column", "Shapiro-Wilk W", "p", "Passed?", "D'Agostino-Pearson K²", "p", "Passed?"])
            + "<p>The same values after log<sub>10</sub>(x + 1):</p>"
            + S2.table_html("Normality", ["Column", "Shapiro-Wilk W", "p", "Passed?", "D'Agostino-Pearson K²", "p", "Passed?"])
            + "<p>The skewed sample fails; the transformed one passes. “Passed” only means no evidence against normality, which with "
              "10 values is weak evidence.</p>")


def ex_km() -> str:
    E = Example("survival")
    km = "Kaplan-Meier estimate — Maintained"
    s = E.sec(km)
    rows = s["rows"]
    assert rows[1][3] == 1 and rows[2][1] == rows[1][1] - rows[1][2] - rows[1][3], "the sentence describes one censoring at row 2"
    prod = 1.0
    for r in rows:
        prod *= 1 - r[2] / r[1]
        assert abs(prod - r[4]) < 6e-5
    return ("<p>Paste one row per subject as <code>time, event, group</code> (event 1 = relapse or death, 0 = censored). The built-in "
            "sample is the <i>aml</i> data from R's <i>survival</i> package. Kaplan-Meier table of the Maintained group:</p>"
            + E.table_html(km)
            + "<p>Each row multiplies the previous survival by (1 − events / at risk): "
            + " × ".join(f"(1 − {fmt(r[2])}/{fmt(r[1])})" for r in rows[:3])
            + f" = {fmt(rows[2][4])} after week {fmt(rows[2][0])}. The patient censored at week {fmt(rows[1][0])} leaves the risk set without lowering the curve, "
              f"so {fmt(rows[2][1])} (not {fmt(rows[2][1] + rows[1][3])}) patients were at risk at week {fmt(rows[2][0])}. Median survival is the first time the curve reaches 0.5 or below: "
              f"{E.v('Summary', 'Maintained', 'Median survival')} weeks (Maintained) and {E.v('Summary', 'Nonmaintained', 'Median survival')} "
              f"(Nonmaintained). Log-rank test: χ² = {E.one('Log-rank', 'Chi square')}, df {E.one('Log-rank', 'df')}, p = {E.one('Log-rank', 'P value')}.</p>")


def ex_replications() -> str:
    rows = []
    for cv in (8, 12, 16, 20):
        E = Example("power", cv=cv, sims=200, rmax=30)
        rows.append([f"{cv}%", E.raw("Recommendation", "80%", "Replications needed"), E.raw("Recommendation", "90%", "Replications needed")])
    needs = [r[1] for r in rows]
    assert needs == sorted(needs) and needs[0] < needs[-1]
    rows2 = []
    for diff in (10, 15, 20, 30):
        E = Example("power", diff=diff, sims=200, rmax=30)
        rows2.append([f"{diff}%", E.raw("Recommendation", "80%", "Replications needed"), E.raw("Recommendation", "90%", "Replications needed")])
    f = Example("power").fields
    assert f["design"] == "rbd" and f["scenario"] == "extremes" and f["alpha"] == "0.05" and f["diff"] == "20" and f["cv"] == "12"
    return (f"<p>RBD with {f['t']} treatments, mean {f['mean']}, α = 5%, two extreme treatments differing and the rest at the mean. "
            f"First, the difference to detect is {f['diff']}% of the mean and the C.V. changes:</p>" + html_table(["C.V.", "Replications for 80% power", "for 90% power"], rows)
            + f"<p>Now the C.V. is {f['cv']}% and the difference to detect changes:</p>"
            + html_table(["Difference to detect (% of mean)", "Replications for 80% power", "for 90% power"], rows2)
            + f"<p>Replications needed grow roughly with the square of the C.V. and fall roughly with the square of the difference: raising "
              f"the C.V. from 8% to 16% took r from {rows[0][1]} to {rows[2][1]} here, and a 15% instead of a 20% difference needs "
              f"{rows2[1][1]} instead of {rows2[2][1]}. “More than 30” means the calculator's largest number of replications (30) "
              "was not enough. These figures are for this example only; run the calculator with your own C.V., mean and number of treatments.</p>")


def ex_probit() -> str:
    A = Example("probit")
    B = Example("probit", control="50, 2")
    h = lambda E, c: E.v("Lethal", "LD50", c)
    return ("<p>The built-in sample has no control row. If 2 of 50 untreated insects died (4% control mortality), type <code>50, 2</code> "
            "in the Control box; SK Stat applies Abbott's correction P = (P′ − C)/(1 − C) to the observed mortality at each dose "
            "before fitting.</p>"
            + html_table(["", "LD50", "Lower 95% limit", "Upper 95% limit"],
                         [["Without control", h(A, "Dose"), h(A, "Lower limit"), h(A, "Upper limit")],
                          ["With control 50, 2", h(B, "Dose"), h(B, "Lower limit"), h(B, "Upper limit")]])
            + "<p>The correction moves the LD50 up, because part of the observed mortality is attributed to natural causes. LD90 and the slope "
              "change as well. Always report whether a control correction was applied.</p>")


def qa_mann_whitney() -> list[tuple[str, str]]:
    E = Example("mannwhitney", data="12\t14\n15\t19\n15\t21\n18\t22\n20\t25\n\t25", names="A, B")
    u = fmt(min(float(E.one("Result", "U₁")), float(E.one("Result", "U₂"))))
    return [("What is the difference between U and the rank sum?",
             "The rank sum R is the sum of the ranks of one group in the pooled ranking. U = R − n(n+1)/2 removes the smallest possible "
             "rank sum, so U counts how often a value of that group beats a value of the other group."),
            ("What do I report for a Mann-Whitney test?",
             "The U value (usually the smaller), the two sample sizes, the p value, and the medians of both groups, for example "
             f"“U = {u}, n1 = 5, n2 = 6, p = {E.one('Result', 'p (normal')}” for the example above.")]


# ---------------------------------------------------------------------------------------------------- guides
GUIDES: list[dict] = [
    dict(slug="mann-whitney-u-test-step-by-step", kind="howto",
         title="Mann-Whitney U Test Step by Step (with Ties and Excel)",
         desc="Do the Mann-Whitney U test by hand and in SK Stat: ranks with ties, U from rank sums, Z, exact vs normal p, a worked example and Excel formulas.",
         h1="Mann-Whitney U test, step by step",
         intro="To run a Mann-Whitney U test, rank all values from both groups together, add the ranks of each group, convert the rank "
               "sum to U with U = R − n(n+1)/2, and turn U into a p value. With ties, use average ranks and a tie-corrected normal "
               "approximation. SK Stat does all of this from two pasted columns.",
         open="mannwhitney", analyses=["mannwhitney", "kruskal", "t2"], terms=["u-statistic", "p-value"],
         steps=["Check the data: two independent groups, values that can be ranked.",
                "Rank all N = n<sub>1</sub> + n<sub>2</sub> values together from smallest to largest; give tied values the average rank.",
                "Add the ranks for each group (R<sub>1</sub>, R<sub>2</sub>).",
                "Compute U<sub>1</sub> = R<sub>1</sub> − n<sub>1</sub>(n<sub>1</sub>+1)/2 and U<sub>2</sub> = n<sub>1</sub>n<sub>2</sub> − U<sub>1</sub>.",
                "For small samples without ties compare min(U<sub>1</sub>, U<sub>2</sub>) with the exact distribution or a table; otherwise compute Z and use the normal distribution.",
                "Report U, n<sub>1</sub>, n<sub>2</sub> and p with the group medians."],
         formulas=[("U", "U<sub>1</sub> = R<sub>1</sub> − n<sub>1</sub>(n<sub>1</sub>+1)/2, &nbsp; U<sub>2</sub> = n<sub>1</sub>n<sub>2</sub> − U<sub>1</sub>"),
                   ("Normal approximation with ties", "Z = (|U<sub>1</sub> − n<sub>1</sub>n<sub>2</sub>/2| − 0.5) / σ<sub>U</sub>, &nbsp; σ<sub>U</sub><sup>2</sup> = n<sub>1</sub>n<sub>2</sub>/12 · [(N+1) − Σ(t³ − t)/(N(N−1))]")],
         example=ex_mann_whitney,
         notes=["Excel: rank with <code>=RANK.AVG(value, all_values, 1)</code>, sum each group's ranks, then apply the formulas above; "
                "<code>=2*NORM.S.DIST(-ABS(Z), TRUE)</code> gives the approximate two-sided p.",
                "Do not use the test to compare means unless you are willing to assume the two distributions differ only by a shift."],
         qa=qa_mann_whitney),

    dict(slug="arcsine-transformation-excel", kind="howto",
         title="Arcsine Transformation in Excel (Formula and Back-Transform)",
         desc="Arcsine (angular) transformation in Excel: =DEGREES(ASIN(SQRT(p/100))), when to use it, the 0% and 100% rule and how to back-transform means.",
         h1="Arcsine transformation in Excel",
         intro="To apply the arcsine transformation in Excel, type =DEGREES(ASIN(SQRT(A2/100))) for a percentage in cell A2 and fill down. "
               "The result is an angle in degrees, used for percentages from counts before ANOVA. Back-transform a mean with "
               "=100*SIN(RADIANS(B2))^2. SK Stat transforms a pasted block the same way.",
         open="transform", analyses=["transform", "rbd", "crd"], terms=["arcsine", "anova"],
         steps=["Put the percentages in one column (values from 0 to 100; for proportions drop the /100).",
                "In the next column enter <code>=DEGREES(ASIN(SQRT(A2/100)))</code> and fill the formula down.",
                "Run the ANOVA on the transformed column (SK Stat: paste it into the RBD or CRD analysis).",
                "Back-transform the treatment means with <code>=100*SIN(RADIANS(B2))^2</code> and report them as percentages, noting that the analysis used angles."],
         formulas=[("Transformation", "Y = sin<sup>−1</sup>(√(p/100)) in degrees"), ("Back-transformation", "p = 100 · sin²(Y)")],
         example=ex_arcsine,
         notes=["Use it for percentages that come from counts (germination, survival, infection). Gomez and Gomez (1984) recommend no transformation when all values lie between 30% and 70%, the square root when they lie within 0–30% or within 70–100% (but not both), and the arcsine when they cover a wider range.",
                "Gomez and Gomez (1984) recommend replacing 0% by (1/4n) and 100% by (100 − 1/4n) before the angular transformation, where n is the number of units on which the percentage is based. SK Stat does not make this substitution (0% becomes 0° and 100% becomes 90°), so replace those values yourself before transforming if you follow the rule.",
                "Percentages that are not counts out of a total (for example a percentage of dry matter) are not binomial, and the arcsine transformation is not meant for them."],
         qa=[("Is the arcsine transformation in degrees or radians?",
              "Agricultural texts use degrees; SK Stat and the Excel formula above return degrees. Radians would give the same ANOVA conclusions but different numbers."),
             ("Why does 100% become 90 degrees?",
              "Because arcsin(√1) = arcsin(1) = 90°, and arcsin(√0) = 0°. The scale is stretched at both ends, which steadies the variance of percentages. SK Stat applies the formula as it is; it does not replace 0% and 100% by the (1/4n) values.")]),

    dict(slug="critical-difference-cd", kind="howto",
         title="How to Calculate Critical Difference (C.D.), SE(m), C.V.",
         desc="Calculate SE(m), SE(d), critical difference (C.D.) at 5% and 1% and C.V. from an ANOVA table, with formulas, a worked RBD example and Excel steps.",
         h1="How to calculate the critical difference (C.D.), SE(m) and C.V.",
         intro="The critical difference is C.D. = t × SE(d), where SE(d) = √(2 × error mean square / r) and t is the two-tailed Student's t "
               "for the error degrees of freedom. When the F test is significant, means differing by more than the C.D. are "
               "significantly different; otherwise write NS. SK Stat prints all of these.",
         open="rbd", analyses=["rbd", "crd", "factorial", "split"], terms=["cd", "sem", "sed", "cv", "ems"],
         steps=["Run the ANOVA of your design and note the error mean square (EMS) and its degrees of freedom.",
                "Compute SE(m) = √(EMS/r) and SE(d) = √(2·EMS/r), with r = replications per treatment mean.",
                "Look up t (two-tailed, 5% or 1%) at the error df, for example with <code>=T.INV.2T(0.05, df)</code> in Excel.",
                "C.D. = t × SE(d). If the F test of the effect is significant, compare each pair of means with it; if not, write NS.",
                "C.V. (%) = √EMS / grand mean × 100."],
         formulas=[("Standard errors", "SE(m) = √(EMS/r), &nbsp; SE(d) = √(2·EMS/r)"), ("Critical difference", "C.D. = t<sub>α, error df</sub> × SE(d)"),
                   ("Unequal replication", "SE(d) = √(EMS(1/r<sub>i</sub> + 1/r<sub>j</sub>))"), ("C.V.", "C.V. (%) = √EMS / grand mean × 100"),
                   ("Excel", "<code>=T.INV.2T(0.05, df)*SQRT(2*EMS/r)</code>")],
         example=ex_cd,
         notes=["In factorial experiments r in the formulas is the number of observations behind each mean being compared (for a main-effect mean, r × the number of levels of the other factors).",
                "In split-plot designs each comparison has its own SE(d) and C.D.; see the split plot guide."],
         qa=[("Is C.D. the same as LSD?",
              "Yes. The critical difference is the least significant difference, t × SE(d). Many Indian texts call it C.D."),
             ("Why does SK Stat show NS instead of a C.D.?",
              "NS means the F test of that effect is not significant at 5% (or at 1% in the 1% column), so no C.D. applies and its means are not separated. This is the usual rule in Indian theses. SE(m), SE(d) and the error df are still shown."),
             ("Which C.D. do I use for a factorial experiment?",
              "The one for the comparison you are making: the main-effect C.D. for means of one factor, and the interaction C.D. for means of combinations. SK Stat lists each with its SE(m), SE(d) and error df.")]),

    dict(slug="heritability-gcv-pcv", kind="article",
         title="Heritability, GCV, PCV & Genetic Advance: Calculate",
         desc="Calculate GCV, PCV, broad-sense heritability and genetic advance from an RBD ANOVA, with formulas, a worked example and the low/moderate/high classes.",
         h1="Heritability, GCV, PCV and genetic advance",
         intro="GCV and PCV are the genotypic and phenotypic coefficients of variation, √σ²g/mean × 100 and √σ²p/mean × 100. Broad-sense "
               "heritability is h² = σ²g/σ²p, and genetic advance is GA = k·√σ²p·h². All come from the genotype and error mean squares "
               "of a replicated RBD, which SK Stat computes for many characters at once.",
         open="genparam", analyses=["genparam", "gcorr", "path", "lxt"], terms=["heritability", "gcv-pcv", "genetic-advance", "ems"],
         steps=["Run the RBD ANOVA of each character and note the genotype mean square M<sub>g</sub> and the error mean square M<sub>e</sub>.",
                "σ²<sub>g</sub> = (M<sub>g</sub> − M<sub>e</sub>)/r; σ²<sub>e</sub> = M<sub>e</sub>; σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub>.",
                "GCV = √σ²<sub>g</sub>/mean × 100 and PCV = √σ²<sub>p</sub>/mean × 100.",
                "h² = σ²<sub>g</sub>/σ²<sub>p</sub>; GA = k·√σ²<sub>p</sub>·h² (k = 2.06 at 5% selection), GAM = GA/mean × 100.",
                "Read the three together using the classes below."],
         formulas=[("Components", "σ²<sub>g</sub> = (M<sub>g</sub> − M<sub>e</sub>)/r, &nbsp; σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub>"),
                   ("GCV and PCV", "GCV = √σ²<sub>g</sub>/x̄ × 100, &nbsp; PCV = √σ²<sub>p</sub>/x̄ × 100"), ("Heritability", "h² = σ²<sub>g</sub>/σ²<sub>p</sub>"),
                   ("Genetic advance", "GA = k·√σ²<sub>p</sub>·h², &nbsp; GAM = GA/x̄ × 100")],
         example=ex_heritability,
         notes=["Heritability from one environment is inflated by genotype × environment variance; confirm with multi-environment data.",
                "By a common convention (Panse, 1957), high heritability with high genetic advance is read as a sign of additive gene action, favourable for selection, and high heritability with low genetic advance as a sign of non-additive action. Broad-sense h² cannot separate the two; a mating design (line x tester, diallel) can."],
         qa=[("Why is PCV always larger than GCV?",
              "Because σ²p = σ²g + σ²e adds the environmental variance to the genotypic one, so √σ²p ≥ √σ²g."),
             ("Can heritability be above 100%?",
              "No. SK Stat estimates h² = σ²g/(σ²g + σ²e), which lies between 0 and 100%; if the genotype mean square is below the error mean square, it reports 0 with a warning.")]),

    dict(slug="genotypic-phenotypic-correlation", kind="article",
         title="Genotypic and Phenotypic Correlation: Formula and Example",
         desc="Calculate genotypic, phenotypic and environmental correlation from mean products and mean squares, with a worked example from real ANOVA values.",
         h1="Genotypic and phenotypic correlation, worked out",
         intro="Genotypic correlation divides the genotypic covariance of two characters, (MP genotypes − MP error)/r, by the geometric "
               "mean of their genotypic variances. Phenotypic correlation uses covariances and variances that include error. You need the "
               "mean products from an analysis of covariance of a replicated RBD; SK Stat computes them from pasted blocks.",
         open="gcorr", analyses=["gcorr", "path", "genparam"], terms=["genotypic-correlation", "gcv-pcv", "ems"],
         steps=["For each character run the RBD ANOVA: genotype and error mean squares.",
                "For each pair run the analysis of covariance: mean products MP<sub>g</sub> (genotypes) and MP<sub>e</sub> (error).",
                "Cov<sub>g</sub> = (MP<sub>g</sub> − MP<sub>e</sub>)/r; σ²<sub>g</sub> = (MS<sub>g</sub> − MS<sub>e</sub>)/r for each character.",
                "r<sub>g</sub> = Cov<sub>g</sub>/√(σ²<sub>g</sub>(x)σ²<sub>g</sub>(y)); r<sub>p</sub> uses Cov<sub>g</sub> + MP<sub>e</sub> and σ²<sub>g</sub> + MS<sub>e</sub>; r<sub>e</sub> uses MP<sub>e</sub> and MS<sub>e</sub>.",
                "Test r<sub>p</sub> with t = r√((n−2)/(1−r²)) on n − 2 df."],
         formulas=[("r<sub>g</sub>", "Cov<sub>g</sub>/√(σ²<sub>g</sub>(x)·σ²<sub>g</sub>(y))"), ("r<sub>p</sub>", "(Cov<sub>g</sub> + MP<sub>e</sub>)/√(σ²<sub>p</sub>(x)·σ²<sub>p</sub>(y))"),
                   ("r<sub>e</sub>", "MP<sub>e</sub>/√(MS<sub>e</sub>(x)·MS<sub>e</sub>(y))")],
         example=ex_gcorr,
         notes=["Use the same genotypes and replications for every character.", "If a character has no genotypic variance (MS<sub>g</sub> ≤ MS<sub>e</sub>), r<sub>g</sub> is undefined; SK Stat shows NA and warns."],
         qa=[("When is genotypic correlation larger than phenotypic correlation?",
              "When the environment hides the genetic association, typically for characters with large error variance. Then r<sub>g</sub> > r<sub>p</sub>."),
             ("Do I need replications for genotypic correlation?",
              "Yes. Without replication the error covariance cannot be estimated, so genotypic and phenotypic correlations cannot be separated.")]),

    dict(slug="line-x-tester-analysis", kind="article",
         title="Line x Tester Analysis: Layout, GCA, SCA and Interpretation",
         desc="Line x tester analysis for plant breeders: arrange crosses, run the ANOVA, read GCA, SCA and variance components, with a worked example.",
         h1="Line x tester analysis: from layout to interpretation",
         intro="Line x tester analysis uses a factorial set of crosses, every line with every tester, grown in replications. It tests "
               "the crosses, splits their variance into lines, testers and lines × testers, and estimates GCA of each parent and SCA of "
               "each cross. In SK Stat paste one row per cross and enter the numbers of lines and testers.",
         open="lxt", analyses=["lxt", "diallel", "genparam"], terms=["gca-sca", "heritability", "anova"],
         steps=["Cross every line with every tester and grow all crosses (and, ideally, the parents) in a randomized block design with the same replications.",
                "Arrange one row per cross, lines changing slowest (L1xT1, L1xT2, …, L2xT1, …) and one column per replication.",
                "Enter the number of lines and testers; optionally paste the parents in the second box.",
                "Read the ANOVA first, then GCA effects, SCA effects and the variance components, in that order."],
         formulas=[("GCA", "ĝ<sub>i</sub> = x̄<sub>i..</sub> − x̄<sub>...</sub>"), ("SCA", "ŝ<sub>ij</sub> = x̄<sub>ij.</sub> − x̄<sub>i..</sub> − x̄<sub>.j.</sub> + x̄<sub>...</sub>"),
                   ("Standard errors", "SE(ĝ<sub>line</sub>) = √(Me/(rt)), SE(ĝ<sub>tester</sub>) = √(Me/(rl)), SE(ŝ) = √(Me/r)")],
         example=ex_lxt,
         notes=["Few testers (2 here) give weak estimates of tester GCA; use enough testers, usually two or more, chosen to represent the population you care about.",
                "Significance of GCA effects is judged against their standard errors; the F tests for lines and testers use the lines × testers mean square.",
                "The ‘degree of dominance’ in the variance-components table assumes the F value shown beside it."],
         qa=[("How many lines and testers do I need?",
              "Enough lines to represent your breeding material, and at least two testers so that tester effects and the lines × testers interaction can be estimated; more of both give more precise estimates."),
             ("Can I analyse the parents too?",
              "Yes. Paste them in the second box (lines first, then testers) to get the parents versus crosses comparison.")]),

    dict(slug="split-plot-anova-step-by-step", kind="howto",
         title="Split Plot ANOVA Step by Step (Ea, Eb and C.D.)",
         desc="Split plot ANOVA by hand: correction factor, sums of squares, error (a) and (b), F tests and SE(d), with a worked example and SK Stat steps.",
         h1="Split plot ANOVA, step by step",
         intro="A split plot ANOVA needs two error terms. Main-plot factor A is tested against Error (a), the replications × A interaction; "
               "sub-plot factor B and A × B are tested against Error (b), the remainder. Calculate the correction factor, the sums of squares "
               "from the right totals, then F ratios. SK Stat does it from a pasted sheet.",
         open="split", analyses=["split", "strip", "splitsplit", "factorial"], terms=["main-plot", "weighted-t", "cd", "ems"],
         steps=["Arrange the data as combinations (A slowest) × replications.", "Compute CF and the total, replication, A, B and A × B sums of squares from the totals.",
                "Error (a) = (replication × A totals) SS − replication SS − A SS.", "Error (b) = total − replication − A − Error (a) − B − A × B.",
                "F(A) = MS(A)/MS(Error a); F(B) and F(A × B) = MS/MS(Error b)."],
         formulas=[("Correction factor", "CF = G²/(a·b·r)"), ("Total SS", "ΣY² − CF"), ("A SS", "Σ(A totals)²/(b·r) − CF"),
                   ("Error (a)", "Σ(rep × A totals)²/b − CF − SS(replications) − SS(A)"), ("B SS", "Σ(B totals)²/(a·r) − CF"),
                   ("A × B SS", "Σ(AB totals)²/r − CF − SS(A) − SS(B)"), ("Error (b)", "Total − replications − A − Error (a) − B − A × B")],
         example=ex_split_manual,
         notes=["Sub-plot comparisons are more precise than main-plot comparisons, because Error (b) is usually smaller than Error (a) and has more df.",
                "A comparison of main-plot means at the same or different sub-plot level mixes both errors and needs a weighted t; SK Stat prints that C.D."],
         qa=[("Why does the main plot have a separate error?",
              "Main plots are the randomization units for factor A, so differences among them must be judged against variation among main plots, the replications × A interaction, not against the smaller sub-plot variation."),
             ("What if I only have one replication?",
              "Error (a) cannot be calculated without replication. A split plot design needs at least two replications.")]),

    dict(slug="rbd-anova-step-by-step", kind="howto",
         title="RBD ANOVA Step by Step: CF, SS, F Test and C.D.",
         desc="Randomized block ANOVA by hand: correction factor, total, replication, treatment and error SS, F test and C.D., with a worked example.",
         h1="RBD ANOVA, step by step",
         intro="To analyse a randomized block design, compute the correction factor CF = G²/(t·r), then the total, replication and treatment "
               "sums of squares from the grand, column and row totals; error is what remains. F = treatment MS / error MS. SK Stat gives the "
               "table, SE(m), C.D. and C.V. from pasted treatments × replications.",
         open="rbd", analyses=["rbd", "crd", "lsd", "missrbd"], terms=["anova", "ems", "cd", "block"],
         steps=["Arrange treatments in rows and replications in columns.", "Compute G (grand total) and CF = G²/(t·r).",
                "Total SS = ΣY² − CF; replication SS = Σ(column totals)²/t − CF; treatment SS = Σ(row totals)²/r − CF.",
                "Error SS = Total − replication − treatment; error df = (r − 1)(t − 1).", "F = MS(treatments)/MS(error); compare with F(t − 1, error df) or read the p value."],
         formulas=[("Correction factor", "CF = G²/(t·r)"), ("Sums of squares", "Total = ΣY² − CF; Rep = ΣR²/t − CF; Trt = ΣT²/r − CF; Error = Total − Rep − Trt"),
                   ("F", "F = MS<sub>trt</sub>/MS<sub>error</sub>, with (t − 1) and (t − 1)(r − 1) df"), ("p in Excel", "<code>=F.DIST.RT(F, df1, df2)</code>")],
         example=ex_rbd_manual,
         notes=["The replication F is not a test of interest; it shows whether blocking removed variation.", "After a significant treatment F, compare means with the C.D. (see the C.D. guide)."],
         qa=[("What if a plot is missing?",
              "A complete-block ANOVA needs every treatment in every block. Use RBD with Missing Plots, which estimates the missing value by least squares and corrects the degrees of freedom."),
             ("What is the relative efficiency of RBD over CRD?",
              "It compares the precision of blocking with that of complete randomization. SK Stat prints it under the RBD results.")]),

    dict(slug="lsd-dmrt-tukey-which-test", kind="article",
         title="LSD, DMRT or Tukey HSD: Which Mean Comparison Test?",
         desc="Compare LSD (C.D.), Duncan's multiple range test and Tukey's HSD: how each works, how strict it is, a worked comparison and which to use.",
         h1="LSD, DMRT or Tukey HSD: which test should you use?",
         intro="LSD (critical difference) compares each pair at the full 5% level and is the least strict; Tukey's HSD controls the error rate "
               "over all pairs and is the most conservative; Duncan's DMRT lies between. Use LSD after a significant F for planned "
               "comparisons, Tukey when you test every pair and must avoid false positives. SK Stat offers all three.",
         open="rbd", analyses=["rbd", "crd", "oneway", "factorial"], terms=["lsd", "dmrt", "tukey", "dunnett", "cd"],
         steps=["Run the ANOVA; continue only if the treatment effect is of interest.", "Choose the method in the Method field of the design analysis (LSD / C.D., DMRT or Tukey HSD).",
                "Read the letter groups: means sharing a letter are not significantly different.", "State the method in your methods section and the error rate."],
         formulas=[("LSD", "C.D. = t<sub>α, df</sub> √(2·EMS/r)"), ("Tukey HSD", "HSD = q<sub>α; k, df</sub> √(EMS/r)"),
                   ("DMRT", "R<sub>p</sub> = q<sub>p</sub> √(EMS/r), with the studentized range at protection level (1 − α)<sup>p−1</sup>")],
         example=ex_which_test,
         notes=["The choice should be made before seeing the data and matched to the question; do not run all three and pick the one that gives the letters you like.",
                "Comparisons with a control only: use Dunnett (One-way ANOVA analysis)."],
         qa=[("Is DMRT acceptable for my thesis?",
              "DMRT is widely used in agricultural theses, but statisticians prefer methods with a clearer error-rate control such as Tukey. Follow your department's convention and report the method used."),
             ("Why does LSD give more letters than Tukey?",
              "LSD uses a smaller critical difference, so it declares more pairs different. Tukey's single larger value protects against false positives across all pairs.")]),

    dict(slug="choosing-a-data-transformation", kind="article",
         title="Choosing a Data Transformation Before ANOVA",
         desc="Which transformation before ANOVA: arcsine for percentages, square root for counts, log for skewed data. How to check, with a worked example.",
         h1="Choosing a data transformation before ANOVA",
         intro="Transform data when residuals are skewed or when the spread grows with the mean. Use the arcsine for percentages from counts, "
               "the square root of x + 0.5 for small counts and log10(x + 1) for positive, right-skewed data. Choose by looking at the "
               "standard deviation against the mean, then check the residuals again after transforming.",
         open="transform", analyses=["transform", "colstats", "rbd", "crd"], terms=["arcsine", "anova"],
         steps=["Compute the mean and SD of each treatment; plot SD against mean.", "If SD grows with the mean: square root (counts, SD² ≈ mean) or log (SD ≈ proportional to mean).",
                "If the data are percentages from counts: arcsine.", "Transform, redo the ANOVA and check normality and equal spread again.",
                "Report means back-transformed and say which transformation you used."],
         formulas=[("Arcsine", "sin<sup>−1</sup>√(p/100) in degrees"), ("Square root", "√(x + 0.5)"), ("Log", "log<sub>10</sub>(x + 1)")],
         example=ex_transform_choice,
         notes=["Percentages that all lie between 30% and 70% need no transformation (Gomez and Gomez, 1984).", "If no transformation helps, use a non-parametric test (Kruskal-Wallis or Friedman) or a different model."],
         qa=[("Can I transform if the data are already normal?",
              "There is no reason to; a transformation changes the scale of inference. Transform only to meet the assumptions."),
             ("Which transformation for counts with many zeros?",
              "√(x + 0.5) is the usual choice for counts with zeros. For very skewed counts log10(x + 1) is an alternative.")]),

    dict(slug="normality-test-before-anova", kind="article",
         title="Normality Test Before ANOVA: Shapiro-Wilk and What to Do",
         desc="Check normality before ANOVA with Shapiro-Wilk, D'Agostino-Pearson and Anderson-Darling: what p means, small-sample limits and what to do if it fails.",
         h1="Normality test before ANOVA",
         intro="ANOVA assumes normally distributed residuals, not normally distributed raw data. Test each group (or the residuals) with Shapiro-Wilk; "
               "a p below 0.05 signals non-normality. Tests have little power with fewer than about 10 values, so also look at a plot. SK Stat's "
               "Column Statistics gives three normality tests per column.",
         open="colstats", analyses=["colstats", "oneway", "transform", "kruskal"], terms=["anova", "p-value"],
         steps=["Paste each group in its own column in Column Statistics.", "Read the normality table: W (or K², A²), p and Passed?.",
                "If a group fails, look at its skewness and outliers; try a transformation (see the transformation guide).",
                "If transformation does not help, use a non-parametric alternative."],
         formulas=[("Shapiro-Wilk", "W = (Σ a<sub>i</sub> x<sub>(i)</sub>)² / Σ(x<sub>i</sub> − x̄)², small W and small p indicate non-normality")],
         example=ex_normality,
         notes=["“Passed” means the test found no evidence against normality; it does not prove normality.",
                "With large samples tiny departures from normality become significant but harmless; with small ones real problems go unnoticed.",
                "ANOVA is fairly robust to mild non-normality when group sizes are equal; unequal variances and outliers matter more."],
         qa=[("Should I test the raw data or the residuals?",
              "Strictly the residuals of the model. Testing each group separately, as Column Statistics does, is a practical check for one-way designs with enough values per group."),
             ("What if my data fail the normality test?",
              "Check for outliers or data-entry errors, try a transformation, or use a rank-based test such as Kruskal-Wallis or Friedman.")]),

    dict(slug="kaplan-meier-survival-curve", kind="howto",
         title="Kaplan-Meier Survival Curve and Log-Rank Test, Step by Step",
         desc="Build a Kaplan-Meier survival curve and compare groups with the log-rank test: data layout, censoring, the calculation, median survival, example.",
         h1="Kaplan-Meier survival curve and log-rank test, step by step",
         intro="A Kaplan-Meier curve multiplies, at each event time, the survival probability by (1 − events / subjects at risk), and censored "
               "subjects simply leave the risk set. The log-rank test compares the curves of groups. Paste time, event (1 or 0) and group "
               "per row into SK Stat to get the curve, median survival and test.",
         open="survival", analyses=["survival", "doseresp", "probit"], terms=["censoring", "hazard-ratio"],
         steps=["Record for every subject the time to the event or censoring, an event indicator (1 = event, 0 = censored) and the group.",
                "Sort times; at each event time compute S = previous S × (1 − d/n).", "Read the median survival where the curve falls to 0.5.",
                "Compare groups with the log-rank test: observed against expected events per group.", "Report the number at risk, median survival with the log-rank p value."],
         formulas=[("Kaplan-Meier", "S(t) = Π (1 − d<sub>i</sub>/n<sub>i</sub>)"), ("Greenwood SE", "SE = S(t) √Σ d<sub>i</sub>/(n<sub>i</sub>(n<sub>i</sub> − d<sub>i</sub>))")],
         example=ex_km,
         notes=["Censoring must be unrelated to the outcome.", "The hazard ratio shown is the log-rank (O/E) estimate; SK Stat does not fit Cox regression."],
         qa=[("What does a flat part of the curve mean?",
              "No events happened in that time range. Censored subjects show as small drops in the number at risk, not in the curve."),
             ("How many events do I need?",
              "Power depends on the number of events, not on the number of subjects. With very few events the curve and the test are unreliable.")]),

    dict(slug="replications-for-field-trials", kind="article",
         title="How Many Replications for a Field Trial? C.V. and Power",
         desc="How many replications a field trial needs depends on the C.V., the difference to detect and power. Worked tables from the SK Stat calculator.",
         h1="How many replications does a field trial need?",
         intro="The number of replications needed rises with the square of the C.V. and falls with the square of the difference you want to "
               "detect. Fix the C.V. from earlier trials, the difference worth finding and 80% power, then read off r. SK Stat's calculator "
               "gives exact F-test power for CRD and RBD and the r for 80% and 90%.",
         open="power", analyses=["power", "layout", "rbd"], terms=["power", "replication", "cv"],
         steps=["Take the C.V. (%) from your own earlier trials of the same crop and character.", "Decide the smallest difference (as a % of the mean) that matters agronomically.",
                "Enter the number of treatments, the mean, the C.V., the difference and α.", "Read the replications for 80% and 90% power; add a margin for lost plots."],
         formulas=[("Error SD", "σ = C.V. × mean/100"), ("Noncentrality", "λ = r Σ(μ<sub>i</sub> − μ̄)²/σ²")],
         example=ex_replications,
         notes=["Three or four replications are common because of cost; the tables above show what that choice implies for the smallest detectable difference.",
                "Blocking reduces the C.V.; a better design is often cheaper than more replications."],
         qa=[("Is three replications enough?",
              "It depends on the C.V. and the difference you need to detect. With a low C.V. and large differences, three can suffice; with a high C.V. and small differences it will not. Use the power table to check."),
             ("Does the number of treatments matter?",
              "Yes. More treatments change the error degrees of freedom and the noncentrality, and the scenario for which treatments differ.")]),

    dict(slug="choosing-an-experimental-design", kind="article",
         title="Choosing an Experimental Design: CRD, RBD, Split Plot",
         desc="Choose between CRD, RBD, Latin square, factorial, split plot, strip plot and augmented designs: when to use each and the matching SK Stat analysis.",
         h1="Choosing an experimental design",
         intro="Choose CRD for uniform material, RBD when one gradient (such as fertility) exists, a Latin square for two gradients, factorial designs "
               "for two or more factors, split plot when one factor needs large plots, and an augmented design for many entries with few "
               "seeds. Match the design to the field, then analyse it as it was laid out.",
         open="rbd", analyses=["crd", "rbd", "lsd", "factorial", "split", "strip", "splitsplit", "augmented", "layout"], terms=["block", "main-plot", "interaction", "replication"],
         steps=["Describe the experimental material: uniform, or with one or two known gradients?", "List the factors and levels; decide if some need larger plots (machinery, irrigation).",
                "Choose the design from the table below.", "Generate a randomized layout (Field Layout & Randomization) and record data in the same order.", "Analyse exactly as laid out."],
         formulas=[], example=None,
         table=[["CRD", "Uniform material: pots, lab, growth chamber", "One-way; unequal replication allowed", "/analyses/crd"],
                ["RBD", "One direction of variation in the field", "Treatments in complete blocks", "/analyses/rbd"],
                ["Latin square", "Two directions of variation (rows and columns)", "Each treatment once per row and column", "/analyses/lsd"],
                ["Factorial (CRD/RBD)", "Two or three factors of equal importance", "Main effects and interactions", "/analyses/factorial"],
                ["Split plot", "One factor needs large plots; other factor compared more precisely", "Error (a) and Error (b)", "/analyses/split"],
                ["Strip plot", "Both factors need large plots (for example irrigation and tillage)", "Three errors; interaction most precise", "/analyses/strip"],
                ["Split-split plot", "Three factors with decreasing plot size", "Errors (a), (b), (c)", "/analyses/splitsplit"],
                ["Augmented block", "Many new entries, little seed; checks repeated", "Adjusted means and C.D. for entries", "/analyses/augmented"]],
         notes=["Randomization and replication matter more than the name of the design.", "If the design was not laid out as analysed, the error will be wrong."],
         qa=[("When is a split plot better than a factorial RBD?",
              "When one factor needs larger plots for practical reasons, or when you want more precision on one factor and its interaction, at the cost of less precision on the main-plot factor."),
             ("What is the difference between factorial and split plot?",
              "A factorial RBD randomizes all combinations in each block with one error; a split plot restricts randomization (sub plots within main plots) and has two errors.")]),

    dict(slug="probit-ld50", kind="howto",
         title="Probit Analysis for LD50 / LC50: Steps and Abbott",
         desc="Estimate LD50 or LC50 with probit analysis: data layout, log dose, Abbott's correction, fiducial limits and heterogeneity, with a worked example.",
         h1="Probit analysis for LD50 and LC50, step by step",
         intro="Enter doses, the number of insects exposed and the number that responded. Probit analysis regresses probit mortality on log10 dose, "
               "then LD50 = 10^((5 − a)/b) with 95% fiducial limits. If controls died, correct mortality with Abbott's formula. SK Stat fits "
               "Finney's maximum-likelihood model and reports LD50, LD90 and heterogeneity.",
         open="probit", analyses=["probit", "doseresp", "survival"], terms=["ld50", "fiducial", "abbott"],
         steps=["List each dose with the number exposed and the number responding (without the untreated control).", "Enter the control, if any, as “exposed, responded”.",
                "Keep ‘log10(dose)’ unless your doses are already logarithms.", "Read the regression, the heterogeneity χ² and the lethal doses with limits.",
                "If heterogeneity is significant, the limits are already widened; report the heterogeneity factor."],
         formulas=[("Model", "probit(P) = a + b·log<sub>10</sub>(dose)"), ("LD50", "LD50 = 10<sup>(5 − a)/b</sup>"), ("Abbott", "P = (P′ − C)/(1 − C)")],
         example=ex_probit,
         notes=["Use doses that give partial responses; 0% and 100% responses carry no information about the line.", "Fiducial limits are not symmetric on the dose scale."],
         qa=[("What is the difference between LD50 and LC50?",
              "LD50 is a dose per body weight or per insect; LC50 is a concentration in the medium. The calculation is identical."),
             ("What does the heterogeneity χ² tell me?",
              "How well the data follow the straight probit line. A significant χ² means more scatter than expected, and the confidence limits are widened.")]),
]
