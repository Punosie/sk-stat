"""Pasted layouts that used to give plausible but wrong answers in the lattice, AMMI and GGE analyses, and alpha layouts
that never finished (found by an independent check of v0.8.0)."""
import numpy as np
import pytest
from modules import BY_ID
from opstat_engine import lattice

EX = {m: {fd["name"]: str(fd.get("default", "")) for fd in BY_ID[m]["fields"]} for m in ("lattice", "ammi", "gge")}


def run(mid, data, **more):
    return BY_ID[mid]["run"]({**EX[mid], "data": data, "names": "", **more})


def rows(text):
    return [l.split("\t") for l in text.strip().splitlines()]


def tsv(cells):
    return "\n".join("\t".join(map(str, r)) for r in cells)


def plots():
    rng = np.random.default_rng(3)
    d = lattice.alpha_design(12, 4, 3, rng)
    return [(r + 1, b + 1, f"V{g + 1:02}", round(20 + g / 3 + rng.normal(), 2)) for r, rep in enumerate(d)
            for b, blk in enumerate(rep) for g in blk]


@pytest.mark.parametrize("t,k,r", [(10, 5, 2), (12, 6, 2), (16, 8, 2), (20, 10, 2), (24, 12, 2), (30, 10, 2), (36, 12, 2), (48, 16, 2), (84, 28, 3)])
def test_alpha_layout_finishes_and_is_resolvable(t, k, r):
    d = lattice.alpha_design(t, k, r, np.random.default_rng(1))
    assert len(d) == r and all(sorted(x for b in rep for x in b) == list(range(t)) and {len(b) for b in rep} == {k} for rep in d)


@pytest.mark.parametrize("head", [None, ("Name", "Blk", "R", "Yield"), ("Plant", "Block", "Set", "Yield"), ("Cv", "Bk", "Rn", "Yield")])
def test_lattice_never_swaps_replications_and_genotypes(head):
    swapped = [(g, b, r, y) for r, b, g, y in plots()]
    with pytest.raises(ValueError, match="another order|No column heading|do not say"):
        run("lattice", tsv(([head] if head else []) + swapped))
    want = run("lattice", tsv([("Replication", "Block", "Genotype", "Yield")] + plots()))
    got = run("lattice", tsv([("Genotype", "Block", "Replication", "Yield")] + swapped))
    assert got.raw_rows("ANOVA") == want.raw_rows("ANOVA")
    assert "12 genotypes (column 1) in 3 replications (column 3)" in got.sections[0]["text"]
    plain = run("lattice", tsv(plots()))                                  # the documented order needs no headings
    assert plain.raw_rows("ANOVA") == want.raw_rows("ANOVA")


def test_lattice_leaves_out_field_positions_and_says_what_it_filled():
    p = plots()
    want = run("lattice", tsv([("Rep", "Block", "Genotype", "Yield")] + p))
    more = [(r if i % 4 == 0 else "", b if i % 4 == 0 else "", g, i % 6, i // 6, "Hisar", y) for i, (r, b, g, y) in enumerate(p)]
    got = run("lattice", tsv([("Rep", "Block", "Genotype", "Row", "Column", "Location", "Yield")] + more))
    assert got.raw_rows("ANOVA") == want.raw_rows("ANOVA") and not got.tabs
    assert "Not analysed: Row, Column, Location" in got.sections[0]["text"] and "27 rows with an empty" in got.sections[0]["text"]
    two = [r[:5] + (("Hisar", "Karnal")[i % 2],) + r[6:] for i, r in enumerate(more)]
    with pytest.raises(ValueError, match="one location at a time"):
        run("lattice", tsv([("Rep", "Block", "Genotype", "Row", "Column", "Location", "Yield")] + two))


def trial(g=6, e=4, r=3):
    rng = np.random.default_rng(8)
    return 30 + rng.normal(0, 3, (e, g, 1)) + rng.normal(0, 1, (e, g, r))


def grids(Y, lead=None):
    return "\n\n".join(tsv([([] if lead is None else [lead(i)]) + [f"{v:.2f}" for v in row] for i, row in enumerate(env)]) for env in Y)


@pytest.mark.parametrize("mid", ["ammi", "gge"])
def test_genotype_numbers_without_a_heading_are_not_data(mid):
    Y = trial()
    for lead in (lambda i: i + 1, lambda i: 101 + 7 * i):
        with pytest.raises(ValueError, match="look like genotype numbers"):
            run(mid, grids(Y, lead))
    run(mid, grids(Y))                                                   # plain numbers are still fine
    run(mid, grids(Y, lambda i: f"G{i + 1}"))
    run(mid, BY_ID[mid]["fields"][0]["default"])


@pytest.mark.parametrize("mid", ["ammi", "gge"])
@pytest.mark.parametrize("word", ["Mean", "Average", "Total", "Grand mean", "C.D. (5%)", "CV%", "SE(m)"])
def test_summary_rows_and_columns_are_refused(mid, word):
    with pytest.raises(ValueError, match="would be analysed"):
        run(mid, "\n\n".join(b + "\n" + "\t".join([word, "30", "31", "32"]) for b in grids(trial(), lambda i: f"G{i + 1}").split("\n\n")))
    with pytest.raises(ValueError, match="would be analysed"):
        run(mid, "\n\n".join(tsv([["Genotype", "R1", "R2", word]] + rows(b)) for b in grids(trial(), lambda i: f"G{i + 1}").split("\n\n")))


def test_gge_refuses_a_plot_list_without_headings_and_bare_years():
    Y = trial()
    long = [(g + 1, e + 1, r + 1, f"{Y[e, g, r]:.2f}") for e in range(4) for g in range(6) for r in range(3)]
    for order in ((0, 1, 2, 3), (1, 0, 2, 3), (3, 2, 1, 0)):
        with pytest.raises(ValueError, match="codes that repeat"):
            run("gge", tsv([[p[j] for j in order] for p in long]))
    means = [[f"{v:.2f}" for v in row] for row in Y.mean(axis=2).T]
    with pytest.raises(ValueError, match="looks like years"):
        run("gge", tsv([[2021, 2022, 2023, 2024]] + means))
    named = run("gge", tsv([["Genotype", 2021, 2022, 2023, 2024]] + [[f"G{i}", *m] for i, m in enumerate(means)]))
    assert named.raw("ss") == pytest.approx(run("gge", tsv(means)).raw("ss"), abs=1e-9)
    counts = [[int(v * 3) for v in row] for row in Y.mean(axis=2).T]       # whole-number means are ordinary data
    run("gge", tsv([[f"G{i}", *m] for i, m in enumerate(counts)]))


# ---------------------------------------------------------------- code review of v0.8.0
def example(mid):
    return {fd["name"]: str(fd.get("default", "")) for fd in BY_ID[mid]["fields"]}


@pytest.mark.parametrize("mid", ["ancova", "repeated"])
def test_replication_column_first_is_the_same_analysis(mid):
    f = example(mid)
    d = rows(f["data"])
    want = BY_ID[mid]["run"](f)
    got = BY_ID[mid]["run"]({**f, "data": tsv([[r[1], r[0]] + r[2:] for r in d])})
    assert [s["_raw"] for s in got.sections if s["type"] == "table"] == [s["_raw"] for s in want.sections if s["type"] == "table"]
    bare = [[f"R{r[1]}" if r[1].isdigit() else r[1], r[0]] + r[2:] for r in d[1:]]
    with pytest.raises(ValueError, match="first column"):
        BY_ID[mid]["run"]({**f, "data": tsv(bare)})


def test_repeated_measures_never_uses_the_first_time_as_replication():
    rng = np.random.default_rng(2)
    d = [["Treatment", "30 DAS", "60 DAS", "90 DAS", "120 DAS"]] + [
        [f"T{i + 1}"] + [f"{10 * (j + 1) + i + rng.normal():.1f}" for j in range(4)] for i in range(3) for _ in range(4)]
    with pytest.raises(ValueError, match="does not look like a replication"):
        BY_ID["repeated"]["run"]({"data": tsv(d), "design": "crd"})


def test_a_typing_error_in_the_first_plot_is_reported():
    d = rows(example("ancova")["data"])[1:]
    d[0][2] = "4O"
    with pytest.raises(ValueError, match="4O"):
        BY_ID["ancova"]["run"]({"data": tsv(d), "design": "crd"})


@pytest.mark.parametrize("heads", [["I", "II", "III"], ["Rep I", "Rep II", "Rep III"], ["Rep A", "Rep B", "Rep C"]])
def test_roman_replication_headings_keep_the_first_replication(heads):
    vals = [["20.1", "21.4", "19.8"], ["25.2", "26.1", "24.7"], ["30.3", "29.5", "31.0"], ["22.8", "23.9", "22.1"]]
    f = {**example("contrasts"), "names": "", "design": "rbd"}
    a = BY_ID["contrasts"]["run"]({**f, "data": tsv([heads] + vals)})
    b = BY_ID["contrasts"]["run"]({**f, "data": tsv(vals)})
    assert a.raw_rows("ANOVA") == b.raw_rows("ANOVA") and a.raw_rows("ANOVA")[0][1] == 2


def test_uploads_of_planned_comparisons_keep_their_headings():
    assert all(BY_ID[m].get("own_headings") for m in ("dunnett", "contrasts", "trend"))


def test_ancova_with_many_entries_is_quick():
    import time
    rng = np.random.default_rng(5)
    d = [["Entry", "Replication", "Stand", "Yield"]] + [
        [f"V{i + 1}", r + 1, f"{(x := rng.normal(50, 5)):.2f}", f"{20 + i / 20 + .2 * x + r + rng.normal():.2f}"] for i in range(120) for r in range(3)]
    t0 = time.perf_counter()
    res = BY_ID["ancova"]["run"]({"data": tsv(d), "design": "rbd"})
    assert time.perf_counter() - t0 < 10
    assert any("average C.D., used for the letters" in s.get("text", "") for s in res.sections)


def test_lattice_labels_such_as_rep_1_are_not_headings():
    p = plots()
    want = run("lattice", tsv(p))
    got = run("lattice", tsv([(f"Rep {r}", f"Block {b}", g, y) for r, b, g, y in p]))
    assert got.raw_rows("ANOVA") == want.raw_rows("ANOVA")


def test_entry_codes_that_look_like_huge_numbers_are_names():
    p = plots()
    for swap in ({"V01": "12E405"}, {f"V{k:02}": f"{k}E405" for k in range(1, 13)}):
        got = run("lattice", tsv([("Rep", "Block", "Genotype", "Yield")] + [(r, b, swap.get(g, g), y) for r, b, g, y in p]))
        assert got.raw_rows("ANOVA")[-1][2] == pytest.approx(run("lattice", tsv(p)).raw_rows("ANOVA")[-1][2], abs=1e-9)
        assert any("12E405" in str(c) for s in got.sections if s["type"] == "table" for x in s["rows"] for c in x)
    with pytest.raises(ValueError, match="1e400"):
        run("lattice", tsv([(r, b, g, "1e400" if i == 5 else y) for i, (r, b, g, y) in enumerate(p)]))
