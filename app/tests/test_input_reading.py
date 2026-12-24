"""Reading pasted sheets: numeric treatment codes, replication and serial-number columns, stacked blocks. Every sheet is
built from a known array, so the expected cells do not come from the reader itself."""
import itertools

import numpy as np
import pytest
from opstat_engine import convert, longform, multichar

RNG = np.random.default_rng(31)
Y3 = RNG.normal(20, 2, (4, 3)).round(2)                 # 4 treatments x 3 replications


def sheet(rows):
    return "\n".join("\t".join(map(str, r)) for r in rows)


def check(p, names, levels, Y, values=("Yield",)):
    assert p.factor_names == names and p.levels == levels and p.value_names == list(values)
    assert np.allclose(p.Y[0], Y)


@pytest.mark.parametrize("head", ["Treatment", "Trt", "Genotype", "Entry No."])
def test_rep_first_with_numeric_codes(head):
    rows = [["Rep", head, "Yield"]] + [[k + 1, i + 1, Y3[i, k]] for k in range(3) for i in range(4)]
    p = longform.parse(sheet(rows))
    check(p, [head], [["1", "2", "3", "4"]], Y3)
    assert p.rep_names == ["1", "2", "3"]


def test_numeric_treatment_without_replication_column():
    p = longform.parse(sheet([["Treatment", "Yield"]] + [[i + 1, Y3[i, k]] for i in range(4) for k in range(3)]))
    check(p, ["Treatment"], [["1", "2", "3", "4"]], Y3)
    # two groups side by side are still two columns to compare, whatever the first is called
    assert longform.parse("Treatment\tControl\n23\t20\n25\t19\n28\t22\n24\t21") is None


def test_two_groups_called_variety_and_hybrid_are_values():
    assert longform.parse("Variety\tHybrid\n23\t20\n25\t19\n28\t22") is None


@pytest.mark.parametrize("first", ["Rep", "Block"])
def test_numeric_factor_levels_after_rep(first):
    Y = RNG.normal(30, 3, (2, 3, 3)).round(2)
    plots = [(k, v, n) for k in range(3) for v in range(2) for n in range(3)]
    for codes in (["A", "B"], ["1", "2"]):                      # text or numeric varieties
        rows = [[first, "Variety", "Nitrogen", "Yield"]] + [[k + 1, codes[v], 40 * n, Y[v, n, k]] for k, v, n in plots]
        check(longform.parse(sheet(rows)), ["Variety", "Nitrogen"], [codes, ["0", "40", "80"]], Y.reshape(6, 3))
    rows = [["Variety", first, "Nitrogen", "Yield"]] + [["AB"[v], k + 1, 40 * n, Y[v, n, k]] for k, v, n in plots]
    check(longform.parse(sheet(rows)), ["Variety", "Nitrogen"], [["A", "B"], ["0", "40", "80"]], Y.reshape(6, 3))
    rows = [["S. No.", first, "Spacing", "Nitrogen", "Yield"]] + [[q + 1, k + 1, 10 * v, 40 * n, Y[v, n, k]]
                                                                  for q, (k, v, n) in enumerate(plots)]
    check(longform.parse(sheet(rows)), ["Spacing", "Nitrogen"], [["0", "10"], ["0", "40", "80"]], Y.reshape(6, 3))


def test_numeric_factor_that_does_not_fit_is_an_error_with_advice():
    rows = [["Rep", "Variety", "Nitrogen", "Yield"]] + [[k + 1, v, n, 5 + k] for k in range(2) for v, n in
                                                        (("A", 0), ("A", 40), ("B", 0), ("B", 80))]
    with pytest.raises(ValueError, match="'Nitrogen' is a factor, put the factor columns left of the Replication"):
        longform.parse(sheet(rows))
    rows = [["Variety", "Nitrogen", "Yield"]] + [["AB"[v], 40 * n, 5 + v + n + k] for v in range(2) for n in range(3) for k in range(2)]
    with pytest.raises(ValueError, match="'Nitrogen' could be a factor"):
        longform.parse(sheet(rows))


def test_measured_whole_numbers_are_never_labels():
    tillers = RNG.integers(5, 9, (4, 3))
    rows = [["Rep", "Treatment", "Tillers", "Yield"]] + [[k + 1, i + 1, tillers[i, k], Y3[i, k]] for k in range(3) for i in range(4)]
    p = longform.parse(sheet(rows))
    assert p.factor_names == ["Treatment"] and p.value_names == ["Tillers", "Yield"]
    assert np.array_equal(p.Y[0], tillers) and np.allclose(p.Y[1], Y3)
    rows = [["Treatment", "Replication", "Reproductive tillers"]] + [[f"T{i + 1}", k + 1, tillers[i, k]] for i in range(4) for k in range(3)]
    p = longform.parse(sheet(rows))
    assert p.value_names == ["Reproductive tillers"] and p.rep_names == ["1", "2", "3"] and np.array_equal(p.Y[0], tillers)
    rows = [["Treatment", "Reproductive tillers", "Yield"]] + [[f"T{i + 1}", tillers[i, k], Y3[i, k]] for i in range(4) for k in range(3)]
    assert longform.parse(sheet(rows)).value_names == ["Reproductive tillers", "Yield"]


def test_remarks_column_does_not_turn_the_yield_into_a_label():
    rows = [["Trt", "Rep", "Yield", "Remarks"]] + [[f"T{i + 1}", k + 1, Y3[i, k], "ok" if k else "lodged"] for i in range(4) for k in range(3)]
    check(longform.parse(sheet(rows)), ["Trt"], [["T1", "T2", "T3", "T4"]], Y3)


@pytest.mark.parametrize("reps", [["R1", "R2", "R3"], ["1", "2", "3"], ["Rep 1", "Rep 2", "Rep 3"]])
def test_wide_sheet_with_codes_and_numeric_headings(reps):
    for lab in (lambda i: i + 1, lambda i: f"T{i + 1}"):
        p = longform.parse(sheet([["Treatment", *reps]] + [[lab(i), *Y3[i]] for i in range(4)]))
        assert p.side and p.rep_names == reps
        check(p, ["Treatment"], [[str(lab(i)) for i in range(4)]], Y3, ["Value"])


@pytest.mark.parametrize("serial", ["S. No.", "Sl. No.", "Sr No", "S.No", "Plot No."])
def test_serial_number_beside_the_treatment_is_ignored(serial):
    p = longform.parse(sheet([[serial, "Treatment", "R1", "R2", "R3"]] + [[i + 1, f"T{i + 1}", *Y3[i]] for i in range(4)]))
    check(p, ["Treatment"], [["T1", "T2", "T3", "T4"]], Y3, ["Value"])
    rows = [[serial, "Treatment", "Rep", "Yield"]] + [[q + 1, i + 1, k + 1, Y3[i, k]] for q, (i, k) in
                                                      enumerate(itertools.product(range(4), range(3)))]
    check(longform.parse(sheet(rows)), ["Treatment"], [["1", "2", "3", "4"]], Y3)
    p = longform.parse(sheet([[serial, "R1", "R2", "R3"]] + [[i + 1, *Y3[i]] for i in range(4)]))
    assert np.allclose(p.Y[0], Y3)                                                # alone, it names the rows


def test_replication_headings_are_whole_words():
    for h in ("Rep", "Reps", "Rep.", "REPLICA", "Replication", "Replications", "Replicate", "Block", "Blocks", "Blk", "R",
              "Rep. No.", "Block No", "Replication (R)"):
        assert longform.is_rep_heading(h) and multichar._role(h) == "rep", h
    for h in ("Reproductive tillers", "Reproduction", "Replacement", "Report", "Blockage", "R1", "Rep 1", "Block yield", ""):
        assert not longform.is_rep_heading(h) and multichar._role(h) is None, h
    assert multichar._role("Linear growth") is None and multichar._role("Hybrid vigour") is None
    assert multichar._role("Line") == multichar._role("Treatments") == multichar._role("Genotype name") == "trt"


def test_levels_b1_b2_under_their_own_heading_are_a_factor():
    """Boron levels B1, B2 were taken as blocks 1 and 2."""
    Y = RNG.normal(9, 1, (4, 3)).round(2)
    rows = [["Variety", "Boron", "R1", "R2", "R3"]] + [[f"V{i // 2 + 1}", f"B{i % 2 + 1}", *Y[i]] for i in range(4)]
    check(longform.parse(sheet(rows)), ["Variety", "Boron"], [["V1", "V2"], ["B1", "B2"]], Y, ["Value"])


# ---------------------------------------------------------------- several characters
def stacked(Y, orders, labels, head=False, sep="\n\n"):
    blocks = [sheet([[labels[i], *Y[c, i]] for i in order]) for c, order in enumerate(orders)]
    return ("Treatment\tR1\tR2\tR3\n" if head else "") + sep.join(blocks)


@pytest.mark.parametrize("k", [2, 3])
@pytest.mark.parametrize("head", [True, False])
def test_stacked_blocks_are_matched_by_name(k, head):
    """k = 3 = replications also used to be read as three character columns, one row per plot."""
    Y = RNG.normal(20, 3, (k, 4, 3)).round(2)
    orders = [[0, 1, 2, 3], [2, 0, 3, 1], [3, 2, 1, 0]][:k]
    got, _, trts, _ = multichar.identify(stacked(Y, orders, ["T1", "T2", "T3", "T4"], head), 4, 3, k)
    assert trts == ["T1", "T2", "T3", "T4"] and np.allclose(got, Y)


def test_stacked_blocks_with_a_misspelt_name_are_an_error():
    Y = RNG.normal(20, 3, (2, 4, 3)).round(2)
    text = stacked(Y, [[0, 1, 2, 3]] * 2, ["Pusa", "Local", "Check", "HD"])
    text = text[::-1].replace("lacoL", "lakoL", 1)[::-1]
    with pytest.raises(ValueError, match="Block 2 does not have the same treatment names"):
        multichar.identify(text, 4, 3, 2)


def test_long_sheet_with_blank_rows_between_replications_stays_long():
    Y = RNG.normal(20, 3, (3, 4, 3)).round(2)
    rows = [["Treatment", "Rep", "A", "B", "C"]]
    text = sheet(rows) + "\n" + "\n\n".join(sheet([[f"T{i + 1}", k + 1, *Y[:, i, k]] for i in range(4)]) for k in range(3))
    assert np.allclose(multichar.identify(text, 4, 3, 3)[0], Y)


def test_multichar_numeric_codes_with_serial_and_rep_first():
    Y = RNG.normal(20, 3, (2, 4, 3)).round(2)
    rows = [["S. No.", "Rep", "Entry", "Height", "Weight"]] + [[q + 1, k + 1, i + 1, *Y[:, i, k]] for q, (k, i) in
                                                               enumerate(itertools.product(range(3), range(4)))]
    got, chars, trts, _ = multichar.identify(sheet(rows), 4, 3, 2)
    assert np.allclose(got, Y) and chars == ["Height", "Weight"] and trts == ["1", "2", "3", "4"]


def test_converter_characters_side_by_side():
    Y = RNG.normal(20, 3, (2, 4, 3)).round(2)
    rows = [["Treatment"] + [f"{c}_R{k + 1}" for c in ("Height", "Weight") for k in range(3)]]
    rows += [[f"T{i + 1}", *Y[0, i], *Y[1, i]] for i in range(4)]
    p, used = convert.to_plots(sheet(rows), "side", reps="3")
    assert used == "side" and np.allclose(p.Y, Y) and p.levels == [["T1", "T2", "T3", "T4"]]
    assert p.value_names == ["Height", "Weight"]
    back = longform.parse(convert.convert(sheet(rows), "side", reps="3").use["data"])
    assert np.allclose(back.Y, Y)                                      # and the sheet it writes reads back the same
