"""SK Stat web server.  Run:  python server.py  then open http://127.0.0.1:8000"""
from __future__ import annotations

import html
import json
import logging
import mimetypes
import os
import re
import smtplib
import ssl
import time
import traceback
import urllib.request
import uuid
from datetime import UTC, datetime
from email.message import EmailMessage
from functools import lru_cache
from html import escape as html_escape
from pathlib import Path

import agent_discovery
import numpy as np
from content_pages import Content
from docx_export import export_docx
from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fileio import (
    TEMPLATE_BLANK,
    TEMPLATE_DESIGNS,
    TEMPLATE_EXAMPLE,
    TEMPLATE_RULES,
    data_sheet_xlsx,
    export_xlsx,
    parse_upload,
    table_layout_example,
)
from home_page import home_html
from modules import BY_ID, catalog, explain_error_action
from og_image import render as render_og
from opstat_engine import __version__, writeup
from opstat_engine.common import CELL_OFFSET, normalise_grid
from opstat_engine.limits import check_text_size
from pydantic import BaseModel
from seo_guides import CONTENT_UPDATED, GUIDE
from seo_pages import Pages
from site_footer import site_footer
from starlette.exceptions import HTTPException as StarletteHTTPException

ROOT = Path(__file__).parent


def _load_env(path: Path) -> None:
    """Read KEY=value lines from a local .env file (never committed) into the environment; real environment
    variables, such as those set on Vercel, win."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env(ROOT / ".env.local")        # e.g. written by `vercel env pull`; read first, so it wins over .env
_load_env(ROOT / ".env")
mimetypes.add_type("font/woff2", ".woff2")      # not in every platform's mime table (Windows); the CSP and nosniff want the right type

app = FastAPI(title="SK Stat", version=__version__, docs_url=None, redoc_url=None)   # /openapi.json stays; the
# Swagger and ReDoc pages load scripts from a CDN that the Content-Security-Policy (rightly) blocks, so they were blank
log = logging.getLogger("uvicorn.error")
SLOW_MS = 1000


@app.middleware("http")
async def timing(request: Request, call_next):
    """Log duration and payload size of every analysis call; flag slow ones."""
    t0 = time.perf_counter()
    response = await call_next(request)
    if request.url.path.startswith("/api/analyze/"):
        ms = (time.perf_counter() - t0) * 1000
        size = request.headers.get("content-length", "?")
        msg = f"analyze {request.url.path.rsplit('/', 1)[-1]} -> {response.status_code} in {ms:.1f} ms ({size} B)"
        (log.warning if ms > SLOW_MS else log.info)(("SLOW " if ms > SLOW_MS else "") + msg)
    return response


# Everything the page needs comes from this site; inline style attributes and the small theme script in <head> are
# allowed, images may be data:/blob: URLs (graph exports). HTTPS (HSTS) is enforced by the host.
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
                               "img-src 'self' data: blob:; connect-src 'self'; font-src 'self'; object-src 'none'; "
                               "base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
    "X-Frame-Options": "DENY",
}


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    for k, v in SECURITY_HEADERS.items():
        response.headers.setdefault(k, v)
    return response


# ---- search engines: the public address, robots.txt and sitemap.xml
SITE_URL = os.environ.get("SITE_URL", "https://sk-stat.vercel.app").rstrip("/")
# Google Search Console "HTML tag" verification: set GOOGLE_SITE_VERIFICATION to the content="…" value it gives you
GOOGLE_SITE_VERIFICATION = os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip()
SEO = Pages(ROOT, SITE_URL, __version__)
CONTENT = Content(SEO, ROOT)


# search engines and AI assistants that may read the site (listed so their operators see an explicit welcome)
CRAWLERS = ["Googlebot", "Bingbot", "DuckDuckBot", "Applebot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
            "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended",
            "CCBot", "Meta-ExternalAgent", "Amazonbot", "cohere-ai", "MistralAI-User"]


@app.get("/robots.txt", include_in_schema=False)
def robots():
    # Content Signals (contentsignals.org): the site is free to read, cite, answer from and learn from
    rules = "Content-Signal: search=yes, ai-input=yes, ai-train=yes\nAllow: /\nDisallow: /api/\nDisallow: /feedback\n"
    named = "".join(f"User-agent: {bot}\n" for bot in CRAWLERS)
    # the AI catalogue is found at /.well-known/ai-catalog.json and through the home page's Link header; an Agentmap:
    # line here would only add a directive that Lighthouse's robots.txt check reports as unknown
    return Response(f"{named}{rules}\nUser-agent: *\n{rules}\nSitemap: {SITE_URL}/sitemap.xml\n",
                    media_type="text/plain")


@app.get("/llms.txt", include_in_schema=False)
def llms_txt():
    """Short guide to the site for AI assistants (llmstxt.org convention)."""
    return Response(SEO.llms(extra=CONTENT.llms_lines()), media_type="text/plain; charset=utf-8")


@app.get("/llms-full.txt", include_in_schema=False)
def llms_full_txt():
    return Response(SEO.llms(full=True, extra=CONTENT.llms_lines(full=True)), media_type="text/plain; charset=utf-8")


@app.get("/faq", response_class=HTMLResponse, include_in_schema=False)
def faq_page():
    return HTMLResponse(SEO.faq())


def _content_page(path: str):
    page = CONTENT.render(path)
    if page is None:
        raise HTTPException(404, "No such page")
    return HTMLResponse(page)


for _path in CONTENT.static:                                  # /about, /contact, /validation, /cite, /changelog, /glossary, /guides
    app.add_api_route(_path, (lambda p: lambda: _content_page(p))(_path), methods=["GET"], response_class=HTMLResponse,
                      include_in_schema=False)


@app.get("/guides/{slug}", response_class=HTMLResponse, include_in_schema=False)
def guide_page(slug: str):
    return _content_page(f"/guides/{slug}")


@app.get("/compare/opstat-alternative", include_in_schema=False)
def retired_comparison():
    """This comparison page was withdrawn; send old links to the home page permanently."""
    return RedirectResponse("/", status_code=301)


@app.get("/compare/{slug}", response_class=HTMLResponse, include_in_schema=False)
def compare_page(slug: str):
    return _content_page(f"/compare/{slug}")


@app.get("/use-cases/{slug}", response_class=HTMLResponse, include_in_schema=False)
def use_case_page(slug: str):
    return _content_page(f"/use-cases/{slug}")


@app.middleware("http")
async def no_trailing_slash(request: Request, call_next):
    """'/analyses/' and the like move permanently (308) to the address without the slash, so search engines keep one
    URL per page (Starlette's own slash redirect is a temporary 307)."""
    path = request.url.path
    if (request.method in ("GET", "HEAD") and len(path) > 1 and path.endswith("/")
            and not path.startswith(("/static/", "/api/", "/.well-known/"))):
        target = path.rstrip("/") + (f"?{request.url.query}" if request.url.query else "")
        return RedirectResponse(target, status_code=308)
    return await call_next(request)


# old or alternative addresses that should send visitors (and search engines) to the canonical site
REDIRECT_HOSTS = {h.strip().lower() for h in os.environ.get("REDIRECT_HOSTS", "skstat.vercel.app").split(",") if h.strip()}
VERIFY_PATHS = {"/BingSiteAuth.xml"}


@app.middleware("http")
async def canonical_host(request: Request, call_next):
    # search-engine ownership files answer on every host, so the alias can be verified as well as the main address
    if (request.headers.get("host", "").split(":")[0].lower() in REDIRECT_HOSTS
            and request.url.path not in VERIFY_PATHS and not request.url.path.startswith("/google")):
        target = SITE_URL + request.url.path + (f"?{request.url.query}" if request.url.query else "")
        return RedirectResponse(target, status_code=301)
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        # versioned files (?v=…) never change, so browsers may keep them; others are re-checked after an hour
        # fonts never change under the same name, and the stylesheet that loads them carries no ?v=, so they are always long-cached
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable" \
            if "v=" in request.url.query or request.url.path.endswith(".woff2") else "public, max-age=3600"
    return response


_MASCOT_WORRIED = (
    '<svg class="mascot lg" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    '<g fill="#fdfbe8" stroke="#fdfbe8" stroke-width="7" stroke-linejoin="round"><path d="M32 23C45 23 51 32 50 41C49 51 42 56 32 56C22 56 15 51 14 41C13 32 19 23 32 23Z"/>'
    '<path d="M32 24C24 25 15 21 14 12C23 10 31 15 32 24Z"/><path d="M32 24C32 15 39 8 49 9C50 19 42 25 32 24Z"/></g>'
    '<path d="M32 23C45 23 51 32 50 41C49 51 42 56 32 56C22 56 15 51 14 41C13 32 19 23 32 23Z" fill="#b6f24a" stroke="#14532d" stroke-width="2.600" stroke-linejoin="round"/>'
    '<g fill="#5bd16a" stroke="#14532d" stroke-width="2.600" stroke-linejoin="round"><path d="M32 24C24 25 15 21 14 12C23 10 31 15 32 24Z"/><path d="M32 24C32 15 39 8 49 9C50 19 42 25 32 24Z"/></g>'
    '<g fill="#14532d"><circle cx="25" cy="40" r="3.200"/><circle cx="39" cy="40" r="3.200"/></g>'
    '<g fill="#fdfbe8"><circle cx="26" cy="38.800" r="1.100"/><circle cx="40" cy="38.800" r="1.100"/></g>'
    '<path d="M20.500 35L28.500 31.800M43.500 35L35.500 31.800" fill="none" stroke="#14532d" stroke-width="2.200" stroke-linecap="round"/>'
    '<path d="M28.500 49.500Q32 45.500 35.500 49.500" fill="none" stroke="#14532d" stroke-width="2.400" stroke-linecap="round"/>'
    '<path d="M54 22c2.200 3 3.200 5 3.200 6.700a3.200 3.200 0 0 1-6.400 0c0-1.700 1-3.700 3.200-6.700z" fill="#8fd3ff" stroke="#14532d" stroke-width="1.600" stroke-linejoin="round"/>'
    '<g fill="#ff5fa2" opacity=".85"><ellipse cx="20.500" cy="46" rx="3" ry="2.100"/><ellipse cx="43.500" cy="46" rx="3" ry="2.100"/></g></svg>')


def _not_found_page() -> str:
    """A friendly 404 for people (HTML, with the mascot); API clients keep the JSON error."""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><meta name="robots" content="noindex">
<title>Page not found | SK Stat</title>
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/static/icons/icon-192.png" sizes="192x192" type="image/png">
<link rel="icon" href="/static/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/static/icons/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/legal.css?v={__version__}">
<script src="/static/theme-init.js?v={__version__}"></script>
</head><body class="legal-body">
<header class="legal-top"><a class="legal-brand" href="/"><img src="/static/logo.svg?v={__version__}" width="26" height="26" alt="">SK Stat</a>
<a class="legal-back" href="/">Open the app →</a></header>
<main class="legal-wrap not-found"><div class="nf-card">
{_MASCOT_WORRIED}
<p class="legal-kicker">Error 404</p><h1>This page did not sprout</h1>
<p>We could not find what you were looking for. The link may be old or mistyped. Nothing you entered was lost.</p>
<div class="actions nf-actions"><a class="btn" href="/">Back to SK Stat</a>
<a class="btn ghost" href="/#which-test">Which test should I use?</a><a class="btn ghost" href="/analyses">Browse all analyses</a></div>
</div></main></body></html>"""


@app.exception_handler(StarletteHTTPException)
async def not_found_handler(request: Request, exc: StarletteHTTPException):
    path = request.url.path
    if (exc.status_code == 404 and not path.startswith(("/api/", "/static/", "/feedback"))
            and "text/html" in request.headers.get("accept", "")):
        return HTMLResponse(_not_found_page(), status_code=404)
    return await http_exception_handler(request, exc)


CDN_CACHE = "public, max-age=0, s-maxage=86400, stale-while-revalidate=604800"


@app.middleware("http")
async def cdn_cache(request: Request, call_next):
    """Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, errors or anything that sets its own."""
    response = await call_next(request)
    path = request.url.path
    ctype = response.headers.get("content-type", "")
    if (request.method == "GET" and response.status_code == 200 and "cache-control" not in response.headers
            and not path.startswith(("/api/", "/static/", "/feedback"))
            and ctype.startswith(("text/html", "text/plain", "application/xml"))):
        response.headers["Cache-Control"] = CDN_CACHE
    return response


@app.get("/{key}.txt", include_in_schema=False)
def indexnow_key(key: str):
    """IndexNow key file (tells Bing, Yandex and others that we own the site); the key is public by design."""
    path = ROOT / "static" / "verify" / f"{key}.txt"
    if not re.fullmatch(r"[0-9a-f]{32}", key) or not path.is_file():
        raise HTTPException(404, "Not found")
    return Response(path.read_text(encoding="utf-8").strip(), media_type="text/plain")


@app.get("/BingSiteAuth.xml", include_in_schema=False)
def bing_verification():
    """Bing Webmaster Tools file verification (static/verify/BingSiteAuth.xml)."""
    path = ROOT / "static" / "verify" / "BingSiteAuth.xml"
    if not path.is_file():
        raise HTTPException(404, "Not found")
    return Response(path.read_text(encoding="utf-8"), media_type="application/xml")


@app.get("/google{token}.html", include_in_schema=False)
def google_verification(token: str):
    """Google Search Console file verification; the files live in static/verify/."""
    path = ROOT / "static" / "verify" / f"google{token}.html"
    if not re.fullmatch(r"[0-9a-f]{8,32}", token) or not path.is_file():
        raise HTTPException(404, "Not found")
    return Response(path.read_text(encoding="utf-8"), media_type="text/html")


@app.get("/og/{path:path}", include_in_schema=False)
def og_image_png(path: str):
    """The share-preview image of one content page (/og/analyses/rbd.png for /analyses/rbd). Only pages that exist
    are drawn, with their own title, so the address cannot be used to make images of arbitrary text."""
    if not path.endswith(".png"):
        raise HTTPException(404, "Not found")
    page = "/" + path[:-4]
    if page not in SEO.og:
        try:
            _render_for_og(page)
        except HTTPException:
            pass
    if page not in SEO.og:
        raise HTTPException(404, "Not found")
    title, kicker = SEO.og[page]
    return Response(render_og(title, kicker), media_type="image/png",
                    headers={"Cache-Control": "public, max-age=86400, s-maxage=604800"})


def _render_for_og(page: str) -> None:
    """Render a content page once so that its title is known (Pages._page records it)."""
    if page == "/faq":
        SEO.faq()
    elif page == "/analyses":
        SEO.index()
    elif page.startswith("/analyses/section/"):
        SEO.section(page.rsplit("/", 1)[-1])
    elif page.startswith("/analyses/"):
        SEO.analysis(page.rsplit("/", 1)[-1])
    else:
        CONTENT.render(page)


@app.get("/analyses", response_class=HTMLResponse, include_in_schema=False)
def analyses_index():
    return HTMLResponse(SEO.index())


@app.get("/analyses/section/{slug}", response_class=HTMLResponse, include_in_schema=False)
def analyses_section(slug: str):
    page = SEO.section(slug)
    if page is None:
        raise HTTPException(404, "No such section")
    return HTMLResponse(page)


@app.get("/analyses/{mid}", response_class=HTMLResponse, include_in_schema=False)
def analysis_page(mid: str):
    page = SEO.analysis(mid)
    if page is None:
        raise HTTPException(404, "No such analysis")
    return HTMLResponse(page)


SITE_UPDATED = "2026-12-16"           # W3C date of the latest release; bump it with every deploy that changes pages
_CONTENT_PREFIXES = ("/guides", "/compare/", "/use-cases/", "/glossary")


def _lastmod(path: str) -> str:
    """Guides, comparisons and the glossary carry their own "last updated" date; every other page the release date."""
    return CONTENT_UPDATED if path.startswith(_CONTENT_PREFIXES) else SITE_UPDATED


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap():
    """The pages a search engine should index. Analyses live behind #fragments on the home page, so they are part
    of '/' rather than separate entries. lastmod comes from fixed dates (file times are not kept on Vercel)."""
    static = ROOT / "static"
    pages = [("/", [static / "index.html"], "weekly", "1.0")]
    for path in SEO.urls():
        mid = path.rsplit("/", 1)[-1]
        srcs = [ROOT / "modules.py", ROOT / "seo_content.py"] + ([ROOT / "seo_guides.py"] if mid in GUIDE else [])
        pages.append((path, srcs, "monthly", "0.8" if path.count("/") == 2 else "0.7"))
    pages += CONTENT.entries()
    pages += [(f"/{slug}", [static / "legal" / f"{slug}.html"], "yearly", "0.3") for slug in LEGAL]
    urls = "".join(
        f"  <url><loc>{SITE_URL}{path}</loc>"
        f"<lastmod>{_lastmod(path)}</lastmod>"
        f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>\n"
        for path, srcs, freq, prio in pages)
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    return Response(xml, media_type="application/xml")


class AnalyzeRequest(BaseModel):
    fields: dict[str, str]


class UploadRequest(BaseModel):
    filename: str
    content_b64: str
    sheet: str | None = None


class FeedbackRequest(BaseModel):
    kind: str
    message: str
    name: str = ""
    email: str = ""
    module: str = ""
    consent: bool = False            # the "I agree" checkbox in the feedback form
    website: str = ""                # honeypot: people never see or fill it, simple bots do
    elapsed_ms: int | None = None    # time from opening the form to sending it; people take seconds, scripts do not


FEEDBACK_FILE = ROOT / "data" / "feedback.jsonl"
# Feedback is emailed when email is set up (see .env.example); otherwise it is saved to FEEDBACK_FILE.
# Preferred: RESEND_API_KEY, a send-only key that cannot read any mailbox. Fallback: SMTP_* (e.g. a Gmail app password).
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
FEEDBACK_TO = os.environ.get("FEEDBACK_TO", "")        # environment only; unset means feedback is saved, not emailed
FEEDBACK_FROM = os.environ.get("FEEDBACK_FROM", "SK Stat <onboarding@resend.dev>")
SMTP = {k: os.environ.get(k, "") for k in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD")}
FEEDBACK_KINDS = {"feature": "Feature request", "feedback": "Feedback", "bug": "Bug report"}
# In-memory and per instance: each serverless instance counts separately and the counts vanish on a cold start.
# Together with the honeypot field and the length checks it stops casual repeat sends. A hard, shared cap needs a
# Vercel Firewall rate-limit rule (Pro plan) or a shared store; neither is used on the current Hobby plan.
_feedback_times: dict[str, list[float]] = {}
_feedback_all: list[float] = []      # every message this instance accepted in the last hour, whoever sent it
FEEDBACK_PER_IP_HOUR = 10
FEEDBACK_PER_INSTANCE_HOUR = 60      # a ceiling on the mailbox and the email quota even when IPs rotate
FEEDBACK_MIN_MS = 2500               # faster than this from opening the form is a script, not a person


def client_ip(request: Request) -> str:
    """The visitor's IP behind Vercel's proxy: first x-forwarded-for entry, else x-real-ip, else the socket peer."""
    fwd = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    return fwd or request.headers.get("x-real-ip", "").strip() or (request.client.host if request.client else "?")


class ExportRequest(BaseModel):
    result: dict
    charts: list[dict] = []          # [{i: section index, png: base64, w, h, title}]
    inputs: list[list[str]] = []     # [[label, value]] of the form that produced the result
    module: str | None = None
    decimals: int = 4                # 2 or 3: the cells arrive as text rounded to that many decimals


@app.get("/api/modules")
def list_modules(v: str | None = None):
    # the page asks for '/api/modules?v=<version>' (and preloads it): that URL only changes with a release
    if v == __version__:
        return JSONResponse(catalog(), headers={"Cache-Control": "public, max-age=3600, s-maxage=86400"})
    return catalog()


@app.get("/api/version")
def version():
    return {"version": __version__}


@app.post("/api/upload")
def upload(req: UploadRequest):
    """Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a field."""
    try:
        return parse_upload(req.filename, req.content_b64, req.sheet)
    except ValueError as e:
        raise HTTPException(400, f"File problem: {e}")


@app.post("/api/feedback")
def feedback(req: FeedbackRequest, request: Request):
    """Store a feature request / feedback / bug report as one JSON line."""
    if req.website:                                   # bot filled the hidden field: accept silently, store nothing
        return {"ok": True}
    if req.elapsed_ms is not None and 0 <= req.elapsed_ms < FEEDBACK_MIN_MS:    # sent too fast: same
        return {"ok": True}
    if not req.consent:
        raise HTTPException(400, "Please tick the consent box to send feedback.")
    kind = req.kind if req.kind in FEEDBACK_KINDS else "feedback"
    message = req.message.strip()
    if len(message) < 5:
        raise HTTPException(400, "Please write a little more (at least 5 characters).")
    if len(message) > 5000 or len(req.name) > 80 or len(req.email) > 120 or len(req.module) > 120:
        raise HTTPException(400, "That message is too long (5,000 characters at most).")
    email = req.email.strip()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(400, "That email address does not look right — leave it empty if you prefer.")
    ip = client_ip(request)
    now = time.time()
    recent = [t for t in _feedback_times.get(ip, []) if now - t < 3600]
    _feedback_all[:] = [t for t in _feedback_all if now - t < 3600]
    if len(recent) >= FEEDBACK_PER_IP_HOUR or len(_feedback_all) >= FEEDBACK_PER_INSTANCE_HOUR:
        raise HTTPException(429, "Thanks — you have sent a lot of messages in the last hour. Please try again later.")
    _feedback_times[ip] = recent + [now]
    _feedback_all.append(now)
    for key in [k for k, ts in _feedback_times.items() if not ts or now - ts[-1] >= 3600]:
        del _feedback_times[key]                      # keep the per-IP table from growing without bound
    entry = {"time": datetime.now(UTC).isoformat(timespec="seconds"), "kind": kind, "message": message,
             "name": req.name.strip(), "email": email, "module": req.module.strip(), "version": __version__,
             "consent": True, "policy": LEGAL_UPDATED}
    if email_configured():
        try:
            send_feedback_email(entry)
        except (OSError, smtplib.SMTPException) as e:
            log.error(f"feedback email failed: {e}")
            raise HTTPException(502, "Sorry — your message could not be sent just now. Please try again in a few minutes.")
    else:
        try:
            FEEDBACK_FILE.parent.mkdir(exist_ok=True)
            with FEEDBACK_FILE.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:                                # read-only hosting with no email set up
            raise HTTPException(503, "Feedback is not set up on this site yet. Please try again later.")
    log.info(f"feedback {'emailed' if email_configured() else 'saved'}: {FEEDBACK_KINDS[kind]} ({len(message)} chars)")
    return {"ok": True}


def email_configured() -> bool:
    sender = bool(RESEND_API_KEY) or all(SMTP[k] for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD"))
    return bool(FEEDBACK_TO) and sender


def send_feedback_email(entry: dict) -> None:
    """Email one feedback entry to FEEDBACK_TO; replying goes straight to the sender when they gave an address."""
    who = entry["name"] or "Someone"
    subject = f"[SK Stat] {FEEDBACK_KINDS[entry['kind']]} from {who}"
    body = (f"{entry['message']}\n\n---\n"
            f"Type: {FEEDBACK_KINDS[entry['kind']]}\nName: {entry['name'] or '-'}\nEmail: {entry['email'] or '-'}\n"
            f"Analysis: {entry['module'] or '-'}\nVersion: {entry['version']}\n"
            f"Consent: yes (privacy policy of {entry['policy']})\nReceived (UTC): {entry['time']}\n")
    if RESEND_API_KEY:
        payload = {"from": FEEDBACK_FROM, "to": [FEEDBACK_TO], "subject": subject, "text": body}
        if entry["email"]:
            payload["reply_to"] = entry["email"]
        req = urllib.request.Request("https://api.resend.com/emails", data=json.dumps(payload).encode("utf-8"),
                                     headers={"Authorization": f"Bearer {RESEND_API_KEY}",
                                              "Content-Type": "application/json", "User-Agent": "sk-stat"},
                                     method="POST")
        with urllib.request.urlopen(req, timeout=15) as r:      # HTTPError (4xx/5xx) is an OSError
            r.read()
        return
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"SK Stat <{SMTP['SMTP_USER']}>"
    msg["To"] = FEEDBACK_TO
    if entry["email"]:
        msg["Reply-To"] = entry["email"]
    msg.set_content(body)
    port = int(SMTP["SMTP_PORT"] or 465)
    if port == 465:
        with smtplib.SMTP_SSL(SMTP["SMTP_HOST"], port, context=ssl.create_default_context(), timeout=15) as s:
            s.login(SMTP["SMTP_USER"], SMTP["SMTP_PASSWORD"])
            s.send_message(msg)
    else:
        with smtplib.SMTP(SMTP["SMTP_HOST"], port, timeout=15) as s:
            s.starttls(context=ssl.create_default_context())
            s.login(SMTP["SMTP_USER"], SMTP["SMTP_PASSWORD"])
            s.send_message(msg)


@app.get("/feedback", response_class=HTMLResponse, include_in_schema=False)
def feedback_inbox(request: Request):
    """Read submitted feedback. Only from the computer running SK Stat, so users cannot read each other's messages."""
    if not request.client or request.client.host not in ("127.0.0.1", "::1", "localhost", "testclient"):
        raise HTTPException(403, "Feedback can only be read on the computer that runs SK Stat.")
    items = []
    if FEEDBACK_FILE.exists():
        for line in FEEDBACK_FILE.read_text(encoding="utf-8").splitlines():
            try:
                items.append(json.loads(line))
            except ValueError:
                continue
    rows = "".join(
        f"<tr><td>{html.escape(i.get('time', ''))}</td><td><b>{html.escape(FEEDBACK_KINDS.get(i.get('kind'), i.get('kind', '')))}</b></td>"
        f"<td style='white-space:pre-wrap'>{html.escape(i.get('message', ''))}</td><td>{html.escape(i.get('name', ''))}"
        f"<br><small>{html.escape(i.get('email', ''))}</small></td><td>{html.escape(i.get('module', ''))}</td></tr>"
        for i in reversed(items))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Feedback — SK Stat</title><link rel="icon" href="/static/logo.svg"><style>
body{{font:14px/1.5 system-ui,Segoe UI,sans-serif;margin:24px;color:#1b2a20;background:#f5f4ee}} h1{{color:#2e6b3f;margin:0 0 4px}}
p{{color:#56665a}} table{{border-collapse:collapse;width:100%;background:#fff}} th{{background:#2e6b3f;color:#fff;text-align:left}}
th,td{{border:1px solid #dddcd0;padding:8px;vertical-align:top}} tr:nth-child(even) td{{background:#f3f6ef}}</style></head>
<body><h1>Feedback inbox</h1><p>{len(items)} message(s), newest first · stored in app/data/feedback.jsonl</p>
<table><thead><tr><th>Received (UTC)</th><th>Type</th><th>Message</th><th>From</th><th>Analysis</th></tr></thead>
<tbody>{rows or '<tr><td colspan="5">No feedback yet.</td></tr>'}</tbody></table></body></html>"""


@app.post("/api/export/xlsx")
def export(req: ExportRequest):
    if len(req.charts) > 60 or sum(len(c.get("png", "")) for c in req.charts) > 40_000_000:
        raise HTTPException(400, "Too many or too large chart images for one workbook.")
    data = export_xlsx(req.result, req.charts, req.inputs, req.module, req.decimals)
    name = "".join(ch if ch.isalnum() else "_" for ch in req.result.get("title", "results"))[:60].strip("_") or "results"
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{name}.xlsx"'})


@app.post("/api/export/docx")
def export_word(req: ExportRequest):
    if len(req.charts) > 60 or sum(len(c.get("png", "")) for c in req.charts) > 40_000_000:
        raise HTTPException(400, "Too many or too large chart images for one document.")
    data = export_docx(req.result, req.charts, req.inputs, req.module)
    name = "".join(ch if ch.isalnum() else "_" for ch in req.result.get("title", "results"))[:60].strip("_") or "results"
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="{name}.docx"'})


class SheetRequest(BaseModel):
    data: str = ""


XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@app.get("/api/template")
def template(blank: bool = False):
    """The standard data sheet with a worked example (or headings only) and the filling rules."""
    name = "SK_Stat_blank_template.xlsx" if blank else "SK_Stat_data_template.xlsx"
    return Response(data_sheet_xlsx(blank=blank), media_type=XLSX,
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})


@app.get("/api/template/info")
def template_info():
    """What the template page shows: the example sheet, the filling rules and the columns each design needs."""
    cols, rows = TEMPLATE_EXAMPLE
    return {"columns": cols, "rows": rows, "rules": TEMPLATE_RULES, "designs": TEMPLATE_DESIGNS,
            "blank": TEMPLATE_BLANK, "table_layout": table_layout_example()}


@app.post("/api/template")
def filled_sheet(req: SheetRequest):
    """A converted standard sheet (tab-separated, heading first) as a workbook ready to upload again."""
    lines = [l.split("\t") for l in req.data.splitlines() if l.strip()]
    if len(lines) < 2 or len(req.data) > 5_000_000:
        raise HTTPException(400, "No data sheet to export.")
    return Response(data_sheet_xlsx(lines[0], lines[1:]), media_type=XLSX,
                    headers={"Content-Disposition": 'attachment; filename="SK_Stat_data_sheet.xlsx"'})


def _run(module_id: str, req: AnalyzeRequest):
    """The Result of an analysis, or the JSON response that explains why there is none."""
    mod = BY_ID.get(module_id)
    if not mod:
        raise HTTPException(404, f"Unknown module {module_id}")
    CELL_OFFSET.set((0, 0))                    # cell names in messages count from the top-left of this request's data
    req.fields = {k: normalise_grid(v) for k, v in req.fields.items()}   # decimal commas, ';' and empty columns
    for value in req.fields.values():
        try:
            check_text_size(value)
        except ValueError as e:
            raise HTTPException(400, f"Input problem: {e}")
    try:
        return mod["run"](req.fields)
    except (ValueError, IndexError, KeyError, ZeroDivisionError, np.linalg.LinAlgError) as e:
        # the "Input problem:" tag marks a data problem for API callers; the page shows only the explanation
        msg, action = explain_error_action(mod, req.fields, e)
        body = {"detail": f"Input problem: {msg}"}
        if action:
            body["action"] = action
        return JSONResponse(body, status_code=400)
    except Exception:
        # unexpected: log the details with a reference, show the visitor only the reference
        request_id = uuid.uuid4().hex[:8]
        log.error(f"analysis failed [{request_id}] module={module_id}\n{traceback.format_exc()}")
        msg = ("Something went wrong on our side while running this analysis. Please try again; if it keeps "
               f"happening, send feedback and quote reference {request_id}.")
        return JSONResponse({"detail": msg, "request_id": request_id}, status_code=500)


@app.post("/api/analyze/{module_id}")
def analyze(module_id: str, req: AnalyzeRequest):
    res = _run(module_id, req)
    if isinstance(res, JSONResponse):
        return res
    out = res.to_dict()
    if card := writeup.summary(res):
        out["summary"] = card
    return out


@app.post("/api/writeup/{module_id}")
def writeup_text(module_id: str, req: AnalyzeRequest):
    """Draft thesis text (results, methods, references) for a design analysis, from the same inputs as the analysis."""
    res = _run(module_id, req)            # the unrounded p decides the wording
    if isinstance(res, JSONResponse):     # the analysis itself failed: same message as /api/analyze
        return res
    try:
        return writeup.build(res)
    except ValueError as e:
        return JSONResponse({"detail": f"Input problem: {e}"}, status_code=400)


# ---- stylesheets: one minified file per kind of page instead of two or three render-blocking requests
CSS_BUNDLES = {"app": ["app.css"], "legal": ["app.css", "legal/legal.css"],
               "page": ["app.css", "legal/legal.css", "seo/seo.css"]}


def minify_css(css: str) -> str:
    """Conservative: drop comments, collapse whitespace, trim around braces and semicolons. Never touches ':' or ','
    (selectors like 'a :hover' and media queries keep their meaning)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


@lru_cache(maxsize=len(CSS_BUNDLES))
def css_bundle(name: str) -> str:
    return minify_css("\n".join((ROOT / "static" / f).read_text(encoding="utf-8") for f in CSS_BUNDLES[name]))


@app.get("/assets/{name}.css", include_in_schema=False)
def stylesheet(name: str, v: str | None = None):
    if name not in CSS_BUNDLES:
        raise HTTPException(404, "Not found")
    cache = "public, max-age=31536000, immutable" if v == __version__ else "public, max-age=3600"
    return Response(css_bundle(name), media_type="text/css; charset=utf-8", headers={"Cache-Control": cache})


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    # browsers ask for /favicon.ico regardless of the <link> tags
    return FileResponse(ROOT / "static" / "icons" / "favicon.ico", media_type="image/x-icon")


@app.get("/", response_class=HTMLResponse)
def index():
    # stamp asset URLs with the version so browsers never run a stale app.js after an update
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    gsv = f'<meta name="google-site-verification" content="{html_escape(GOOGLE_SITE_VERIFICATION)}">' \
        if GOOGLE_SITE_VERIFICATION else ""
    return (html.replace("{{home}}", _home_markup()).replace("{{footer}}", site_footer(__version__, share_url=SITE_URL + "/")).replace("{{v}}", __version__).replace("{{site}}", SITE_URL)
            .replace("{{gsv}}", gsv))


@lru_cache(maxsize=1)
def _home_markup() -> str:
    return home_html()


# ---- legal pages: one shell, one body file per page in static/legal/
LEGAL = {"terms": "Terms of Use", "privacy": "Privacy Policy", "disclaimer": "Disclaimer", "licenses": "Open-source licenses"}
LEGAL_DESC = {
    "terms": "Terms of Use for SK Stat, the free statistics app for agricultural research: fair use, no warranty, your "
             "responsibility for results and changes to the terms.",
    "privacy": "SK Stat's privacy policy: data analysed in memory and never stored, no account, no cookies, anonymous visit "
               "counts. What the feedback form keeps, and why.",
    "disclaimer": "SK Stat is a free, personal, non-commercial project. Results are provided as is: check important ones "
                  "independently before publishing them in a thesis or paper.",
    "licenses": "Open-source software behind SK Stat (FastAPI, NumPy, SciPy, Starlette, Uvicorn, fonts and more), with "
                "each project's licence and what it is used for.",
}
LEGAL_UPDATED = "21 December 2026"
CONTACT_EMAIL = "shubhankar.kaushik2003@gmail.com"


def _legal_page(slug: str) -> str:
    folder = ROOT / "static" / "legal"
    nav = "".join(f'<a href="/{s}"{" aria-current=\"page\"" if s == slug else ""}>{t}</a>' for s, t in LEGAL.items())
    page = (folder / "shell.html").read_text(encoding="utf-8")
    for key, value in {"{{body}}": (folder / f"{slug}.html").read_text(encoding="utf-8"), "{{title}}": LEGAL[slug], "{{description}}": html_escape(LEGAL_DESC[slug]),
                       "{{nav}}": nav, "{{footer}}": site_footer(__version__, "legal-foot", SITE_URL + "/"), "{{updated}}": LEGAL_UPDATED, "{{email}}": CONTACT_EMAIL,
                       "{{year}}": str(datetime.now().year), "{{v}}": __version__,
                       "{{canonical}}": f"{SITE_URL}/{slug}", "{{site}}": SITE_URL}.items():
        page = page.replace(key, value)
    return page


for _slug in LEGAL:
    app.add_api_route(f"/{_slug}", (lambda s: lambda: HTMLResponse(_legal_page(s)))(_slug), methods=["GET"],
                      include_in_schema=False)


def _run_for_agents(module_id: str, fields: dict[str, str]) -> tuple[int, dict]:
    """The MCP server's run_analysis: the same path and messages as POST /api/analyze."""
    try:
        res = analyze(module_id, AnalyzeRequest(fields=fields))
    except HTTPException as e:
        return e.status_code, {"detail": e.detail}
    if isinstance(res, JSONResponse):
        return res.status_code, json.loads(res.body)
    return 200, res


# ---- AI agents: Link headers, markdown pages, API / AI catalogues, agent skill, MCP server (agent_discovery.py)
AGENTS = agent_discovery.install(app, site=SITE_URL, version=__version__, catalog=catalog, run=_run_for_agents,
                                 home_markdown=lambda: SEO.llms(extra=CONTENT.llms_lines()))

if os.environ.get("VERCEL") != "1":
    # Vercel serves /_vercel/insights/script.js itself (Web Analytics); off Vercel the pages get an empty stand-in, so
    # local runs and tests have no 404 in the console and send nothing anywhere
    @app.get("/_vercel/insights/script.js", include_in_schema=False)
    def _analytics_stub():
        return Response("", media_type="application/javascript", headers={"Cache-Control": "no-store"})


@app.get("/static/legal/{name}.html", include_in_schema=False)
def legal_fragment(name: str):
    """The legal page bodies are fragments the shell fills in ({{email}}, {{updated}}): only /terms, /privacy ...
    are pages."""
    raise HTTPException(404)


app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class HeadAsGet:
    """Answer HEAD for every GET route: run it as GET (same status and headers) and send no body."""

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "HEAD":
            return await self.inner(scope, receive, send)

        async def no_body(message):
            if message["type"] == "http.response.body":
                message = {"type": "http.response.body", "body": b"", "more_body": message.get("more_body", False)}
            await send(message)

        await self.inner({**scope, "method": "GET"}, receive, no_body)


app.add_middleware(HeadAsGet)      # added last, so it is the outermost layer

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
