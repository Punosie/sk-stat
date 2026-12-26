"""Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md), one block per finding group."""
import io

from fileio import data_sheet_xlsx, export_xlsx
from modules import BY_ID
from openpyxl import load_workbook


def _formula_cells(data: bytes) -> list[str]:
    wb = load_workbook(io.BytesIO(data))
    return [f"{ws.title}!{c.coordinate}" for ws in wb for row in ws.iter_rows() for c in row if c.data_type == "f"]


# ---------------------------------------------------------------- security
def test_names_starting_with_equals_stay_text_in_excel():
    """S1: a treatment name '=HYPERLINK(...)' must not become a live formula in the exported workbook."""
    res = BY_ID["rbd"]["run"]({"data": "25\t26\t24\n28\t27\t29\n22\t23\t21", "names": "=1+1, =2+2, @SUM(1)",
                               "method": "lsd"}).to_dict()
    data = export_xlsx(res, [], [["Treatment names", "=1+1"], ["Data", "=3+3\t1\n2\t4"]], "RBD")
    assert _formula_cells(data) == []
    wb = load_workbook(io.BytesIO(data))
    texts = {c.value for ws in wb for row in ws.iter_rows() for c in row if isinstance(c.value, str)}
    assert "=1+1" in texts and "=3+3" in texts                          # kept, as literal text
    assert _formula_cells(data_sheet_xlsx(["Treatment", "Replication", "Yield"], [["=1+1", 1, 5]])) == []


def test_api_docs_pages_are_off_but_schema_stays(client):
    """S3: the Swagger/ReDoc pages were blank under the CSP; /openapi.json is still advertised and served."""
    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
    assert client.get("/openapi.json").status_code == 200


def test_raw_legal_fragments_are_not_served(client):
    """S4: /static/legal/privacy.html showed unfilled {{email}} placeholders."""
    for name in ("privacy", "terms", "disclaimer", "licenses", "shell"):
        assert client.get(f"/static/legal/{name}.html").status_code == 404
    page = client.get("/privacy")
    assert page.status_code == 200 and "{{" not in page.text
    assert client.get("/assets/legal.css").status_code == 200


def test_feedback_sent_too_fast_is_dropped_quietly(client, monkeypatch, tmp_path):
    """S2: a form sent within 2.5 s of opening is a script: silent OK, nothing stored."""
    import server
    monkeypatch.setattr(server, "RESEND_API_KEY", "")
    monkeypatch.setitem(server.SMTP, "SMTP_HOST", "")
    monkeypatch.setattr(server, "FEEDBACK_FILE", tmp_path / "fb.jsonl")
    monkeypatch.setattr(server, "_feedback_times", {})
    monkeypatch.setattr(server, "_feedback_all", [])
    body = {"kind": "feedback", "message": "A perfectly fine message.", "consent": True}
    assert client.post("/api/feedback", json={**body, "elapsed_ms": 300}).status_code == 200
    assert not (tmp_path / "fb.jsonl").exists()
    assert client.post("/api/feedback", json={**body, "elapsed_ms": 9000}).status_code == 200
    assert (tmp_path / "fb.jsonl").exists()


def test_feedback_has_a_ceiling_per_instance(client, monkeypatch, tmp_path):
    """S2: rotating IPs cannot flood the mailbox past the per-instance hourly ceiling."""
    import time

    import server
    monkeypatch.setattr(server, "RESEND_API_KEY", "")
    monkeypatch.setitem(server.SMTP, "SMTP_HOST", "")
    monkeypatch.setattr(server, "FEEDBACK_FILE", tmp_path / "fb.jsonl")
    monkeypatch.setattr(server, "_feedback_times", {})
    monkeypatch.setattr(server, "_feedback_all", [time.time()] * server.FEEDBACK_PER_INSTANCE_HOUR)
    r = client.post("/api/feedback", json={"kind": "feedback", "message": "A perfectly fine message.", "consent": True},
                    headers={"x-forwarded-for": "203.0.113.50"})
    assert r.status_code == 429


# ---------------------------------------------------------------- logic
def run(mid, **fields):
    m = BY_ID[mid]
    f = {x["name"]: str(x.get("default", "")) for x in m["fields"]}
    f.update(fields)
    return m["run"](f).to_dict()


def test_means_are_not_separated_when_treatment_f_is_not_significant():
    """L1: the quick-paste example's Grain (F p = 0.1265) gave letters a/ab/b while the write-up said 'not
    significant'. The protected rule shows no letters and says so; Straw (p = 0.0055) keeps its letters."""
    res = run("multichar")
    tables = {s["heading"]: s for s in res["sections"] if s["type"] == "table"}
    grain = next(v for k, v in tables.items() if k.startswith("Grain: mean comparison"))
    straw = next(v for k, v in tables.items() if k.startswith("Straw: mean comparison"))
    assert {r[2] for r in grain["rows"]} == {"—"}
    assert {r[2] for r in straw["rows"]} == {"a", "b"}
    notes = " ".join(s["text"] for s in res["sections"] if s["type"] == "note")
    assert "Grain: treatments do not differ significantly" in notes and "p = 0.1265" in notes


def test_rbd_protects_its_mean_comparison_too():
    """L1 for the one-factor designs: identical treatment means in every block give F p ~ 1."""
    res = run("rbd", data="10\t12\t11\n10.5\t11.5\t11\n10\t12\t11.2", method="lsd")
    comp = next(s for s in res["sections"] if s["type"] == "table" and s["heading"].startswith("Mean comparison"))
    assert {r[2] for r in comp["rows"]} == {"—"}


def test_wrong_number_of_names_is_an_error():
    """L2: four names for three treatments were silently replaced by T1, T2, T3."""
    import pytest
    with pytest.raises(ValueError, match="4 names were given .* but the data has 3 treatments"):
        run("rbd", data="25\t26\t24\n28\t27\t29\n22\t23\t21", names="A, B, C, D")


def test_cell_names_count_the_heading_row_and_label_column():
    """L3: after the heading row and label column are taken off, a bad cell is still named where the user sees it."""
    import pytest
    from opstat_engine.common import CELL_OFFSET, parse_matrix, strip_headings
    token = CELL_OFFSET.set((0, 0))
    try:
        text, head, labs = strip_headings("Trt\tR1\tR2\nA\t1\t2\nB\t3\t4,5\nC\t5\t6")
        assert head == ["R1", "R2"] and labs == ["A", "B", "C"]
        with pytest.raises(ValueError, match="Cell C3 contains '4;5'"):
            parse_matrix(text.replace("\t4,5", "\t4;5"))
    finally:
        CELL_OFFSET.reset(token)


def test_ragged_rows_without_a_majority_list_the_counts():
    """L4: rows of 3, 2 and 4 values used to say 'most rows have 2'."""
    import pytest
    from opstat_engine.common import parse_matrix
    with pytest.raises(ValueError, match=r"different numbers of values \(row 1: 3, row 2: 2, row 3: 4\)"):
        parse_matrix("1\t2\t3\n4\t5\n7\t8\t9\t10")


def test_home_section_cards_add_up_to_the_total():
    """L6: the cards showed 47 analyses under 'Browse all 48 analyses'. The list and its heading must agree."""
    import re

    from home_page import home_html
    html = home_html()
    total = int(re.search(r"All (\d+) analyses", html).group(1))
    listed = re.findall(r'<li><a href="#(\w+)">', html[html.index('id="allAnalyses"'):])
    assert len(set(listed)) == len(listed) == total
    assert set(BY_ID) - set(listed) == {"convert"}                       # the data converter is a tool, not an analysis


# ---------------------------------------------------------------- maths presentation
def test_holm_adjustment_matches_statsmodels():
    """M1: the Holm-adjusted p of every pairwise t-test equals statsmodels' multipletests(method='holm')."""
    from statsmodels.stats.multitest import multipletests
    m = BY_ID["multichar"]
    f = {x["name"]: str(x.get("default", "")) for x in m["fields"]}
    f["pairwise"] = "1"
    res = m["run"](f)
    for ch in ("Grain", "Straw"):
        rows = res.raw_rows(f"{ch}: pairwise t-tests (pooled error)")
        raw, adj = [r[4] for r in rows], [r[5] for r in rows]
        ref = multipletests(raw, method="holm")[1]
        assert len(rows) == 10 and all(abs(a - b) < 1e-12 for a, b in zip(adj, ref))


def test_pairwise_tests_are_hidden_by_default():
    """M1: ten unadjusted t-tests appeared by default, even after a non-significant F."""
    assert not any("pairwise t-tests" in (s.get("heading") or "") for s in run("multichar")["sections"])


def test_correlation_refuses_two_rows_and_constant_columns():
    """M2: n = 2 gave r = 1 with 'r at 5% = nan'; a constant column gave blank r."""
    import pytest
    with pytest.raises(ValueError, match="at least 3 observations"):
        run("corr", data="1\t2\n3\t4", names="a, b")
    with pytest.raises(ValueError, match="b has the same value in every row"):
        run("corr", data="1\t5\n2\t5\n3\t5\n4\t5", names="a, b")


def test_chi_square_warns_about_non_counts():
    """M3: fractional 'counts' were accepted silently."""
    notes = [s["text"] for s in run("chisq", data="1.5\t2.5\n3.5\t4.5", yates="0")["sections"] if s["type"] == "note"]
    assert any("not whole numbers" in n or "non-whole numbers" in n for n in notes)
    assert not any("whole numbers" in s.get("text", "") for s in run("chisq")["sections"] if s["type"] == "note")


# ---------------------------------------------------------------- edge cases
def test_non_finite_and_nan_cells_are_named(client):
    """E1: 'nan', 'inf' and 1e308-overflow cells returned HTTP 200 with blank ANOVA and 'nan %'."""
    for data, cell in (("1\tnan\t3\n4\t5\t6\n7\t8\t9", "B1"), ("1\t2\t3\n4\tinf\t6\n7\t8\t9", "B2"),
                       ("1\t2\t3\n4\t5\t6\n7\t8\t1e999", "C3")):
        r = client.post("/api/analyze/rbd", json={"fields": {"data": data}})
        assert r.status_code == 400 and f"Cell {cell}" in r.json()["detail"], r.text


def test_too_few_values_and_empty_tables_are_errors():
    """E2: n = 1 t-test and an all-zero chi-square table gave blank results."""
    import pytest
    for mid, fields, msg in (("t1", {"data": "5", "mu": "5"}, "at least 2 values"),
                             ("t1", {"data": "5\n5\n5", "mu": "5"}, "All values of the sample are the same"),
                             ("tpaired", {"data": "1\t2\n2\t3\n3\t4"}, "All values of the differences"),
                             ("chisq", {"data": "0\t0\n0\t0", "yates": "1"}, "Every count in the table is zero"),
                             ("chisq", {"data": "3\t0\n5\t0", "yates": "0"}, "A whole row or column"),
                             ("chisq", {"data": "-3\t5\n2\t4", "yates": "0"}, "negative number")):   # E6
        with pytest.raises(ValueError, match=msg):
            run(mid, **fields)


def test_european_and_excel_pastes_are_read(client):
    """E3/E4/E5: ';' with decimal commas, tab-separated decimal commas and a trailing tab on every row."""
    ref = client.post("/api/analyze/rbd", json={"fields": {"data": "25.5\t26\t24\n28\t27.5\t29\n22\t23\t21.5"}}).json()
    for data in ("25,5;26;24\n28;27,5;29\n22;23;21,5", "25,5\t26\t24\n28\t27,5\t29\n22\t23\t21,5",
                 "25.5\t26\t24\t\n28\t27.5\t29\t\n22\t23\t21.5\t"):
        r = client.post("/api/analyze/rbd", json={"fields": {"data": data}})
        assert r.status_code == 200, (data, r.text)
        assert r.json()["sections"][0] == ref["sections"][0]                   # the same ANOVA


def test_thousands_separators_are_not_read_as_decimals():
    from opstat_engine.common import normalise_grid
    assert normalise_grid("1,500\t2,300\n3,100\t4,200") == "1,500\t2,300\n3,100\t4,200"
    assert normalise_grid("A, B, C") == "A, B, C"                             # names are left alone


# ---------------------------------------------------------------- follow-ups (stray text, examples, template)
def test_stray_word_in_a_headed_sheet_is_named_not_dropped(client):
    """A word in one value column of a sheet with headings used to drop that whole column silently (2 of 3
    replications analysed, HTTP 200) or fall through to the generic layout message."""
    for mid, data, cell in (("rbd", "Trt\tR1\tR2\tR3\nA\t25\t26\t24\nB\t28\tx\t29\nC\t22\t23\t21", "C3"),
                            ("rbd", "Trt\tR1\tR2\nA\t25\t26\nB\t27\toops\nC\t20\t22\nD\t21\t23", "C3"),
                            ("rbd", "Trt\tR1\tR2\nA\t25\t26\n\nB\t27\toops\nC\t20\t22\nD\t21\t23", "C4"),   # blank line
                            ("crd", "Trt\tR1\tR2\tR3\nA\t25\t26\t24\nB\t28\t2a7\t29\nC\t22\t23\t21", "C3"),
                            ("factorial", "N\tV\tRep\tYield\nN0\tV1\t1\t20\nN0\tV1\t2\t21\nN0\tV2\t1\t24\nN0\tV2\t2\tdead\n"
                                          "N1\tV1\t1\t22\nN1\tV1\t2\t23\nN1\tV2\t1\t29\nN1\tV2\t2\t30", "D5")):
        r = client.post(f"/api/analyze/{mid}", json={"fields": {"data": data}})
        assert r.status_code == 400 and f"Cell {cell} contains" in r.json()["detail"], (mid, r.text)
    # a missing mark is still a missing plot, and a column of names right of the labels is still a label
    ok = client.post("/api/analyze/rbd", json={"fields": {"data": "Trt\tR1\tR2\tR3\nA\t25\t26\t24\nB\t28\t27\t29\nC\t22\t23\t21"}})
    assert ok.status_code == 200
    names = [s for s in ok.json()["sections"] if s["type"] == "note" and s.get("heading") == "Data"][0]["text"]
    assert "3 replications" in names


def test_every_example_runs_cleanly(client):
    """Each analysis's example (the field defaults, also used by the gallery) runs, raises no warning, and shows
    separated means: the only unseparated character is multichar's Grain, kept to show the protected rule."""
    from modules import MODULES
    for m in MODULES:
        fields = {f["name"]: str(f.get("default", "")) for f in m["fields"]}
        r = client.post(f"/api/analyze/{m['id']}", json={"fields": fields})
        assert r.status_code == 200, (m["id"], r.text[:200])
        for s in r.json()["sections"]:
            if s["type"] != "note":
                continue
            assert "Warning" not in (s.get("heading") or ""), (m["id"], s["text"][:150])
            # these two explain the non-significant effects of a design with several F tests or a C.D. table
            if s.get("heading") == "NS" or s["text"].startswith("Not significant in the ANOVA at 5%"):
                continue
            if "not separated" in s["text"]:
                assert m["id"] == "multichar" and s["text"].startswith("Grain"), (m["id"], s["text"][:150])


def test_example_traits_have_genotypic_correlations_below_one():
    rows = next(s for s in run("gcorr")["sections"] if s.get("heading") == "Pairwise coefficients")["rows"]
    assert all(abs(r[1]) < 1 for r in rows), rows


def test_template_rules_cover_the_new_input_rules(client):
    rules = " ".join(client.get("/api/template/info").json()["rules"])
    for words in ("NA, -, . and ?", "decimal comma", "Cell D7", "3 MB"):
        assert words in rules, words
# ---------------------------------------------------------------- Vercel Web Analytics
def test_analytics_is_on_every_page_and_never_sends_the_fragment(client):
    """Share links carry the data after '#': the beforeSend hook must reduce every URL to origin + path."""
    for url in ("/", "/privacy", "/analyses", "/faq"):
        html = client.get(url).text
        assert '<script src="/static/analytics.js"></script>' in html, url
        assert '<script defer src="/_vercel/insights/script.js"></script>' in html, url
    js = client.get("/static/analytics.js").text
    assert "beforeSend" in js and "u.origin + u.pathname" in js
    assert client.get("/_vercel/insights/script.js").status_code == 200        # the local stand-in
    policy = client.get("/privacy").text
    assert "Vercel Web Analytics" in policy and "no analytics" not in policy
