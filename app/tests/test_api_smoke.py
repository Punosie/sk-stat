"""Every module through the API: defaults, every select option, Windows line endings, blank names,
and bad input (must be a 400 with a message, never a 500). Results must not contain NaN/inf."""
import math

import pytest
from modules import MODULES

IDS = [m["id"] for m in MODULES]
# options whose validity depends on the data layout (the example is a half diallel, so Method 1/3 must refuse it)
DATA_DEPENDENT = {("diallel", "method=1"), ("diallel", "method=3"), ("diallel", "method=4"),
                  # forcing a layout that does not match the example's long-format sheet must give a clear 400
                  ("multichar", "layout=wide"), ("multichar", "layout=wide_rep"), ("multichar", "layout=stacked"),
                  ("convert", "layout=grouped"), ("convert", "layout=side"),
                  # a field layout needs at least two treatment names
                  ("layout", "names blank"), ("layout", "one name")}


def _defaults(m):
    return {f["name"]: str(f.get("default", "")) for f in m["fields"]}


def _variants(m):
    d = _defaults(m)
    yield "defaults", d
    yield "CRLF", {k: (v.replace("\n", "\r\n") + "\r\n" if "\n" in v else v) for k, v in d.items()}
    if "names" in d:
        yield "names blank", {**d, "names": ""}
        yield "one name", {**d, "names": "Only"}
    for f in m["fields"]:
        if f.get("type") == "select":
            for val, _ in f["options"]:
                yield f"{f['name']}={val}", {**d, f["name"]: val}


def _bad_values(o, path=""):
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        yield path
    elif isinstance(o, str) and o.strip().lower() in ("nan", "inf", "-inf"):
        yield path
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from _bad_values(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _bad_values(v, f"{path}[{i}]")


def test_catalog_lists_every_module(client):
    assert [m["id"] for m in client.get("/api/modules").json()] == IDS


@pytest.mark.parametrize("mid", IDS)
def test_module_variants(client, mid):
    m = next(x for x in MODULES if x["id"] == mid)
    for tag, fields in _variants(m):
        r = client.post(f"/api/analyze/{mid}", json={"fields": fields})
        if (mid, tag) in DATA_DEPENDENT and r.status_code == 400:
            assert r.json()["detail"].startswith("Input problem")
            continue
        if tag == "one name" and r.status_code == 400:
            # a names list that does not fit the data is refused with a message, never silently replaced (audit L2)
            assert r.json()["detail"].startswith("Input problem") and "names were given" in r.json()["detail"]
            continue
        assert r.status_code == 200, f"{mid} [{tag}]: HTTP {r.status_code} {r.text[:300]}"
        assert not list(_bad_values(r.json())), f"{mid} [{tag}]: NaN/inf in output"


@pytest.mark.parametrize("mid", IDS)
@pytest.mark.parametrize("data", ["abc\tdef", "", "1\t2\n3\tabc\n5\t6"])   # text inside the numbers
def test_bad_input_is_a_clean_400(client, mid, data):
    m = next(x for x in MODULES if x["id"] == mid)
    if not any(f["name"] == "data" for f in m["fields"]):
        pytest.skip("module takes no pasted data (planning tools)")
    r = client.post(f"/api/analyze/{mid}", json={"fields": {**_defaults(m), "data": data}})
    assert r.status_code == 400, f"{mid}: HTTP {r.status_code} {r.text[:300]}"
    assert r.json()["detail"].startswith("Input problem")


def test_unknown_module_is_404(client):
    assert client.post("/api/analyze/nope", json={"fields": {}}).status_code == 404


def test_feedback_requires_consent(client):
    body = {"kind": "feedback", "message": "A perfectly fine message."}
    r = client.post("/api/feedback", json=body)
    assert r.status_code == 400 and "consent" in r.json()["detail"]
    r = client.post("/api/feedback", json={**body, "consent": False})
    assert r.status_code == 400
    # the honeypot still wins: bots get a silent OK and nothing is stored
    assert client.post("/api/feedback", json={**body, "website": "x"}).status_code == 200


def test_feedback_with_consent_records_it(client, monkeypatch, tmp_path):
    import server
    monkeypatch.setattr(server, "RESEND_API_KEY", "")
    monkeypatch.setitem(server.SMTP, "SMTP_HOST", "")
    monkeypatch.setattr(server, "FEEDBACK_FILE", tmp_path / "fb.jsonl")
    monkeypatch.setattr(server, "_feedback_times", {})
    r = client.post("/api/feedback", json={"kind": "feedback", "message": "A perfectly fine message.", "consent": True})
    assert r.status_code == 200
    saved = (tmp_path / "fb.jsonl").read_text(encoding="utf-8")
    assert '"consent": true' in saved and server.LEGAL_UPDATED in saved


def test_unexpected_error_is_generic_with_request_id(client, monkeypatch):
    from modules import BY_ID

    def boom(fields):
        raise RuntimeError("secret internal detail /srv/app/x.py")
    monkeypatch.setitem(BY_ID["t2"], "run", boom)
    r = client.post("/api/analyze/t2", json={"fields": {"data": "1 2\n3 4"}})
    assert r.status_code == 500
    j = r.json()
    assert len(j["request_id"]) == 8 and j["request_id"] in j["detail"]
    assert "secret" not in r.text and "RuntimeError" not in r.text and "Traceback" not in r.text


def test_oversize_text_is_a_user_error(client):
    r = client.post("/api/analyze/descriptive", json={"fields": {"data": "1\n" * 20_001, "names": ""}})
    assert r.status_code == 400 and "more than 20,000 rows" in r.json()["detail"]
    r = client.post("/api/analyze/descriptive", json={"fields": {"data": "1" * 2_000_001, "names": ""}})
    assert r.status_code == 400 and "characters" in r.json()["detail"]


def test_feedback_limiter_uses_forwarded_ip(client, monkeypatch, tmp_path):
    import server
    monkeypatch.setattr(server, "RESEND_API_KEY", "")
    monkeypatch.setattr(server, "FEEDBACK_FILE", tmp_path / "fb.jsonl")
    seen = {}
    monkeypatch.setattr(server, "_feedback_times", seen)
    body = {"kind": "feedback", "message": "A perfectly fine message.", "consent": True}
    client.post("/api/feedback", json=body, headers={"x-forwarded-for": "203.0.113.9, 10.0.0.1"})
    client.post("/api/feedback", json=body, headers={"x-real-ip": "198.51.100.7"})
    assert set(seen) == {"203.0.113.9", "198.51.100.7"}


def test_feedback_recipient_has_no_hardcoded_default():
    import server
    assert "@" not in (server.FEEDBACK_TO or "") or server.FEEDBACK_TO == __import__("os").environ.get("FEEDBACK_TO")
