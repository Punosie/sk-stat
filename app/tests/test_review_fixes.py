"""Regression tests for the v0.4 review findings: write-up design wording and factor names, Grubbs p at the
maximum G, environment-column detection, the Friedman sheet route and the assumption-check note."""
import pytest
from modules import BY_ID
from opstat_engine import prism, writeup
from opstat_engine.common import Result


def run(mid, **fields):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    return m["run"](f)


def methods(w):
    return next(b for b in w["blocks"] if b["heading"].startswith("Statistical analysis"))["paragraphs"][0]


# ---- write-up: design wording
def test_factorial_crd_and_rbd_are_named_correctly():
    rbd = methods(writeup.build(run("factorial", design="rbd")))
    crd = methods(writeup.build(run("factorial", design="crd")))
    assert "factorial experiment in a randomized block design (RBD)" in rbd and "3 replications" in rbd
    assert "factorial experiment in a completely randomized design (CRD)" in crd
    assert "randomized block" not in crd and "3 replications" in crd


def test_unequal_crd_is_not_called_equal_and_names_pairwise_critical_differences():
    data = "Treatment\tYield\nA\t10\nA\t12\nA\t11\nB\t14\nB\t15\nC\t18\nC\t17\nC\t19\nC\t20\n"
    m = methods(writeup.build(run("crd", data=data)))
    assert "unequal replication (9 plots)" in m and "3 replications" not in m
    assert "pairwise critical differences (C.D.)" in m


# ---- write-up: factor names that start like an ANOVA row label
def test_factor_named_row_spacing_is_reported():
    names = "Row spacing, Variety"
    res = run("factorial", names=names)
    labels = [r[0].strip() for r in res.raw_rows("ANOVA")]
    assert "Row spacing" in labels
    text = " ".join(p for b in writeup.build(res)["blocks"] if b["heading"].startswith("Results") for p in b["paragraphs"])
    assert "Levels of Row spacing" in text and "The Row spacing x Variety interaction" in text


# ---- write-up: wording follows the raw p, the text quotes the displayed one
def _anova_result(p):
    res = Result("Randomized Block Design")
    res.table("ANOVA", ["Source of variation", "df", "SS", "MSS", "F cal.", "p-value", "Sig."],
              [["Replications", 2, 1.0, 0.5, 1.0, 0.4, ""], ["Treatments", 3, 9.0, 3.0, 4.5, p, ""],
               ["Error", 6, 4.0, 0.6667, "", "", ""], ["Total", 11, 14.0, "", "", "", ""]])
    res.table("Treatment means", ["Treatment", "Replications", "Mean", "SE(m)"],
              [["A", 3, 10.0, 0.5], ["B", 3, 12.0, 0.5], ["C", 3, 13.0, 0.5], ["D", 3, 11.0, 0.5]])
    return res


def test_significance_wording_uses_the_raw_p_not_the_rounded_one():
    text = " ".join(writeup.build(_anova_result(0.04996))["blocks"][0]["paragraphs"])
    assert "p = 0.05)" in text and "differed significantly" in text          # displayed 0.05, raw < 0.05
    text = " ".join(writeup.build(_anova_result(0.05004))["blocks"][0]["paragraphs"])
    assert "did not differ significantly" in text                           # displayed 0.05, raw > 0.05
    text = " ".join(writeup.build(_anova_result(0.01004))["blocks"][0]["paragraphs"])
    assert "differed highly significantly" not in text and "differed significantly" in text


def test_significant_split_plot_interaction_gets_a_means_sentence():
    res = run("split")
    anova = {r[0].strip(): r for r in res.raw_rows("ANOVA")}
    inter = next(k for k in anova if " x " in k)
    assert anova[inter][5] < 0.05
    text = " ".join(writeup.build(res)["blocks"][0]["paragraphs"])
    assert f"The {inter} interaction was" in text
    after = text.split(f"The {inter} interaction was", 1)[1]
    assert "recorded the highest mean" in after.split("Levels of")[0] or "×" in after
    assert " × " in after


# ---- Grubbs
@pytest.mark.parametrize("x", [[5, 5, 9], [1, 1, 1, 1, 10]])
def test_grubbs_at_maximum_g_is_an_outlier_with_p_zero(x):
    res = prism.grubbs(x)
    step = res.raw_rows("Steps")[0]
    assert step[8] == "Outlier" and step[7] < 1e-12
    assert any(c.startswith("p-value (Bonferroni bound") for c in res.sections[0]["columns"] if isinstance(c, str))


# ---- thesis sheet: environment column and labels
SHEET = ("Local check\tSeason\tRep\tYield\n" + "".join(
    f"{g}\t{s}\t{r}\t{v}\n" for g, s, r, v in [
        ("G1", "Kharif", 1, 20), ("G1", "Kharif", 2, 22), ("G1", "Rabi", 1, 25), ("G1", "Rabi", 2, 24),
        ("G2", "Kharif", 1, 28), ("G2", "Kharif", 2, 27), ("G2", "Rabi", 1, 31), ("G2", "Rabi", 2, 33),
        ("G3", "Kharif", 1, 22), ("G3", "Kharif", 2, 21), ("G3", "Rabi", 1, 26), ("G3", "Rabi", 2, 27)]))


def test_environment_is_the_season_column_not_local_check():
    from opstat_engine import longform, thesis
    p = longform.parse(SHEET)
    blocks, genos, envs, note = thesis.environment_blocks(p, "Pooled analysis")
    assert genos == ["G1", "G2", "G3"] and envs == ["Kharif", "Rabi"] and note is None
    res = run("pooled", data=SHEET)
    shown = str(res.sections)
    assert "Kharif" in shown and "Rabi" in shown and "E1" not in shown
    three = SHEET + "".join(f"{g}\tSummer\t{r}\t{v + k}\n" for k, g in enumerate(["G1", "G2", "G3"])
                           for r, v in ((1, 20 + 3 * k * k), (2, 23 - k)))
    res = run("stability", data=three)
    assert "Kharif" in str(res.sections) and "Summer" in str(res.sections)


def test_guessed_environment_column_is_reported():
    sheet = SHEET.replace("Season", "Alpha").replace("Local check", "Beta")
    res = run("pooled", data=sheet)
    assert any(s["type"] == "note" and "taken as the environment" in s["text"] for s in res.sections)


# ---- Friedman reads a one-row-per-plot sheet and equals the grid
def test_friedman_sheet_equals_the_grid():
    grid = "10\t12\t11\n14\t15\t13\n18\t17\t19\n12\t10\t15"
    sheet = "Treatment\tReplication\tYield\n" + "".join(
        f"T{i + 1}\t{j + 1}\t{v}\n" for i, row in enumerate(grid.split("\n")) for j, v in enumerate(row.split("\t")))
    a = run("friedman", data=grid, names="T1, T2, T3, T4")
    b = run("friedman", data=sheet)
    for s_a, s_b in zip([s for s in a.sections if s["type"] == "table"], [s for s in b.sections if s["type"] == "table"]):
        assert s_a["rows"] == s_b["rows"]


# ---- assumption note
def test_assumption_note_says_where_levene_and_bartlett_are_computed():
    res = run("rbd")
    note = next(s["text"] for s in res.sections if s["type"] == "note" and "These checks guide" in (s["text"] or ""))
    assert "raw observations grouped by treatment" in note
