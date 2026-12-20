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
