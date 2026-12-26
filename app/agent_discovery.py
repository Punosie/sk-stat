"""Machine-readable doors into SK Stat for AI agents.

- Link headers on the home page (RFC 8288) pointing at the catalogues below
- Markdown for agents: a request whose Accept header prefers text/markdown gets the page as markdown (Vary: Accept)
- /.well-known/api-catalog (RFC 9727), /.well-known/ai-catalog.json (ARD / AI Catalog)
- /.well-known/agent-skills/index.json and one SKILL.md (Agent Skills Discovery v0.2.0)
- /mcp: a small stateless MCP server (streamable HTTP, JSON responses) with list / describe / run tools,
  and its server card at /mcp/server-card (SEP-2127)
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

DISCLAIMER = ("SK Stat is a free, personal, non-commercial project; results are provided as is. "
              "Verify every result before you publish it.")
MCP_PROTOCOLS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
SKILL_NAME = "sk-stat-analyses"
CARD_SCHEMA = "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json"
SKILLS_SCHEMA = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"
PUBLIC_JSON = {"Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=3600"}


# ---------------------------------------------------------------- content negotiation
def _q_values(accept: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for part in accept.split(","):
        bits = [b.strip() for b in part.split(";")]
        if not bits[0]:
            continue
        q = 1.0
        for b in bits[1:]:
            if b.lower().startswith("q="):
                try:
                    q = float(b[2:])
                except ValueError:
                    q = 0.0
        out[bits[0].lower()] = max(q, out.get(bits[0].lower(), 0.0))
    return out


def prefers_markdown(accept: str) -> bool:
    """True when the client names text/markdown and ranks it at least as high as text/html."""
    q = _q_values(accept or "")
    md = max(q.get("text/markdown", 0.0), q.get("text/x-markdown", 0.0))
    return md > 0 and md >= q.get("text/html", 0.0)


class _Markdown(HTMLParser):
    """A small HTML -> markdown pass for the site's own pages: headings, paragraphs, lists, links, tables, code."""
    SKIP = {"script", "style", "svg", "noscript", "template", "nav", "header", "footer", "button", "form", "dialog",
            "select", "textarea", "head"}
    BLOCK = {"p", "div", "section", "article", "main", "ul", "ol", "table", "blockquote", "details", "summary", "dl",
             "dt", "dd", "figure", "figcaption", "aside"}

    def __init__(self, base: str):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.out: list[str] = []
        self.skip = 0
        self.links: list[tuple[int, str | None]] = []
        self.lists = 0
        self.pre = False
        self.title = ""
        self._in_title = False
        self.rows: list[int] = []     # per open table: rows finished so far
        self.cells = 0

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        if self.skip or tag in self.SKIP:
            if tag in self.SKIP:
                self.skip += 1
            return
        a = dict(attrs)
        if re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in ("ul", "ol"):
            self.lists += 1
            self.out.append("\n")
        elif tag == "li":
            self.out.append("\n" + "  " * max(self.lists - 1, 0) + "- ")
        elif tag in self.BLOCK:
            if tag == "table":
                self.rows.append(0)
            self.out.append("\n\n")
        elif tag == "br":
            self.out.append("\n")
        elif tag == "tr":
            self.cells = 0
            self.out.append("\n|")
        elif tag == "a":
            self.links.append((len(self.out), a.get("href")))
            self.out.append("[")
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code" and not self.pre:
            self.out.append("`")
        elif tag == "pre":
            self.pre = True
            self.out.append("\n\n```\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if self.skip:
            if tag in self.SKIP:
                self.skip -= 1
            return
        if re.fullmatch(r"h[1-6]", tag) or tag in self.BLOCK:
            self.out.append("\n\n")
        if tag in ("ul", "ol"):
            self.lists = max(self.lists - 1, 0)
        elif tag in ("td", "th"):
            self.cells += 1
            self.out.append(" |")
        elif tag == "tr" and self.rows:
            if self.rows[-1] == 0 and self.cells:      # a header row makes it a markdown table
                self.out.append("\n|" + "---|" * self.cells)
            self.rows[-1] += 1
        elif tag == "table" and self.rows:
            self.rows.pop()
        elif tag == "a" and self.links:
            start, href = self.links.pop()
            text = "".join(self.out[start + 1:]).strip()
            if href and text and not href.startswith(("#", "javascript:", "mailto:")):
                self.out.append(f"]({urljoin(self.base, href)})")
            else:
                self.out[start] = ""
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code" and not self.pre:
            self.out.append("`")
        elif tag == "pre":
            self.pre = False
            self.out.append("\n```\n\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self.skip:
            return
        if self.pre:
            self.out.append(data)
        elif data.strip() or (self.out and not self.out[-1].endswith((" ", "\n"))):
            self.out.append(re.sub(r"\s+", " ", data))

    def markdown(self) -> str:
        text = "".join(self.out)
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n[ \t]+(?=[^-\s])", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        title = re.sub(r"\s+", " ", self.title).strip()
        if title and not re.search(r"^# ", text, re.M):
            text = f"# {title}\n\n{text}"
        return text + "\n"


def html_to_markdown(html: str, base: str) -> str:
    p = _Markdown(base)
    p.feed(html)
    p.close()
    return p.markdown()


def _add_vary(response: Response, value: str = "Accept") -> None:
    current = [v.strip() for v in response.headers.get("vary", "").split(",") if v.strip()]
    if value.lower() not in (v.lower() for v in current):
        response.headers["Vary"] = ", ".join(current + [value])


# ---------------------------------------------------------------- the documents
class AgentDocs:
    def __init__(self, site: str, version: str, catalog: Callable[[], list[dict]]):
        self.site = site
        self.version = version
        self.catalog = catalog
        self.host = urlparse(site).hostname or "localhost"

    # URLs
    @property
    def skill_url(self) -> str:
        return f"{self.site}/.well-known/agent-skills/{SKILL_NAME}/SKILL.md"

    @property
    def card_url(self) -> str:
        return f"{self.site}/mcp/server-card"

    def link_header(self) -> str:
        return ", ".join([
            '</.well-known/api-catalog>; rel="api-catalog"',
            '</.well-known/ai-catalog.json>; rel="ai-catalog"',
            '</openapi.json>; rel="service-desc"; type="application/vnd.oai.openapi+json"',
            f'</.well-known/agent-skills/{SKILL_NAME}/SKILL.md>; rel="service-doc"; type="text/markdown"',
            '</llms.txt>; rel="describedby"; type="text/plain"',
            '</.well-known/agent-skills/index.json>; rel="agent-skills"; type="application/json"',
        ])

    def api_catalog(self) -> dict:
        s = self.site
        return {"linkset": [
            {"anchor": f"{s}/api/",
             "service-desc": [{"href": f"{s}/openapi.json", "type": "application/vnd.oai.openapi+json"}],
             "service-doc": [{"href": self.skill_url, "type": "text/markdown"},
                             {"href": f"{s}/llms.txt", "type": "text/plain"}],
             "status": [{"href": f"{s}/api/version", "type": "application/json"}]},
            {"anchor": f"{s}/mcp",
             "service-desc": [{"href": self.card_url, "type": "application/mcp-server-card+json"}],
             "service-doc": [{"href": self.skill_url, "type": "text/markdown"}],
             "status": [{"href": f"{s}/api/version", "type": "application/json"}]},
        ]}

    def server_card(self) -> dict:
        reverse = ".".join(reversed(self.host.split(".")))
        return {
            "$schema": CARD_SCHEMA,
            "name": f"{reverse}/analyses",
            "version": self.version,
            "title": "SK Stat",
            "description": "Statistics for agricultural research: designs, ANOVA, C.D., breeding, genetics.",
            "websiteUrl": f"{self.site}/",
            "remotes": [{"type": "streamable-http", "url": f"{self.site}/mcp"}],
        }

    def ai_catalog(self) -> dict:
        urn = f"urn:air:{self.host}"
        return {
            "specVersion": "0.9",
            "host": {"displayName": "SK Stat", "identifier": f"{self.site}/"},
            "entries": [
                {"identifier": f"{urn}:analyses:mcp", "displayName": "SK Stat analyses (MCP server)",
                 "type": "application/mcp-server-card+json", "url": self.card_url,
                 "description": "List, describe and run SK Stat's agricultural statistics analyses.",
                 "representativeQueries": [
                     "analyse my RBD field trial and give the critical difference",
                     "run a split plot ANOVA on these yield data",
                     "compute heritability and genetic advance for these genotypes",
                     "which test should I use for a factorial experiment"]},
                {"identifier": f"{urn}:analyses:openapi", "displayName": "SK Stat HTTP API (OpenAPI)",
                 "type": "application/vnd.oai.openapi+json", "url": f"{self.site}/openapi.json",
                 "description": "The JSON API behind the web app: module list, analyses, exports, templates.",
                 "representativeQueries": [
                     "POST data to an ANOVA endpoint for a randomized block design",
                     "get the list of statistical analyses and their input fields",
                     "export analysis results to Excel"]},
                {"identifier": f"{urn}:analyses:skill", "displayName": "How to use SK Stat (agent skill)",
                 "type": "text/markdown", "url": self.skill_url,
                 "description": "Instructions for agents: data layout, the API, the MCP tools.",
                 "representativeQueries": [
                     "how do I lay out field trial data for SK Stat",
                     "how to call the SK Stat API from an agent"]},
            ],
        }

    def skill_md(self) -> str:
        s = self.site
        return f"""---
name: {SKILL_NAME}
description: Run agricultural-research statistics on SK Stat ({s}) - experimental designs (CRD, RBD, Latin square, factorial, split plot, strip plot) with ANOVA, SE(m), SE(d), C.D. and C.V., plant breeding and genetics, non-parametric and multivariate tests. Use when a user asks to analyse field-trial or breeding data.
---

# SK Stat analyses

SK Stat is a free web app for statistical analysis of agricultural research data. No login, no key, nothing stored on our servers.
{DISCLAIMER}

## Three ways in

1. **MCP** (streamable HTTP, stateless): `{s}/mcp`. Tools: `list_analyses`, `describe_analysis`, `run_analysis`.
   Server card: `{s}/mcp/server-card`.
2. **HTTP API** (OpenAPI at `{s}/openapi.json`):
   - `GET {s}/api/modules` - every analysis: `id`, `name`, `group`, `desc`, `help` and its `fields`
     (`name`, `label`, `type`, `default`, `options`, `info`).
   - `POST {s}/api/analyze/{{id}}` with JSON `{{"fields": {{"<field name>": "<value as text>", ...}}}}`.
     Send every field (use each field's `default` when the user gave nothing). The answer is
     `{{"title", "sections": [{{"title", "table" | "text" | "chart"...}}], "notes"}}`.
     A 400 with `detail` starting `Input problem:` means the data need fixing; tell the user what it says.
   - `POST {s}/api/writeup/{{id}}` - the same inputs; draft thesis text (results, methods, references) for designs and the newer analyses.
3. **The web page**: open `{s}/#<id>` (for example `{s}/#rbd`) for the user.

## Data layout

Values are pasted as text: one row per line, cells separated by tabs (or commas / spaces). For designs the usual
layout is one row per treatment and one column per replication (for example field `data` of `rbd`). A heading row
and a label column of treatment names are allowed. Many designs also accept the long Excel layout: one row per plot
with factor columns, a Replication column and one value column per character. For several characters in the
table layout, put one table per character in `data`, each under a line with its name, separated by a blank line;
the result then has `tabs`, one per character. Read each field's `info` for the exact layout.

## Choosing an analysis

- Field trial, one factor: `crd` (no blocks), `rbd` (blocks / replications), `lsd` (Latin square).
- Two or more factors: `factorial`, `split`, `strip`, `splitsplit`.
- Breeding and genetics, non-parametric tests and multivariate methods: see `list_analyses` or `{s}/analyses`.

## Reporting

Quote the tables as returned (means, SE(m), SE(d), C.D. at 5 %, C.V. %), keep the units the user gave, and remind
the user to verify the results before publishing.
"""

    def skill_bytes(self) -> bytes:
        return self.skill_md().encode("utf-8")

    def skills_index(self) -> dict:
        digest = hashlib.sha256(self.skill_bytes()).hexdigest()
        return {"$schema": SKILLS_SCHEMA, "skills": [{
            "name": SKILL_NAME, "type": "skill-md",
            "description": "Run agricultural-research statistics (designs, ANOVA with C.D., breeding, genetics) on SK Stat.",
            "url": self.skill_url, "digest": f"sha256:{digest}"}]}


# ---------------------------------------------------------------- MCP
def _rpc_error(rid, code: int, message: str, status: int = 200) -> JSONResponse:
    return JSONResponse({"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}}, status_code=status)


def _text(obj, is_error: bool = False) -> dict:
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, default=str)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


MCP_TOOLS = [
    {"name": "list_analyses", "title": "List analyses",
     "description": "List SK Stat's statistical analyses (id, name, group, one-line description). "
                    "Optionally filter by a word in the name, group or description.",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string", "description": "Optional word to filter by, e.g. 'split', 'heritability'."}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "describe_analysis", "title": "Describe an analysis",
     "description": "Show what an analysis needs: its input fields (name, label, type, default, options) and how to "
                    "lay out the data.",
     "inputSchema": {"type": "object", "properties": {
         "id": {"type": "string", "description": "Analysis id from list_analyses, e.g. 'rbd'."}}, "required": ["id"]},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "run_analysis", "title": "Run an analysis",
     "description": "Run an analysis and return its result tables (ANOVA, means, SE(m), SE(d), C.D., C.V., ...). "
                    "Field values are text; data are rows separated by newlines and cells by tabs. Fields left out "
                    "take their defaults, except text areas (the data), which are left empty.",
     "inputSchema": {"type": "object", "properties": {
         "id": {"type": "string", "description": "Analysis id, e.g. 'rbd'."},
         "fields": {"type": "object", "additionalProperties": {"type": "string"},
                    "description": "Field name -> value as text, as listed by describe_analysis."}},
         "required": ["id", "fields"]},
     "annotations": {"readOnlyHint": True, "idempotentHint": True, "openWorldHint": False}},
]


def _describe(m: dict) -> dict:
    fields = []
    for f in m["fields"]:
        d = {k: f[k] for k in ("name", "label", "type", "default", "info") if k in f}
        if f.get("options"):
            d["options"] = [o[0] if isinstance(o, list | tuple) else o for o in f["options"]]
        fields.append(d)
    return {"id": m["id"], "name": m["name"], "group": m["group"], "description": m["desc"],
            "help": m.get("help", ""), "fields": fields}


class McpServer:
    def __init__(self, docs: AgentDocs, run: Callable[[str, dict[str, str]], tuple[int, dict]]):
        self.docs = docs
        self.run = run

    def _modules(self) -> dict[str, dict]:
        return {m["id"]: m for m in self.docs.catalog() if m.get("fields")}

    def call_tool(self, name: str, args: dict) -> dict:
        mods = self._modules()
        if name == "list_analyses":
            q = str(args.get("query") or "").lower().strip()
            rows = [{"id": m["id"], "name": m["name"], "group": m["group"], "description": m["desc"]}
                    for m in mods.values()
                    if not q or q in f"{m['id']} {m['name']} {m['group']} {m['desc']}".lower()]
            return _text({"analyses": rows, "note": DISCLAIMER})
        mid = str(args.get("id") or "")
        m = mods.get(mid)
        if not m:
            return _text(f"Unknown analysis id '{mid}'. Call list_analyses for the ids.", is_error=True)
        if name == "describe_analysis":
            d = _describe(m)
            d["page"] = f"{self.docs.site}/#{mid}"
            return _text(d)
        # run_analysis
        given = args.get("fields") or {}
        if not isinstance(given, dict):
            return _text("'fields' must be an object of field name -> text value.", is_error=True)
        fields = {f["name"]: ("" if f["type"] == "textarea" else str(f.get("default", "")))
                  for f in m["fields"]}
        unknown = sorted(set(given) - set(fields))
        if unknown:
            return _text(f"Unknown field(s) for '{mid}': {', '.join(unknown)}. "
                         f"Known: {', '.join(fields)}.", is_error=True)
        fields.update({k: "" if v is None else str(v) for k, v in given.items()})
        status, body = self.run(mid, fields)
        if status != 200:
            return _text(body.get("detail") or body, is_error=True)
        return _text({"result": body, "page": f"{self.docs.site}/#{mid}", "note": DISCLAIMER})

    def handle(self, msg) -> JSONResponse | Response:
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            return _rpc_error(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid request", 400)
        method, rid, params = msg["method"], msg.get("id"), msg.get("params") or {}
        if "id" not in msg:                       # a notification: accepted, no answer
            return Response(status_code=202)
        if method == "initialize":
            asked = params.get("protocolVersion")
            result = {"protocolVersion": asked if asked in MCP_PROTOCOLS else MCP_PROTOCOLS[0],
                      "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": self.docs.server_card()["name"], "title": "SK Stat",
                                     "version": self.docs.version, "websiteUrl": f"{self.docs.site}/"},
                      "instructions": "Agricultural research statistics. Call list_analyses, then describe_analysis "
                                      "for the fields, then run_analysis. " + DISCLAIMER}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": MCP_TOOLS}
        elif method == "tools/call":
            name = params.get("name")
            if name not in {t["name"] for t in MCP_TOOLS}:
                return _rpc_error(rid, -32602, f"Unknown tool: {name}")
            result = self.call_tool(name, params.get("arguments") or {})
        elif method in ("resources/list", "prompts/list"):
            result = {method.split("/")[0]: []}
        else:
            return _rpc_error(rid, -32601, f"Method not found: {method}")
        return JSONResponse({"jsonrpc": "2.0", "id": rid, "result": result})


# ---------------------------------------------------------------- wiring
def install(app: FastAPI, *, site: str, version: str, catalog: Callable[[], list[dict]],
            run: Callable[[str, dict[str, str]], tuple[int, dict]], home_markdown: Callable[[], str]) -> AgentDocs:
    docs = AgentDocs(site, version, catalog)
    mcp = McpServer(docs, run)

    @app.middleware("http")
    async def agent_negotiation(request: Request, call_next):
        response = await call_next(request)
        path = request.url.path
        ctype = response.headers.get("content-type", "")
        if path == "/" and request.method == "GET":
            response.headers["Link"] = docs.link_header()
        if request.method != "GET" or not ctype.startswith("text/html"):
            return response
        _add_vary(response)
        if response.status_code != 200 or not prefers_markdown(request.headers.get("accept", "")):
            return response
        if path == "/":
            text = home_markdown()
        else:
            body = b"".join([chunk async for chunk in response.body_iterator])
            text = html_to_markdown(body.decode("utf-8", "replace"), f"{site}{path}")
        headers = {k: v for k, v in response.headers.items() if k.lower() not in ("content-length", "content-type")}
        return Response(text, media_type="text/markdown; charset=utf-8", headers=headers)

    @app.get("/.well-known/api-catalog", include_in_schema=False)
    def api_catalog():
        return Response(json.dumps(docs.api_catalog(), indent=1),
                        media_type='application/linkset+json; profile="https://www.rfc-editor.org/info/rfc9727"',
                        headers=PUBLIC_JSON)

    @app.get("/.well-known/ai-catalog.json", include_in_schema=False)
    def ai_catalog():
        return Response(json.dumps(docs.ai_catalog(), indent=1), media_type="application/ai-catalog+json",
                        headers=PUBLIC_JSON)

    @app.get("/.well-known/agent-skills/index.json", include_in_schema=False)
    def skills_index():
        return JSONResponse(docs.skills_index(), headers=PUBLIC_JSON)

    @app.get(f"/.well-known/agent-skills/{SKILL_NAME}/SKILL.md", include_in_schema=False)
    def skill_md():
        return Response(docs.skill_bytes(), media_type="text/markdown; charset=utf-8", headers=PUBLIC_JSON)

    @app.get("/mcp/server-card", include_in_schema=False)
    def server_card():
        return Response(json.dumps(docs.server_card(), indent=1), media_type="application/mcp-server-card+json",
                        headers=PUBLIC_JSON)

    @app.post("/mcp", include_in_schema=False)
    async def mcp_endpoint(request: Request):
        try:
            msg = json.loads(await request.body())
        except (ValueError, UnicodeDecodeError):
            return _rpc_error(None, -32700, "Parse error", 400)
        return mcp.handle(msg)

    @app.get("/mcp", include_in_schema=False)
    def mcp_get():
        # no server-initiated stream: this server only answers POSTed requests
        return Response(status_code=405, headers={"Allow": "POST"})

    return docs
