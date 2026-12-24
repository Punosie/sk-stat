"""Pasted rows are matched by their labels, never by position when the labels say otherwise."""
import numpy as np
import pytest
from modules import BY_ID
from opstat_engine import designs


def run(mid, **fields):
    f = {fd["name"]: str(fd.get("default", "")) for fd in BY_ID[mid]["fields"]}
    f.update(fields)
    return BY_ID[mid]["run"](f)


def tables(res):
    return [(s["heading"], s["rows"]) for s in res.sections if s["type"] == "table"]


def notes(res):
    return " ".join(s["text"] for s in res.sections if s["type"] == "note")


TRT = {"A": [10, 11, 12.5], "B": [14, 15.5, 15], "C": [19, 18, 20.4], "D": [25, 24, 26.1], "E": [17, 16, 18]}


def block(order, k=1.0, noise=0.0, reps=(0, 1, 2), head="Trt"):
    rng = np.random.default_rng(int(k * 10))
    e = {t: rng.normal(0, 1, 3) * noise for t in TRT}
    return "\n".join(["\t".join([head] + [f"R{r + 1}" for r in reps])]
                     + ["\t".join([t] + [repr(float(TRT[t][r] * k + e[t][r])) for r in reps]) for t in order])


@pytest.mark.parametrize("mid", ["genparam", "gcorr", "path", "d2", "pooled", "stability"])
@pytest.mark.parametrize("order,reps", [("EDCBA", (0, 1, 2)), ("CABED", (2, 0, 1))])
def test_blocks_are_paired_by_label(mid, order, reps):
    first, last = block("ABCDE") + "\n\n", "\n\n" + block("ABCDE", 0.7, 2)
    good = run(mid, data=first + block("ABCDE", 2, 1.5) + last, names="")
    mixed = run(mid, data=first + block(order, 2, 1.5, reps) + last, names="")
    assert tables(mixed) == tables(good)


def test_perfectly_related_characters_correlate_plus_one():
    res = run("gcorr", data=block("ABCD") + "\n\n" + block("DCBA", 2), names="")
    assert res.raw("Rg")[0][1] == pytest.approx(1, abs=1e-9)


def test_blocks_with_different_names_are_refused():
    with pytest.raises(ValueError, match="Block 2 does not have the same row names"):
        run("gcorr", data=block("ABCD") + "\n\n" + block("ABCE", 2), names="")


def test_numeric_genotype_codes_are_not_data():
    coded = block("ABCDE").replace("A\t", "1\t").replace("B\t", "2\t").replace("C\t", "3\t").replace("D\t", "4\t").replace("E\t", "5\t")
    b2 = block("ABCDE", 2, 1.5)
    coded2 = b2.replace("A\t", "1\t").replace("B\t", "2\t").replace("C\t", "3\t").replace("D\t", "4\t").replace("E\t", "5\t")
    assert tables(run("gcorr", data=coded + "\n\n" + coded2, names="")) == tables(run("gcorr", data=block("ABCDE") + "\n\n" + b2, names=""))


def test_generation_means_follow_their_labels():
    rows = dict(zip(("P1", "P2", "F1", "F2", "BC1", "BC2"), BY_ID["gma"]["fields"][0]["default"].split("\n")))
    good = tables(run("gma"))
    for order in (("F1", "P1", "P2", "BC1", "BC2", "F2"), ("BC2", "BC1", "F2", "F1", "P2", "P1")):
        assert tables(run("gma", data="\n".join(f"{g}\t{rows[g]}" for g in order))) == good
    with pytest.raises(ValueError, match="BC2 was not found"):
        run("gma", data="\n".join(f"{g if g != 'BC2' else 'X'}\t{rows[g]}" for g in rows))


def test_line_tester_crosses_follow_their_labels():
    f = {fd["name"]: fd["default"] for fd in BY_ID["lxt"]["fields"]}
    cross, par = f["data"].split("\n"), f["parents"].split("\n")
    lab = [f"L{i + 1}xT{j + 1}" for i in range(4) for j in range(2)]
    plab = ["L1", "L2", "L3", "L4", "T1", "T2"]
    rng = np.random.default_rng(2)
    p, q = rng.permutation(8), rng.permutation(6)
    res = run("lxt", data="\n".join(f"{lab[i]}\t{cross[i]}" for i in p), parents="\n".join(f"{plab[i]}\t{par[i]}" for i in q))
    assert tables(res) == tables(run("lxt"))


def test_stability_does_not_use_the_examples_error():
    own = "60\t62\t65\n58\t61\t66\n63\t60\t64\n59\t63\t61"
    res = run("stability", data=own)
    assert "were not used" in notes(res)
    assert tables(res) == tables(run("stability", data=own, reps="", mse=""))
    assert "were not used" not in notes(run("stability"))
    assert "were not used" not in notes(run("stability", data=own, mse="3.2", reps="4"))


# the reviewer's kind of sheet: one label column with run-together codes
def coded_sheet(shuffle=False):
    rng = np.random.default_rng(8)
    Y = np.round(rng.normal(50, 5, (12, 3)), 1)
    lab = [f"V{a + 1}S{b + 1}N{c + 1}" for a in range(2) for b in range(2) for c in range(3)]
    idx = rng.permutation(12) if shuffle else range(12)
    return Y, "Treatments\tR1\tR2\tR3\n" + "\n".join("\t".join([lab[i], *map(str, Y[i])]) for i in idx)


@pytest.mark.parametrize("shuffle", [False, True])
def test_run_together_codes_are_split_into_factors(shuffle):
    Y, sheet = coded_sheet(shuffle)
    res = run("splitsplit", data=sheet, names="Variety, Spacing, Nitrogen", a="9", b="9", c="9")
    ref = designs.split_split_plot(Y.tolist(), 2, 2, 3, ("Variety", "Spacing", "Nitrogen"))
    assert [r[1:] for r in dict(tables(res))["ANOVA"]] == [r[1:] for r in dict(tables(ref))["ANOVA"]]
    fac = run("factorial", data=sheet, names="Variety, Spacing, Nitrogen")
    ref = designs.factorial(Y.tolist(), [2, 2, 3], ["Variety", "Spacing", "Nitrogen"])
    assert dict(tables(fac))["ANOVA"] == dict(tables(ref))["ANOVA"]


def test_labels_that_are_not_codes_are_explained():
    with pytest.raises(ValueError, match="could not be split into 2 factors"):
        run("split", data="Trt\tR1\tR2\nurea\t1\t2\ndap\t3\t5\nnpk\t4\t4\nfym\t6\t5", a="2", b="2")
    res = run("factorial", data="Trt\tR1\tR2\nurea\t1\t2\ndap\t3\t5\nnpk\t4\t4\nfym\t6\t5", levels="2, 2", names="A, B")
    assert "taken in the order pasted" in notes(res)


# blank cells at the start or end of the pasted text are cells
def test_leading_and_trailing_blank_cells_stay_in_place():
    res = run("t2", data="\t25\n20\t27\n22\t26\n19\t28")
    assert [r[1] for r in tables(res)[0][1]][:2] == [3, 4]
    base = "1\t2\t3\t4\n2\t3\t5\t"
    assert tables(run("twoway", data=base, reps="2", rows="a, b", cols="x, y")) == \
        tables(run("twoway", data=base + "*", reps="2", rows="a, b", cols="x, y"))
    assert tables(run("missrbd", data="\t2\t3\n4\t5\t7\n6\t6\t9")) == tables(run("missrbd", data="*\t2\t3\n4\t5\t7\n6\t6\t9"))


def test_single_sample_decimal_comma_and_column_checks():
    a = "4.17\n5.58\n5.18\n6.11\n4.5\n4.61\n5.17\n9.85"
    assert tables(run("grubbs", data=a.replace(".", ","))) == tables(run("grubbs", data=a))
    with pytest.raises(ValueError, match="one sample"):
        run("t1", data="1\t2\n3\t4")
    with pytest.raises(ValueError, match="at least 2 columns"):
        run("t2", data="1\n2\n3")
    assert "only the first two were compared" in notes(run("mannwhitney", data="1\t2\t3\n4\t5\t6\n7\t8\t10", names=""))


def test_two_groups_headed_treatment_and_control_are_not_row_codes():
    from opstat_engine.common import strip_headings
    assert strip_headings("Treatment\tControl\n25\t21\n31\t24\n28\t20")[2] is None
    assert strip_headings("Treatment\tYield\n1\t21\n2\t24\n3\t20")[2] == ["1", "2", "3"]
    assert strip_headings("Treatment\tR1\tR2\n40\t21\t22\n80\t24\t23")[2] == ["40", "80"]


def test_converter_keeps_the_first_treatment_of_a_sheet_without_headings():
    from opstat_engine import convert
    rows = [["T1", "5", "6"], ["T2", "7", "8"], ["T3", "9", "10"]]
    assert convert._numeric_block(rows)[1] == ["T1", "T2", "T3"]
    vals, labs, head = convert._numeric_block([["Trt", "1", "2"], *rows])
    assert labs == ["T1", "T2", "T3"] and head == ["1", "2"] and vals.shape == (3, 2)


# ------------------------------------------------------------------ headings that could be data, and the other way round
def ex(mid, **kw):
    f = {x["name"]: str(x.get("default", "")) for x in BY_ID[mid]["fields"]}
    return BY_ID[mid]["run"]({**f, **kw})


def grid(s):
    return "\n".join("\t".join(c.strip() for c in r.split(",")) for r in s.strip().split("\n"))


def total_df(res):
    return [r for r in res.raw_rows("ANOVA") if r[0] == "Total"][0][1]


@pytest.mark.parametrize("name", ["Hybrid", "S", "R", "Line", "Var", "Entry", "Block", "Treatment"])
def test_a_first_treatment_with_a_heading_word_is_kept(name):
    rows = f"{name},50,52,51\nComposite,45,44,47\nLocal,30,33,31\nCheck,40,39,42"
    res = ex("rbd", data=grid(rows), names="")
    assert total_df(res) == 11
    assert name in [r[0] for r in res.raw_rows("Mean comparison")]


@pytest.mark.parametrize("head", ["Trt,1,2,3", "Variety,2023,2024,2025", "Treatment,R1,R2,R3"])
def test_a_numbered_heading_row_is_still_a_heading(head):
    res = ex("rbd", data=grid(head + "\nHybrid,50,52,51\nLocal,30,33,31\nCheck,40,39,42"), names="")
    assert total_df(res) == 8


def test_sulphur_is_a_character_not_a_serial_number():
    from opstat_engine import longform
    rng = np.random.default_rng(3)
    rows = ["Treatment,Rep,N,P,K,S"] + [f"T{t},{r}," + ",".join(map(str, rng.integers(10, 90, 4)))
                                        for t in (1, 2, 3) for r in (1, 2, 3)]
    p = longform.parse(grid("\n".join(rows)))
    assert p.value_names == ["N", "P", "K", "S"] and p.Y.shape == (4, 3, 3)
    numbered = longform.parse(grid("\n".join(["S. No.," + rows[0]] + [f"{i},{r}" for i, r in enumerate(rows[1:], 1)])))
    assert np.array_equal(numbered.Y, p.Y)


def test_a_spacer_row_in_a_plain_table_is_ignored():
    rng = np.random.default_rng(4)
    rows = [f"G{i}," + ",".join(f"{v:.2f}" for v in rng.normal(10, 2, 3)) for i in range(1, 9)]
    whole = grid("Genotype,X1,X2,X3\n" + "\n".join(rows))
    lines = whole.split("\n")
    spaced = "\n".join(lines[:5] + [""] + lines[5:])
    for mid in ("corr", "pca", "colstats"):
        a, b = ex(mid, data=whole, names=""), ex(mid, data=spaced, names="")
        assert [s.get("rows") for s in a.sections] == [s.get("rows") for s in b.sections], mid


def test_converter_reads_numeric_dose_headings():
    from opstat_engine import convert
    body = [["V1", *"123456"], ["V2", *"234567"], ["V3", *"345678"]]
    for head in (["Variety \\ Nitrogen", "0", "0", "40", "40", "80", "80"], ["Dose", "0", "0", "40", "40", "80", "80"],
                 ["Dose", "0", "20", "40", "60", "80", "100"]):
        assert convert._numeric_block([head, *body])[1] == ["V1", "V2", "V3"], head


def test_codes_use_their_letters_when_the_names_box_holds_the_example():
    rows = "\n".join(f"V{a}S{b}N{c},{40 + 5 * a + i % 3},{42 + 3 * b + c},{41 + 2 * a + i % 2}"
                     for i, (a, b, c) in enumerate((a, b, c) for a in (1, 2) for b in (1, 2) for c in (1, 2)))
    text = grid("Treatment,R1,R2,R3\n" + rows)
    first = [r[0] for r in ex("splitsplit", data=text).raw_rows("SE and C.D.")][:3]
    assert first == ["V means", "S means", "N means"]
    typed = [r[0] for r in ex("splitsplit", data=text, names="Variety, Spacing, Nitrogen").raw_rows("SE and C.D.")][:3]
    assert typed == ["Variety means", "Spacing means", "Nitrogen means"]


def test_exact_regression_reports_the_line_without_f():
    from opstat_engine import basic
    for y, x in (([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]), ([1, 3, 5, 7, 9], [1, 2, 3, 4, 5])):
        res = basic.regression(y, [x])
        slope, icpt = np.polyfit(x, y, 1)
        assert res.raw("beta") == pytest.approx([icpt, slope], abs=1e-9)
        assert res.raw_rows("Fit")[0][0] == pytest.approx(1) and res.raw_rows("ANOVA")[0][4] is None


@pytest.mark.parametrize("head", ["Repetition", "RepNo", "BlockNo", "Repln", "Rep. No.", "Field"])
def test_other_replication_headings(head):
    from opstat_engine import longform
    codes = ["R1", "R2", "R3"] if head == "Field" else ["1", "2", "3"]
    rows = [f"T{t},{r},{10 * t + i}" for t in (1, 2, 3) for i, r in enumerate(codes)]
    p = longform.parse(grid(f"Treatment,{head},Yield\n" + "\n".join(rows)))
    assert p.Y.shape == (1, 3, 3) and p.factor_names == ["Treatment"]


def test_factor_codes_that_look_like_replications_stay_factors():
    from opstat_engine import longform
    rows = [f"V{v},B{b},{10 * v + b},{11 * v + b}" for v in (1, 2) for b in (1, 2, 3)]
    assert longform.parse(grid("Variety,Boron,R1,R2\n" + "\n".join(rows))).factor_names == ["Variety", "Boron"]


@pytest.mark.parametrize("mid", ["t2", "tpaired", "mannwhitney", "wilcoxon", "oneway"])
def test_consecutive_measurements_under_treatment_are_data(mid):
    named = ex(mid, names="", data="Treatment\tControl\n12\t10\n14\t11\n13\t9\n15\t12")
    plain = ex(mid, names="", data="12\t10\n14\t11\n13\t9\n15\t12")
    nums = [[[c for c in r if isinstance(c, (int, float))] for r in s["_raw"]] for res in (named, plain)
            for s in res.sections if s["type"] == "table"]
    assert nums[: len(nums) // 2] == nums[len(nums) // 2:]


def test_decimal_commas_are_announced_and_thousands_refused():
    res = ex("t1", data="4,1\n5,2\n4,8\n5,5", mu="5")
    assert any("decimal commas" in s["text"] for s in res.sections if s["type"] == "note")
    for mid in ("t1", "grubbs"):
        with pytest.raises(ValueError, match="thousands separator"):
            ex(mid, data="1,234\n1,567\n1,300\n1,410")


def test_generation_labels_as_the_help_writes_them():
    base = BY_ID["gma"]["fields"][0]["default"].strip()
    from opstat_engine.common import strip_headings
    rows = strip_headings(base)[0].split("\n")
    def run(labs, order=range(6)):
        return ex("gma", data="\n".join(f"{labs[i]}\t{rows[i]}" for i in order))
    ref = [s["_raw"] for s in run(["P1", "P2", "F1", "F2", "BC1", "BC2"]).sections if s["type"] == "table"]
    long_ = ["P1", "P2", "F1", "F2", "BC1 (F1 x P1)", "BC2 (F1 x P2)"]
    for res in (run(long_), run(long_, [5, 4, 3, 2, 1, 0])):
        assert [s["_raw"] for s in res.sections if s["type"] == "table"] == ref
    named = run(["HD1", "HD2", "F1", "F2", "BC1", "BC2"])
    assert [s["_raw"] for s in named.sections if s["type"] == "table"] == ref
    assert any("order pasted" in s["text"] for s in named.sections if s["type"] == "note")
    with pytest.raises(ValueError):
        run(["HD1", "HD2", "F2", "F1", "BC1", "BC2"])
