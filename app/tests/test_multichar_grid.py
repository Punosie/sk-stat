"""Several characters in the grid layout (one row per treatment combination, one column per replication): one block
per character, separated by blank lines, each optionally under a line with its name. Every character must give
exactly the result it gives when pasted on its own."""
import io

import numpy as np
import pytest
from fileio import export_xlsx
from modules import BY_ID
from openpyxl import load_workbook

rng = np.random.default_rng(7)


def _grid(rows, reps, base):
    return "\n".join("\t".join(f"{base + v:.2f}" for v in rng.random(reps) * 10) for _ in range(rows))


def _fields(mid, **over):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(over)
    return f


# module, extra fields, rows of one character's grid, replications
CASES = [
    ("splitsplit", dict(a="4", b="3", c="3", names="Variety, Geometry, Nitrogen"), 36, 3),
    ("split", dict(a="2", b="3", names="Irrigation, Nitrogen"), 6, 3),
    ("strip", dict(a="2", b="3"), 6, 3),
    ("factorial", dict(levels="2, 3", names="Nitrogen, Variety"), 6, 3),
    ("rbd", dict(names=""), 5, 4),
    ("missrbd", dict(names=""), 5, 4),
]


def _tables(res, prefix=""):
    return [(s["heading"][len(prefix):], s.get("columns"), s.get("rows"))
            for s in res.sections if s["type"] == "table" and s["heading"].startswith(prefix)]


@pytest.mark.parametrize("mid,extra,rows,reps", CASES, ids=[c[0] for c in CASES])
def test_each_character_gives_its_stand_alone_result(mid, extra, rows, reps):
    g1, g2 = _grid(rows, reps, 100), _grid(rows, reps, 20)
    if mid == "missrbd":       # one missing plot in each character
        g1, g2 = "*" + g1[g1.index("\t"):], g2[:g2.rindex("\t") + 1] + "*"
    run = BY_ID[mid]["run"]
    multi = run(_fields(mid, data=f"Plant height\n{g1}\n\nBolls per plant\n{g2}", **extra))
    assert multi.tabs == ["Plant height", "Bolls per plant"]
    assert "2 characters" in multi.title
    for name, g in (("Plant height", g1), ("Bolls per plant", g2)):
        alone = _tables(run(_fields(mid, data=g, **extra)))
        assert alone and _tables(multi, f"{name}: ") == alone, name


def test_blocks_without_names_are_numbered_and_heading_rows_still_skipped():
    g1, g2 = _grid(6, 3, 50), _grid(6, 3, 10)
    f = dict(a="2", b="3")
    res = BY_ID["split"]["run"](_fields("split", data=f"R1\tR2\tR3\n{g1}\n\nR1\tR2\tR3\n{g2}", **f))
    assert res.tabs == ["Character 1", "Character 2"]
    assert _tables(res, "Character 2: ") == _tables(BY_ID["split"]["run"](_fields("split", data=g2, **f)))


def test_a_wrong_block_is_named_in_the_error():
    data = "Height\n" + _grid(36, 3, 100) + "\n\nBolls\n" + _grid(30, 3, 20)
    with pytest.raises(ValueError, match=r"^Bolls \(block 2 of 2\): .*30 rows"):
        BY_ID["splitsplit"]["run"](_fields("splitsplit", data=data, a="4", b="3", c="3"))


def test_one_block_is_unchanged():
    g = _grid(6, 3, 30)
    f = _fields("split", data=g, a="2", b="3")
    res = BY_ID["split"]["run"](f)
    assert not res.tabs and "characters" not in res.title


def test_api_and_export_of_several_characters(client):
    data = "Yield\n" + _grid(6, 3, 30) + "\n\nHeight\n" + _grid(6, 3, 90)
    r = client.post("/api/analyze/split", json={"fields": _fields("split", data=data, a="2", b="3")})
    assert r.status_code == 200 and r.json()["tabs"] == ["Yield", "Height"]
    wb = load_workbook(io.BytesIO(export_xlsx(r.json())))
    text = " ".join(str(c.value) for row in wb["Results"].iter_rows() for c in row if c.value)
    assert "Yield: " in text and "Height: " in text


def test_help_explains_several_characters():
    for mid in ("splitsplit", "split", "rbd", "factorial"):
        h = BY_ID[mid]["help"]
        assert "Several characters" in h and "blank line" in h and "side by side" in h


# ---- analyses without the one-row-per-plot sheet: Latin squares, Line x Tester, diallel, augmented ----------------
def _default(mid):
    return _fields(mid)


def _shift(text, by):
    """The same table with every number moved by `by` (a second, different character); '*' stays missing."""
    def cell(c):
        try:
            return f"{float(c) + by:g}"
        except ValueError:
            return c
    return "\n".join("\t".join(cell(c) for c in (l.split("\t") if "\t" in l else l.split())) for l in text.strip().splitlines())


@pytest.mark.parametrize("mid", ["lsd", "misslsd", "diallel"])
def test_value_blocks_give_each_characters_own_result(mid):
    f = _default(mid)
    a, b = f["data"], _shift(f["data"], 3.5) if mid != "diallel" else _diallel_shift(f["data"])
    run = BY_ID[mid]["run"]
    multi = run(dict(f, data=f"Yield\n{a}\n\nHeight\n{b}"))
    assert multi.tabs == ["Yield", "Height"]
    for name, g in (("Yield", a), ("Height", b)):
        alone = _tables(run(dict(f, data=g)))
        assert alone and _tables(multi, f"{name}: ") == alone, name


def _diallel_shift(text):
    """Diallel rows: female, male, then replications; only the replication values change."""
    out = []
    for l in text.strip().splitlines():
        c = l.split("\t") if "\t" in l else l.split()
        out.append("\t".join(c[:2] + [f"{float(v) * 1.7 + 2:g}" for v in c[2:]]))
    return "\n".join(out)


@pytest.mark.parametrize("with_parents", [True, False])
def test_line_x_tester_blocks_with_and_without_parents(with_parents):
    f = _default("lxt")
    c2, p2 = _shift(f["data"], 4), _shift(f["parents"], 4)
    run = BY_ID["lxt"]["run"]
    fields = dict(f, data=f"Yield\n{f['data']}\n\nHeight\n{c2}",
                  parents=f"Yield\n{f['parents']}\n\nHeight\n{p2}" if with_parents else "")
    multi = run(fields)
    assert multi.tabs == ["Yield", "Height"]
    for name, c, p in (("Yield", f["data"], f["parents"]), ("Height", c2, p2)):
        alone = _tables(run(dict(f, data=c, parents=p if with_parents else "")))
        assert alone and _tables(multi, f"{name}: ") == alone, name


def test_line_x_tester_parents_blocks_must_match():
    f = _default("lxt")
    with pytest.raises(ValueError, match="data box has 2 characters.*Parents x Replications.*has 1"):
        BY_ID["lxt"]["run"](dict(f, data=f"{f['data']}\n\n{f['data']}"))


def test_augmented_value_columns_each_give_their_own_result():
    f = _default("augmented")
    rows = [l.split("\t") for l in f["data"].strip().splitlines()]
    two = "Block\tEntry\tYield\tHeight\n" + "\n".join(f"{b}\t{e}\t{v}\t{float(v) * 3 + 1:g}" for b, e, v in rows)
    run = BY_ID["augmented"]["run"]
    multi = run({"data": two})
    assert multi.tabs == ["Yield", "Height"]
    one = lambda k: "\n".join(f"{b}\t{e}\t{v if k == 0 else f'{float(v) * 3 + 1:g}'}" for b, e, v in rows)
    for k, name in enumerate(("Yield", "Height")):
        assert _tables(multi, f"{name}: ") == _tables(run({"data": one(k)})), name
    # a blank cell leaves that plot (a test entry, seen once) out of that character only, wherever the plot is:
    # the first row too, whose blank last value used to make the sheet look one column narrower
    once = [k for k, r in enumerate(rows) if sum(x[1] == r[1] for x in rows) == 1]
    for k in once:
        gap = [r for j, r in enumerate(two.splitlines()[1:]) if j != k]
        gap.insert(0, "\t".join(two.splitlines()[k + 1].split("\t")[:3] + [""]))
        for text in ("\n".join(["Block\tEntry\tYield\tHeight"] + gap), "\n".join(gap)):
            res = run({"data": text})
            assert len(res.tabs) == 2
            seen = [str(r[0]) for h, _, rs in _tables(res, f"{res.tabs[1]}: ") if h == "Adjusted means" for r in rs]
            assert seen and rows[k][1] not in seen
            first = [str(r[0]) for h, _, rs in _tables(res, f"{res.tabs[0]}: ") if h == "Adjusted means" for r in rs]
            assert rows[k][1] in first


def test_augmented_ignores_an_empty_last_column():
    run, f = BY_ID["augmented"]["run"], _default("augmented")
    want = run(f)
    for pad in ("\t", "\t\t"):
        res = run({"data": "\n".join(l + pad for l in f["data"].strip().splitlines())})
        assert not res.tabs and _tables(res) == _tables(want)


def test_augmented_single_column_unchanged():
    f = _default("augmented")
    res = BY_ID["augmented"]["run"](f)
    assert not res.tabs and "characters" not in res.title


@pytest.mark.parametrize("mid", ["lsd", "misslsd", "lxt", "diallel", "augmented"])
def test_help_explains_several_characters_in_other_analyses(mid):
    h = BY_ID[mid]["help"]
    assert "Several characters" in h


# ---- upload, template and pages ------------------------------------------------------------------------------------
def _up(name, raw, sheet=None):
    import base64

    from fileio import parse_upload
    return parse_upload(name, base64.b64encode(raw).decode(), sheet)


def test_upload_keeps_each_characters_name_line():
    text = "Plant height\n" + _grid(6, 3, 90) + "\n\nBolls per plant\n" + _grid(6, 3, 20)
    up = _up("blocks.txt", text.encode())
    assert up["header_guess"] is False and up["label_col_guess"] is False
    assert up["rows"][0] == ["Plant height"] and [] in up["rows"]


def test_upload_of_a_plain_grid_still_guesses_its_heading():
    up = _up("grid.txt", ("R1\tR2\tR3\n" + _grid(6, 3, 90)).encode())
    assert up["header_guess"] is True


def test_analyses_that_read_their_own_headings_import_uploads_unchanged():
    from modules import catalog
    flagged = {m["id"] for m in catalog() if m.get("own_headings")}
    assert {"augmented", "survival"} <= flagged


def test_template_has_a_table_layout_sheet_that_uploads_into_an_analysis():
    from fileio import data_sheet_xlsx
    raw = data_sheet_xlsx()
    wb = load_workbook(io.BytesIO(raw))
    assert wb.sheetnames == ["Data", "Table layout", "How to fill"]
    assert load_workbook(io.BytesIO(data_sheet_xlsx(blank=True))).sheetnames == ["Data", "How to fill"]
    up = _up("t.xlsx", raw, "Table layout")
    text = "\n".join("\t".join(r) for r in up["rows"])
    res = BY_ID["factorial"]["run"](_fields("factorial", data=text, levels="2, 3", names="Nitrogen, Variety"))
    assert res.tabs == ["Yield", "Plant height"]
    # the same numbers as the 'Data' sheet (one row per plot)
    long_ = _up("t.xlsx", raw, "Data")
    via_sheet = BY_ID["factorial"]["run"](_fields("factorial", data="\n".join("\t".join(r) for r in long_["rows"])))
    for ch in ("Yield", "Plant height"):
        anova = lambda r, ch=ch: next(s["_raw"] for s in r.sections if s["type"] == "table" and s["heading"] == f"{ch}: ANOVA")
        assert [row[2] for row in anova(res)] == pytest.approx([row[2] for row in anova(via_sheet)], rel=1e-12)


def test_template_page_and_rules_explain_the_table_layout(client):
    info = client.get("/api/template/info").json()
    assert info["table_layout"][0] == ["Yield"] and [] in info["table_layout"]
    rules = " ".join(info["rules"])
    assert "one table per character" in rules and "side by side" in rules and "Augmented" in rules
    assert any(d[0] == "Augmented block design" for d in info["designs"])


@pytest.mark.parametrize("path", ["/analyses/splitsplit", "/analyses/lsd", "/analyses/lxt", "/analyses/augmented"])
def test_analysis_pages_explain_several_characters(client, path):
    assert "Several characters in one go" in client.get(path).text


def test_faq_covers_several_characters_in_every_design(client):
    text = client.get("/faq").text
    assert "split-split plot, Latin square" in text and "each under a line with its name" in text
