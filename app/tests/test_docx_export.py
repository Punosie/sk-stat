"""Word export: a valid package that holds every table cell, plus the 2/3-decimal data and the summary card."""
import base64
import io
import re
import struct
import zipfile
import zlib
from decimal import ROUND_HALF_UP, Decimal
from xml.etree import ElementTree

import pytest
from docx_export import export_docx
from fastapi.testclient import TestClient
from modules import BY_ID
from openpyxl import load_workbook
from opstat_engine import writeup
from opstat_engine.common import Result
from server import app

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
client = TestClient(app)
DESIGNS = ["rbd", "crd", "lsd", "factorial", "split", "strip", "splitsplit", "missrbd", "misslsd", "multichar", "thesis"]


def example(mid):
    return {fd["name"]: str(fd.get("default", "")) for fd in BY_ID[mid]["fields"]}


def png(w=4, h=2):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    raw = b"".join(b"\0" + b"\xff\xff\xff" * w for _ in range(h))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def read(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    assert z.testzip() is None
    for n in z.namelist():
        if n.endswith((".xml", ".rels")):
            ElementTree.fromstring(z.read(n))
    return z, ElementTree.fromstring(z.read("word/document.xml"))


def tables(doc):
    return [[["".join(t.text or "" for t in c.iter(f"{W}t")) for c in r.iter(f"{W}tc")] for r in tb.iter(f"{W}tr")]
            for tb in doc.iter(f"{W}tbl")]


@pytest.mark.parametrize("mid", DESIGNS)
def test_word_holds_every_table_of_the_result(mid):
    res = client.post(f"/api/analyze/{mid}", json={"fields": example(mid)}).json()
    r = client.post("/api/export/docx", json={"result": res, "module": "M", "inputs": [["Design", "RBD"]]})
    assert r.status_code == 200 and r.headers["content-type"].endswith("wordprocessingml.document")
    _, doc = read(r.content)
    want = [[[str(c) for c in s["columns"]]] + [[str(v) for v in row] for row in s["rows"]]
            for s in res["sections"] if s["type"] == "table"]
    got = tables(doc)
    for w in want:                          # a wide table is written as several that repeat the first column
        have = got.pop(0)
        while len(have[0]) < len(w[0]):
            more = got.pop(0)
            assert [r[0] for r in more] == [r[0] for r in have]
            have = [a + b[1:] for a, b in zip(have, more)]
        assert have == [[c.strip() for c in r] for r in w]
    text = "".join(t.text or "" for t in doc.iter(f"{W}t"))
    assert "verify before use in research or publication" in text


def test_word_escapes_text_and_places_images():
    res = {"title": "A & B <x>\x07", "sections": [
        {"type": "table", "heading": "H \"q\"", "columns": ["T", "Mean"], "rows": [["=1+1 <b>", 2.5], ["short"]]},
        {"type": "note", "heading": None, "text": "n & m"}]}
    good = {"i": 0, "png": base64.b64encode(png()).decode(), "w": 1200, "h": 600, "title": "G & \"h\""}
    z, doc = read(export_docx(res, [good, {"i": 0, "png": "not base64"}, {"i": 0, "png": "QUJD"}, {}], []))
    assert [n for n in z.namelist() if n.startswith("word/media")] == ["word/media/graph1.png"]
    assert tables(doc)[0] == [["T", "Mean"], ["=1+1 <b>", "2.5"], ["short", ""]]


def test_word_splits_a_wide_table_so_no_number_breaks():
    cols = ["Genotype"] + [f"G{k}" for k in range(70)]
    rows = [[f"G{i}"] + [f"{1000.1234 + i * k:.4f}" for k in range(70)] for i in range(5)]
    _, doc = read(export_docx({"title": "D2", "sections": [{"type": "table", "heading": "H", "columns": cols, "rows": rows}]}))
    parts = tables(doc)
    assert [c for p in parts for c in p[0][1:]] == cols[1:]
    assert all(p[1][0] == "G0" and len(p[0]) <= 63 for p in parts)
    widths = [int(g.get(f"{W}w")) for g in doc.iter(f"{W}gridCol")]
    assert min(widths) >= 9 * 17 * 5 + 200             # nine half-width digits at 8.5 pt, plus the cell margins
    for tb in doc.iter(f"{W}tbl"):
        assert sum(int(g.get(f"{W}w")) for g in tb.iter(f"{W}gridCol")) <= 9026


def test_rounding_flags_match_the_unrounded_values():
    vals = [1.23496, 1.235, 1.23504, -1.23496, 0.12345, 12.3454999, 12.3455, 7.0, 0.0449996, 1234.56495, 2.00049996]
    sec = Result("t").table("x", ["a", "b"], [["r", v] for v in vals]).sections[0]
    for d in (2, 3):
        down = {i for i, _ in sec.get("down", {}).get(str(d), [])}
        q = Decimal(1).scaleb(-d)
        for i, v in enumerate(vals):
            shown = Decimal(repr(sec["rows"][i][1]))
            got = shown.quantize(q, ROUND_HALF_UP)
            if i in down:
                got -= q.copy_sign(shown)
            assert got == Decimal(repr(v)).quantize(q, ROUND_HALF_UP), (d, v)


def test_excel_keeps_the_chosen_decimals():
    res = {"title": "t", "sections": [{"type": "table", "heading": "H", "columns": ["T", "Mean", "p-value"],
                                       "rows": [["a", "25.30", 0.0123], ["b", "7", 0.5]]}]}
    r = client.post("/api/export/xlsx", json={"result": res, "decimals": 2})
    ws = load_workbook(io.BytesIO(r.content)).active
    cell = next(c for row in ws.iter_rows() for c in row if c.value == 25.3)
    assert cell.number_format == "0.00"
    assert next(c for row in ws.iter_rows() for c in row if c.value == 0.0123).number_format == "0.0000"


@pytest.mark.parametrize("mid", DESIGNS)
def test_summary_quotes_only_table_values_and_agrees_with_the_writeup(mid):
    res = BY_ID[mid]["run"](example(mid))
    card = writeup.summary(res)
    cells = {str(c) for s in res.sections if s["type"] == "table" for r in s["rows"] for c in r}
    text = writeup.build(res)["text"]
    assert card
    for entry in card:
        for e in entry["effects"]:
            assert ("top" in e) <= (e["level"] > 0)
            for name, v in ([e["top"]] if "top" in e else []) + e.get("par", []):
                assert v in cells and f"{name}" in text and v in text
            assert e.get("cd", "x") == "x" or e["cd"] in cells
        assert all(v in cells for _, v in entry["cv"])
    api = client.post(f"/api/analyze/{mid}", json={"fields": example(mid)}).json()
    assert len(api["summary"]) == len(card)


def test_summary_of_a_non_significant_trial_names_no_best_treatment():
    f = example("rbd")
    f["data"] = "10\t12\t11\n11\t10\t12\n12\t11\t10"
    f["names"] = ""
    [entry] = client.post("/api/analyze/rbd", json={"fields": f}).json()["summary"]
    assert entry["effects"][0]["level"] == 0 and not {"top", "par", "cd"} & set(entry["effects"][0])


def test_other_analyses_have_no_summary():
    assert "summary" not in client.post("/api/analyze/corr", json={"fields": example("corr")}).json()
    assert re.match(r"\d", client.get("/api/version").json()["version"])
