"""Split, strip and split-split plot read from a one-row-per-plot sheet keep the sheet's own level labels
(V1, 45x15, N60 …) in their mean and comparison tables, and every number stays the same as the grid analysis."""
import itertools

import numpy as np
from helpers import tsv
from modules import BY_ID
from opstat_engine import designs

VAR, SPC, NIT = ["V1", "V2", "V3", "V4"], ["45x15", "60x15", "75x15"], ["N60", "N90", "N120"]
rng = np.random.default_rng(7)
Y3 = np.round(100 + rng.normal(0, 4, (4 * 3 * 3, 3)), 1)          # rows V x S x N (N fastest), columns replications


def sheet(levels, Y, names, value="Height"):
    rows = [list(names) + ["Replication", value]]
    for c, combo in enumerate(itertools.product(*levels)):
        for k in range(Y.shape[1]):
            rows.append(list(combo) + [k + 1, Y[c, k]])
    return tsv(rows)


def run(mid, **fields):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    return m["run"](f).to_dict()


def tables(res):
    return {s["heading"]: s for s in res["sections"] if s["type"] == "table"}


def numbers(res):
    """Every numeric cell of every table, in order: labels may differ, numbers must not."""
    return [v for s in res["sections"] if s["type"] == "table" for r in s["rows"] for v in r
            if isinstance(v, (int, float))]


def test_split_split_keeps_sheet_labels():
    res = run("splitsplit", data=sheet([VAR, SPC, NIT], Y3, ["Variety", "Spacing", "Nitrogen"]), simple="all")
    t = tables(res)
    three = t["Means Variety x Spacing x Nitrogen"]
    assert three["columns"][1:4] == NIT and three["rows"][0][0] == "V1 45x15"
    assert t["Two-way means Variety x Spacing"]["columns"][1:4] == SPC
    assert [r[0] for r in t["Two-way means Spacing x Nitrogen"]["rows"][:3]] == SPC
    assert {r[0] for r in t["LSD / C.D. — Variety (Error a)"]["rows"]} == set(VAR)
    text = str(res)
    assert "Variety1" not in text and "Spacing1" not in text and "Nitrogen1" not in text
    grid = designs.split_split_plot(Y3.tolist(), 4, 3, 3, ("Variety", "Spacing", "Nitrogen"), "lsd", "all").to_dict()
    assert numbers(res) == numbers(grid)


def test_split_and_strip_keep_sheet_labels():
    Y2 = Y3[:12]                                                     # 4 main x 3 sub
    for mid, fn in (("split", designs.split_plot), ("strip", designs.strip_plot)):
        res = run(mid, data=sheet([VAR, SPC], Y2, ["Variety", "Spacing"]))
        means = tables(res)["Means Variety x Spacing"]
        assert means["columns"][1:4] == SPC and [r[0] for r in means["rows"][:4]] == VAR
        assert "Variety1" not in str(res) and "Spacing1" not in str(res)
        assert numbers(res) == numbers(fn(Y2.tolist(), 4, 3, ("Variety", "Spacing"), "lsd").to_dict())


def test_grid_input_keeps_numbered_labels():
    res = designs.split_split_plot(Y3.tolist(), 4, 3, 3, ("A", "B", "C")).to_dict()
    assert tables(res)["Two-way means A x B"]["columns"][1:4] == ["B1", "B2", "B3"]


def test_mismatched_level_names_fall_back_to_numbers():
    res = designs.split_plot(Y3[:12].tolist(), 4, 3, ("A", "B"), level_names=[["x", "y"], ["p", "q", "r"]]).to_dict()
    assert tables(res)["Means A x B"]["columns"][1:4] == ["B1", "B2", "B3"]
