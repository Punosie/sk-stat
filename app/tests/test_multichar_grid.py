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
