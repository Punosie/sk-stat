"""Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, catalogues, agent skill, MCP."""
import hashlib
import json
import re

import pytest
from agent_discovery import html_to_markdown, prefers_markdown
from modules import catalog

RBD = {"data": "25.1\t26.0\t24.8\n28.4\t27.9\t29.1\n22.0\t23.5\t21.8\n30.2\t31.0\t29.6\n26.5\t25.7\t27.2"}


def _rpc(client, method, params=None, rid=1):
    r = client.post("/mcp", json={"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}},
                    headers={"Accept": "application/json, text/event-stream"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["jsonrpc"] == "2.0" and body["id"] == rid
    return body


def test_robots_has_content_signals_and_only_known_extras(client):
    text = client.get("/robots.txt").text
    assert text.count("Content-Signal: search=yes, ai-input=yes, ai-train=yes") == 2
    # Lighthouse calls unknown directives errors: Content-Signal is the one extra we keep (agent-readiness)
    directives = {line.split(":", 1)[0].strip().lower() for line in text.splitlines() if ":" in line}
    assert directives <= {"user-agent", "allow", "disallow", "sitemap", "content-signal"}
    # every directive still sits under a User-agent group
    assert text.startswith("User-agent:")


def test_home_link_headers(client):
    r = client.get("/")
    link = r.headers["link"]
    for rel, target in (("api-catalog", "/.well-known/api-catalog"), ("ai-catalog", "/.well-known/ai-catalog.json"),
                        ("service-desc", "/openapi.json"), ("describedby", "/llms.txt")):
        assert f'<{target}>; rel="{rel}"' in link
    assert 'rel="ai-catalog"' in r.text and "/static/webmcp.js?v=" in r.text


def test_markdown_negotiation(client):
    html_page = client.get("/", headers={"Accept": "text/html,*/*;q=0.8"})
    assert html_page.headers["content-type"].startswith("text/html")
    assert "Accept" in html_page.headers["vary"]
    md = client.get("/", headers={"Accept": "text/markdown"})
    assert md.status_code == 200
    assert md.headers["content-type"] == "text/markdown; charset=utf-8"
    assert "Accept" in md.headers["vary"]
    assert md.text.startswith("# SK Stat")
    assert md.headers["link"] == html_page.headers["link"]
    # any HTML page converts, with absolute links and no scripts
    page = client.get("/analyses/rbd", headers={"Accept": "text/markdown, text/html;q=0.5"})
    assert page.headers["content-type"].startswith("text/markdown")
    assert "<script" not in page.text and "<div" not in page.text
    assert re.search(r"^# .+", page.text, re.M)
    assert re.search(r"\]\(https?://[^)]+\)", page.text)
    assert re.search(r"^\|Treatment \|.*\n\|(---\|)+$", page.text, re.M)      # worked-example table is a real table
    # HEAD, API answers and other types are left alone
    assert client.get("/robots.txt", headers={"Accept": "text/markdown"}).headers["content-type"].startswith("text/plain")


@pytest.mark.parametrize("accept,expected", [
    ("text/markdown", True), ("text/markdown, text/html;q=0.9", True), ("text/html, text/markdown;q=0.5", False),
    ("text/html,application/xhtml+xml,*/*;q=0.8", False), ("", False), ("text/markdown;q=0", False),
    ("text/html;q=0.5, text/x-markdown", True)])
def test_prefers_markdown(accept, expected):
    assert prefers_markdown(accept) is expected


def test_html_to_markdown_basics():
    md = html_to_markdown('<html><head><title>T</title><script>x()</script></head><body><nav>menu</nav><main>'
                          '<h1>Head</h1><p>Some <strong>bold</strong> and <a href="/faq">a link</a>.</p>'
                          '<ul><li>one</li><li>two</li></ul><a href="#top">skip</a></main></body></html>',
                          "https://example.org/page")
    assert "# Head" in md and "**bold**" in md and "[a link](https://example.org/faq)" in md
    assert "- one" in md and "- two" in md and "menu" not in md and "x()" not in md and "#top" not in md


def test_api_catalog(client):
    r = client.get("/.well-known/api-catalog")
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/linkset+json")
    linkset = r.json()["linkset"]
    api = linkset[0]
    assert api["anchor"].endswith("/api/")
    assert api["service-desc"][0]["href"].endswith("/openapi.json")
    assert api["service-doc"] and api["status"][0]["href"].endswith("/api/version")
    # what it points at answers
    assert client.get("/openapi.json").json()["paths"]["/api/analyze/{module_id}"]
    assert client.get("/api/version").status_code == 200


def test_ai_catalog(client):
    r = client.get("/.well-known/ai-catalog.json")
    assert r.status_code == 200 and r.headers["content-type"] == "application/ai-catalog+json"
    assert r.headers["access-control-allow-origin"] == "*"
    doc = r.json()
    assert doc["specVersion"] and doc["entries"]
    for e in doc["entries"]:
        assert re.fullmatch(r"urn:air:[a-z0-9.\-]+(:[a-z0-9/\-]+){1,2}", e["identifier"])
        assert e["type"] and e["displayName"] and ("url" in e) != ("data" in e)
        assert 2 <= len(e["representativeQueries"]) <= 5
        path = re.sub(r"^https?://[^/]+", "", e["url"])
        assert client.get(path).status_code == 200, path
    mcp = [e for e in doc["entries"] if e["type"] == "application/mcp-server-card+json"]
    assert len(mcp) == 1


def test_server_card(client):
    r = client.get("/mcp/server-card")
    assert r.status_code == 200 and r.headers["content-type"] == "application/mcp-server-card+json"
    assert r.headers["access-control-allow-origin"] == "*"
    assert r.headers["cache-control"] == "public, max-age=3600"
    card = r.json()
    assert card["$schema"] == "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json"
    assert card["name"].count("/") == 1 and re.fullmatch(r"[a-z0-9.\-]+/[a-z0-9.\-]+", card["name"])
    assert card["version"] and len(card["description"]) <= 100
    assert card["remotes"] == [{"type": "streamable-http", "url": card["remotes"][0]["url"]}]
    assert card["remotes"][0]["url"].endswith("/mcp")
    assert "tools" not in card


def test_agent_skills_index_digest_matches(client):
    r = client.get("/.well-known/agent-skills/index.json")
    assert r.status_code == 200
    idx = r.json()
    assert idx["$schema"] == "https://schemas.agentskills.io/discovery/0.2.0/schema.json"
    (skill,) = idx["skills"]
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", skill["name"]) and len(skill["name"]) <= 64
    assert skill["type"] == "skill-md" and skill["description"]
    md = client.get(re.sub(r"^https?://[^/]+", "", skill["url"]))
    assert md.status_code == 200 and md.headers["content-type"].startswith("text/markdown")
    assert skill["digest"] == "sha256:" + hashlib.sha256(md.content).hexdigest()
    assert md.text.startswith(f"---\nname: {skill['name']}\n")
    assert "Verify every result before you publish it" in md.text


def test_mcp_handshake_and_tools(client):
    init = _rpc(client, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "test", "version": "1"}})["result"]
    assert init["protocolVersion"] == "2025-06-18" and "tools" in init["capabilities"]
    assert _rpc(client, "initialize", {"protocolVersion": "1999-01-01"})["result"]["protocolVersion"] == "2025-11-25"
    note = client.post("/mcp", json={"jsonrpc": "2.0", "method": "notifications/initialized"})
    assert note.status_code == 202 and note.content == b""
    assert _rpc(client, "ping")["result"] == {}
    names = {t["name"] for t in _rpc(client, "tools/list")["result"]["tools"]}
    assert names == {"list_analyses", "describe_analysis", "run_analysis"}
    assert _rpc(client, "nope")["error"]["code"] == -32601
    assert client.post("/mcp", content=b"{not json").status_code == 400
    assert client.get("/mcp").status_code == 405


def _call(client, name, args):
    res = _rpc(client, "tools/call", {"name": name, "arguments": args})["result"]
    return res["isError"], (json.loads(res["content"][0]["text"]) if not res["isError"] else res["content"][0]["text"])


def test_mcp_list_and_describe(client):
    err, out = _call(client, "list_analyses", {})
    assert not err and len(out["analyses"]) == len(catalog())
    err, out = _call(client, "list_analyses", {"query": "split"})
    assert not err and any(a["id"] == "split" for a in out["analyses"])
    err, out = _call(client, "describe_analysis", {"id": "rbd"})
    assert not err and out["id"] == "rbd" and {f["name"] for f in out["fields"]} >= {"data", "method"}
    assert out["page"].endswith("/#rbd")
    err, msg = _call(client, "describe_analysis", {"id": "zzz"})
    assert err and "list_analyses" in msg


def test_mcp_run_matches_http_api(client, analyze):
    err, out = _call(client, "run_analysis", {"id": "rbd", "fields": RBD})
    assert not err
    defaults = {f["name"]: f["default"] for f in next(m for m in catalog() if m["id"] == "rbd")["fields"]
                if f["type"] != "textarea"}
    assert out["result"] == analyze("rbd", **{**defaults, **RBD})
    assert "Verify every result" in out["note"]
    err, msg = _call(client, "run_analysis", {"id": "rbd", "fields": {"data": "1\tx"}})
    assert err and "Input problem" in msg
    err, msg = _call(client, "run_analysis", {"id": "rbd", "fields": {"bogus": "1"}})
    assert err and "bogus" in msg


def test_webmcp_script_registers_three_tools(client):
    js = client.get("/static/webmcp.js").text
    assert "toolManager" in js and "modelContext" in js
    for name in ("list_analyses", "open_analysis", "run_analysis"):
        assert f"name: '{name}'" in js
