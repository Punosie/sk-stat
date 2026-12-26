"""The home page shows a worked example: its numbers must be the engine's own, never typed by hand."""
import re

from fastapi.testclient import TestClient

import home_page
from home_page import PROOF, WAYS, example
from modules import BY_ID, catalog
from purposes import PURPOSE
from server import app

client = TestClient(app)


def test_hero_and_table_numbers_come_from_the_rbd_example():
    fields = {f["name"]: f.get("default") or "" for f in BY_ID["rbd"]["fields"]}
    out = client.post("/api/analyze/rbd", json={"fields": fields}).json()
    tables = {s["heading"]: s for s in out["sections"] if s["type"] == "table"}
    ex, html = example(), client.get("/").text
    groups = next(s for h, s in tables.items() if h.startswith("Mean comparison"))["rows"]
    assert ex["means"] == groups
    for name, mean, letter in groups:
        assert re.search(rf'<b>{name}</b>.*?<span class="num">{mean:.2f}</span><span class="let">{letter}</span>', html)
    for row in tables["ANOVA"]["rows"]:
        assert "<tr>" + "".join(f"<td>{home_page.esc(v)}</td>" for v in row) + "</tr>" in html
    se = dict(zip(tables["SE and C.D."]["columns"], tables["SE and C.D."]["rows"][0]))
    assert f"C.D. (5%) is {se['C.D. (5%)']:.2f}" in html
    # every plot of the example appears once, under its own treatment
    plots = re.findall(r'class="plot" data-t="T(\d)"[^>]*><b>T\1</b><small>([\d.]+)</small>', html)
    want = [(str(t + 1), f"{v:.1f}") for t, row in enumerate(ex["plots"]) for v in row]
    assert sorted(plots) == sorted(want)


def test_blocks_of_the_field_plan_hold_that_replication():
    html = client.get("/").text
    for b, block in enumerate(re.findall(r'<div class="plan-block">.*?</div>', html, re.S)):
        cells = re.findall(r"<b>T(\d)</b><small>([\d.]+)</small>", block)
        assert sorted(cells) == [(str(t + 1), f"{row[b]:.1f}") for t, row in enumerate(example()["plots"])]


def test_every_analysis_has_a_purpose_and_is_listed():
    ids = {m["id"] for m in catalog()}
    assert set(PURPOSE) == ids
    assert all(m["purpose"] and len(m["purpose"]) <= 95 for m in catalog())
    html = client.get("/").text
    index = html[html.index('id="allAnalyses"'):]
    for i in ids - {"convert"}:
        assert f'href="#{i}"' in index
    assert f"All {len(ids) - 1} analyses" in index


def test_ways_in_and_proof_rows_exist():
    assert all(i in BY_ID for _, ids in WAYS for i in ids)
    html = client.get("/").text
    page = client.get("/validation").text
    assert html.count("<tr><td>", html.index("Checked against R")) == len(PROOF)
    for start in PROOF:
        assert start.split(" with")[0] in page
    assert 'href="/validation"' in html and 'href="/cite"' in html
