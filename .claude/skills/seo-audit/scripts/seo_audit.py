"""SEO crawl audit for SK Stat (or any site with a sitemap).

    python seo_audit.py --local                       # in-process, against app/ (no server, no network)
    python seo_audit.py --url https://sk-stat.vercel.app
    options: --out report.md  --json report.json  --max-pages 500

Reads robots.txt and sitemap.xml, fetches every listed page plus the home page, checks each page's
indexability, title, description, canonical, headings, social tags, structured data, images and links,
then checks the site as a whole (duplicates, broken internal links, orphans, click depth, 404s, redirects).
Writes a markdown report; exit code 1 when any error-level finding exists.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict, deque
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse
from xml.etree import ElementTree

UA = "Mozilla/5.0 (compatible; seo-audit/1.0)"
TITLE_MAX, DESC_MIN, DESC_MAX, THIN_WORDS = 60, 70, 160, 250
SEVERITY = {"error": 3, "warn": 2, "info": 1}


# ------------------------------------------------------------------ fetching
@dataclass
class Resp:
    status: int
    headers: dict[str, str]
    body: bytes
    ms: float

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", "replace")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class HttpFetcher:
    def __init__(self, base: str):
        self.base = base.rstrip("/")
        self.opener = urllib.request.build_opener(_NoRedirect)
        self.live = True

    def get(self, url: str, headers: dict | None = None) -> Resp:
        url = url if url.startswith("http") else self.base + url
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.8", **(headers or {})})
        t0 = time.perf_counter()
        try:
            with self.opener.open(req, timeout=30) as r:
                body = r.read()
                return Resp(r.status, {k.lower(): v for k, v in r.headers.items()}, body, (time.perf_counter() - t0) * 1000)
        except urllib.error.HTTPError as e:
            return Resp(e.code, {k.lower(): v for k, v in e.headers.items()}, e.read() or b"", (time.perf_counter() - t0) * 1000)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            return Resp(0, {"x-error": str(e)}, b"", (time.perf_counter() - t0) * 1000)


class LocalFetcher:
    """Runs app/server.py in-process with FastAPI's TestClient."""

    def __init__(self, app_dir: Path):
        sys.path.insert(0, str(app_dir))
        import warnings
        warnings.filterwarnings("ignore")
        from fastapi.testclient import TestClient
        import server
        self.client = TestClient(server.app)
        self.base = server.SITE_URL.rstrip("/")     # canonical URLs point here; requests go in-process
        self.live = False

    def get(self, url: str, headers: dict | None = None) -> Resp:
        p = urlparse(url)
        path = (p.path or "/") + (f"?{p.query}" if p.query else "")
        t0 = time.perf_counter()
        r = self.client.get(path, headers={"Accept": "text/html,*/*;q=0.8", **(headers or {})}, follow_redirects=False)
        return Resp(r.status_code, {k.lower(): v for k, v in r.headers.items()}, r.content, (time.perf_counter() - t0) * 1000)


# ------------------------------------------------------------------ parsing
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = None
        self._in_title = False
        self.metas: list[dict] = []
        self.links: list[dict] = []          # <link>
        self.anchors: list[dict] = []        # <a>
        self.images: list[dict] = []
        self.headings: list[tuple[int, str]] = []
        self._heading: list | None = None
        self.ld: list[str] = []
        self._ld: list[str] | None = None
        self._anchor: dict | None = None
        self.text: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
            self.title = ""
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag == "a":
            self._anchor = {**a, "text": ""}
            self.anchors.append(self._anchor)
        elif tag == "img":
            self.images.append(a)
            if self._anchor is not None and a.get("alt"):
                self._anchor["text"] += a["alt"]
        elif re.fullmatch(r"h[1-6]", tag):
            self._heading = [int(tag[1]), ""]
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._ld = []
        if tag in ("script", "style", "svg", "template"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "a":
            self._anchor = None
        elif re.fullmatch(r"h[1-6]", tag) and self._heading:
            self.headings.append((self._heading[0], re.sub(r"\s+", " ", self._heading[1]).strip()))
            self._heading = None
        elif tag == "script" and self._ld is not None:
            self.ld.append("".join(self._ld))
            self._ld = None
        if tag in ("script", "style", "svg", "template") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._ld is not None:
            self._ld.append(data)
        if self._skip:
            return
        if self._heading is not None:
            self._heading[1] += data
        if self._anchor is not None:
            self._anchor["text"] += data
        self.text.append(data)

    def meta(self, name: str) -> list[str]:
        name = name.lower()
        return [m.get("content", "") for m in self.metas
                if (m.get("name") or m.get("property") or "").lower() == name]

    def link_rel(self, rel: str) -> list[str]:
        return [lk.get("href", "") for lk in self.links if rel in (lk.get("rel") or "").lower().split()]

    @property
    def words(self) -> int:
        return len(re.findall(r"\w+", " ".join(self.text)))


# ------------------------------------------------------------------ audit
@dataclass
class Finding:
    severity: str
    check: str
    url: str
    detail: str


@dataclass
class Audit:
    fetch: object
    max_pages: int
    findings: list[Finding] = field(default_factory=list)
    pages: dict[str, Page] = field(default_factory=dict)
    resp: dict[str, Resp] = field(default_factory=dict)
    passed: int = 0
    checked: int = 0

    def flag(self, severity, check, url, detail):
        self.findings.append(Finding(severity, check, url, detail))

    def ok(self, cond: bool, severity, check, url, detail) -> bool:
        self.checked += 1
        if cond:
            self.passed += 1
        else:
            self.flag(severity, check, url, detail)
        return cond

    @property
    def base(self) -> str:
        return self.fetch.base

    def norm(self, url: str) -> str:
        p = urlparse(url)
        return urlunparse((p.scheme, p.netloc.lower(), p.path or "/", "", "", ""))

    # ---- site files
    def site_files(self) -> list[str]:
        r = self.fetch.get("/robots.txt")
        robots = r.text if r.status == 200 else ""
        self.ok(r.status == 200, "error", "robots.txt", "/robots.txt", f"HTTP {r.status}")
        groups = re.split(r"(?im)^(?=user-agent:)", robots)
        star = next((g for g in groups if re.search(r"(?im)^user-agent:\s*\*\s*$", g)), "")
        self.ok(not re.search(r"(?im)^disallow:\s*/\s*$", star), "error", "robots.txt", "/robots.txt",
                "User-agent: * is disallowed from the whole site")
        maps = re.findall(r"(?im)^sitemap:\s*(\S+)", robots)
        self.ok(bool(maps), "warn", "robots.txt", "/robots.txt", "no Sitemap: line")
        urls: list[str] = []
        for sm in maps or [self.base + "/sitemap.xml"]:
            urls += self.read_sitemap(sm)
        self.ok(bool(urls), "error", "sitemap", "/sitemap.xml", "sitemap is empty or unreadable")
        host = urlparse(self.base).netloc
        off = [u for u in urls if urlparse(u).netloc != host or not u.startswith("https://")]
        self.ok(not off, "warn", "sitemap", "/sitemap.xml",
                f"{len(off)} URL(s) not on https://{host}: {off[:3]}")
        dup = len(urls) - len(set(urls))
        self.ok(dup == 0, "warn", "sitemap", "/sitemap.xml", f"{dup} duplicate URL(s)")
        for path, sev in (("/favicon.ico", "warn"), ("/llms.txt", "info"), ("/static/site.webmanifest", "info")):
            r = self.fetch.get(path)
            self.ok(r.status == 200, sev, "site files", path, f"HTTP {r.status}")
        return list(dict.fromkeys(urls))

    def read_sitemap(self, url: str, depth: int = 0) -> list[str]:
        r = self.fetch.get(url)
        if r.status != 200 or depth > 2:
            self.flag("error", "sitemap", url, f"HTTP {r.status}")
            return []
        try:
            root = ElementTree.fromstring(r.body)
        except ElementTree.ParseError as e:
            self.flag("error", "sitemap", url, f"XML does not parse: {e}")
            return []
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        if root.tag.endswith("sitemapindex"):
            out = []
            for loc in root.findall("s:sitemap/s:loc", ns):
                out += self.read_sitemap(loc.text.strip(), depth + 1)
            return out
        bad_lastmod = [u.findtext("s:loc", "", ns) for u in root.findall("s:url", ns)
                       if u.findtext("s:lastmod", None, ns) and
                       not re.fullmatch(r"\d{4}-\d{2}-\d{2}(T[\d:.]+([+-]\d{2}:\d{2}|Z))?", u.findtext("s:lastmod", "", ns))]
        self.ok(not bad_lastmod, "warn", "sitemap", url, f"bad <lastmod> on {bad_lastmod[:3]}")
        return [loc.text.strip() for loc in root.findall("s:url/s:loc", ns) if loc.text]

    # ---- one page
    def page(self, url: str, in_sitemap: bool):
        r = self.fetch.get(url)
        self.resp[url] = r
        if not self.ok(r.status == 200, "error", "status", url, f"HTTP {r.status}"
                       + (f" -> {r.headers.get('location')}" if r.headers.get("location") else "")):
            return
        if self.fetch.live:
            self.ok(r.ms < 800, "warn", "speed", url, f"server answered in {r.ms:.0f} ms (aim < 800 ms)")
        kb = len(r.body) / 1024
        self.ok(kb < 300, "warn", "page size", url, f"HTML is {kb:.0f} KB")
        p = Page()
        p.feed(r.text)
        self.pages[url] = p
        title = re.sub(r"\s+", " ", p.title or "").strip()
        desc = (p.meta("description") or [""])[0].strip()
        if self.ok(bool(title), "error", "title", url, "missing <title>"):
            self.ok(len(title) <= TITLE_MAX, "warn", "title", url, f"{len(title)} chars (> {TITLE_MAX}, may be cut): {title}")
            self.ok(len(title) >= 15, "warn", "title", url, f"very short title: {title}")
        if self.ok(bool(desc), "error", "meta description", url, "missing meta description"):
            self.ok(DESC_MIN <= len(desc) <= DESC_MAX, "warn", "meta description", url,
                    f"{len(desc)} chars (aim {DESC_MIN}-{DESC_MAX})")
        robots = " ".join(p.meta("robots") + p.meta("googlebot") + [r.headers.get("x-robots-tag", "")]).lower()
        self.ok(not (in_sitemap and "noindex" in robots), "error", "indexability", url, "in the sitemap but noindex")
        canon = p.link_rel("canonical")
        if self.ok(len(canon) == 1, "error", "canonical", url, f"{len(canon)} canonical links"):
            c = canon[0]
            self.ok(c.startswith("http"), "warn", "canonical", url, f"relative canonical {c}")
            self.ok(self.norm(urljoin(url, c)) == self.norm(url), "error" if in_sitemap else "warn", "canonical", url,
                    f"canonical points elsewhere: {c}")
        self.ok(bool(p.lang), "warn", "html lang", url, "<html> has no lang")
        self.ok(any(m.get("name") == "viewport" for m in p.metas), "error", "mobile", url, "no viewport meta")
        h1 = [h for lv, h in p.headings if lv == 1]
        self.ok(len(h1) == 1, "warn", "headings", url, f"{len(h1)} <h1> elements {h1[:3]}")
        levels = [lv for lv, _ in p.headings]
        skips = [f"h{a}->h{b}" for a, b in zip(levels, levels[1:]) if b > a + 1]
        self.ok(not skips, "info", "headings", url, f"heading levels skip: {sorted(set(skips))}")
        for tag in ("og:title", "og:description", "og:image", "og:url", "twitter:card"):
            self.ok(bool(p.meta(tag)), "warn", "social tags", url, f"missing {tag}")
        if p.meta("og:url") and canon:
            self.ok(self.norm(p.meta("og:url")[0]) == self.norm(urljoin(url, canon[0])), "warn", "social tags", url,
                    "og:url differs from canonical")
        self.ok(p.words >= THIN_WORDS, "warn", "content", url, f"thin page: {p.words} words")
        self.structured_data(url, p)
        no_alt = [i.get("src", "")[:60] for i in p.images if "alt" not in i]
        self.ok(not no_alt, "warn", "images", url, f"{len(no_alt)} <img> without alt: {no_alt[:3]}")
        no_size = [i.get("src", "")[:60] for i in p.images if not (i.get("width") and i.get("height"))]
        self.ok(not no_size, "info", "images", url, f"{len(no_size)} <img> without width/height (layout shift)")
        empty = [a.get("href") for a in p.anchors if a.get("href") and not a["text"].strip() and not a.get("aria-label")]
        self.ok(not empty, "warn", "links", url, f"{len(empty)} link(s) with no text: {empty[:3]}")
        insecure = [a["href"] for a in p.anchors if a.get("href", "").startswith("http://")]
        self.ok(not insecure, "info", "links", url, f"http:// links: {insecure[:3]}")

    def structured_data(self, url: str, p: Page):
        for raw in p.ld:
            try:
                data = json.loads(raw)
            except ValueError as e:
                self.flag("error", "structured data", url, f"JSON-LD does not parse: {e}")
                self.checked += 1
                continue
            items = data.get("@graph", [data]) if isinstance(data, dict) else data
            for it in items if isinstance(items, list) else [items]:
                if not isinstance(it, dict):
                    continue
                t = it.get("@type")
                types = t if isinstance(t, list) else [t]
                self.ok(bool(t), "error", "structured data", url, "JSON-LD item without @type")
                if "FAQPage" in types:
                    qs = it.get("mainEntity") or []
                    good = qs and all(q.get("@type") == "Question" and q.get("name") and
                                      (q.get("acceptedAnswer") or {}).get("text") for q in qs)
                    self.ok(bool(good), "error", "structured data", url, "FAQPage needs Question items with name + acceptedAnswer.text")
                if "BreadcrumbList" in types:
                    li = it.get("itemListElement") or []
                    pos = [x.get("position") for x in li]
                    self.ok(pos == list(range(1, len(li) + 1)) and all(x.get("name") for x in li), "error",
                            "structured data", url, "BreadcrumbList positions must run 1..n, each with a name")
                    self.ok(all(x.get("item") for x in li[:-1]), "warn", "structured data", url,
                            "BreadcrumbList items before the last need an 'item' URL")
                if {"SoftwareApplication", "WebApplication"} & set(types):
                    self.ok(bool(it.get("name")), "error", "structured data", url, f"{t} without name")
                    self.ok(bool(it.get("offers") or it.get("aggregateRating") or it.get("review")), "warn",
                            "structured data", url, f"{t}: Google's rich result needs offers, aggregateRating or review")
                    self.ok(bool(it.get("applicationCategory")), "info", "structured data", url, f"{t} without applicationCategory")
                if {"Article", "BlogPosting", "TechArticle", "NewsArticle"} & set(types):
                    self.ok(bool(it.get("headline")), "error", "structured data", url, f"{t} without headline")
                    self.ok(bool(it.get("datePublished") or it.get("dateModified")), "warn", "structured data", url,
                            f"{t} without datePublished/dateModified")
                if "Organization" in types:
                    self.ok(bool(it.get("name") and it.get("url")), "warn", "structured data", url, "Organization needs name and url")

    # ---- whole site
    def site(self, home: str, sitemap: list[str]):
        # duplicates
        for what, getter in (("title", lambda p: re.sub(r"\s+", " ", p.title or "").strip()),
                             ("meta description", lambda p: (p.meta("description") or [""])[0].strip())):
            seen = defaultdict(list)
            for u, p in self.pages.items():
                v = getter(p)
                if v:
                    seen[v].append(u)
            for _v, us in seen.items():
                self.ok(len(us) == 1, "warn", f"duplicate {what}", us[0], f"same {what} on {len(us)} pages: {us[:4]}")
        bodies = defaultdict(list)
        for u, p in self.pages.items():
            bodies[hashlib.sha1(" ".join(" ".join(p.text).split()).encode()).hexdigest()].append(u)
        for us in bodies.values():
            self.ok(len(us) == 1, "warn", "duplicate content", us[0], f"identical text on {us[:4]}")
        # internal link graph
        host = urlparse(self.base).netloc
        graph: dict[str, set[str]] = {}
        targets: dict[str, set[str]] = defaultdict(set)
        for u, p in self.pages.items():
            outs = set()
            for a in p.anchors:
                h = a.get("href", "")
                if not h or h.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
                    continue
                full = urljoin(u, h)
                pu = urlparse(full)
                if pu.netloc == host and (a.get("rel") or "").find("nofollow") < 0:
                    n = self.norm(full)
                    outs.add(n)
                    targets[n].add(u)
                elif pu.netloc == host:
                    self.flag("info", "links", u, f"nofollow on an internal link: {h}")
            graph[self.norm(u)] = outs
        known = {self.norm(u): r.status for u, r in self.resp.items()}
        todo = [t for t in targets if t not in known and not urlparse(t).path.startswith("/static/")]
        with cf.ThreadPoolExecutor(8 if self.fetch.live else 1) as ex:
            for t, r in zip(todo, ex.map(lambda t: self.fetch.get(t), todo)):
                known[t] = r.status
                if r.status in (301, 302, 307, 308):
                    self.flag("info", "links", t, f"internal link redirects ({r.status}) -> {r.headers.get('location')}; "
                              f"linked from {sorted(targets[t])[:2]}")
        broken = {t: s for t, s in known.items() if t in targets and (s >= 400 or s == 0)}
        for t, s in broken.items():
            self.flag("error", "broken link", t, f"HTTP {s}; linked from {sorted(targets[t])[:3]}")
        self.checked += 1
        self.passed += not broken
        # orphans and click depth from home
        hn = self.norm(home)
        depth = {hn: 0}
        q = deque([hn])
        while q:
            cur = q.popleft()
            for nx in graph.get(cur, ()):
                if nx not in depth and nx in graph:
                    depth[nx] = depth[cur] + 1
                    q.append(nx)
        for u in sitemap:
            n = self.norm(u)
            if n == hn:
                continue
            self.ok(bool(targets.get(n)), "warn", "orphan page", u, "no internal links point here")
            if n in graph:
                self.ok(depth.get(n, 99) <= 3, "info", "click depth", u,
                        f"{depth[n]} clicks from home" if n in depth else "not reachable from the home page by links")
        # not-found and redirects
        r = self.fetch.get("/this-page-should-not-exist-seo-audit")
        self.ok(r.status == 404, "error", "404 handling", "/this-page-should-not-exist-seo-audit",
                f"missing page answers HTTP {r.status} (soft 404)")
        if self.fetch.live:
            p = urlparse(self.base)
            r = self.fetch.get(f"http://{p.netloc}/")
            self.ok(r.status in (301, 308) and r.headers.get("location", "").startswith("https://"), "error",
                    "https", f"http://{p.netloc}/", f"HTTP {r.status} -> {r.headers.get('location')}")
            r = self.fetch.get(self.base + "/")
            self.ok("strict-transport-security" in r.headers, "warn", "https", self.base + "/", "no HSTS header")
        # trailing-slash twins must not be indexable duplicates
        sample = next((u for u in sitemap if urlparse(u).path not in ("", "/")), None)
        if sample:
            twin = sample.rstrip("/") + "/"
            r = self.fetch.get(twin)
            if r.status == 200:
                tp = Page()
                tp.feed(r.text)
                c = tp.link_rel("canonical")
                self.ok(bool(c) and self.norm(c[0]) == self.norm(sample), "warn", "duplicate URL", twin,
                        "trailing-slash twin answers 200 without a canonical to the clean URL")
            else:
                self.ok(r.status in (301, 308, 404), "info", "duplicate URL", twin, f"HTTP {r.status}")

    def run(self) -> None:
        sitemap = self.site_files()[: self.max_pages]
        home = self.base + "/"
        urls = list(dict.fromkeys([home] + sitemap))
        in_map = {self.norm(u) for u in sitemap}
        with cf.ThreadPoolExecutor(8 if self.fetch.live else 1) as ex:
            list(ex.map(lambda u: self.page(u, self.norm(u) in in_map), urls))
        self.site(home, sitemap)

    # ---- report
    def report(self) -> str:
        score = round(100 * self.passed / max(self.checked, 1))
        by_sev = defaultdict(list)
        for f in self.findings:
            by_sev[f.severity].append(f)
        mode = "live" if self.fetch.live else "local (in-process)"
        out = [f"# SEO audit: {self.base} ({mode})", "",
               f"- Pages crawled: **{len(self.pages)}**", f"- Checks: **{self.checked}**, passed **{self.passed}** "
               f"(**{score}%**)",
               f"- Findings: {len(by_sev['error'])} errors, {len(by_sev['warn'])} warnings, {len(by_sev['info'])} notes", ""]
        if self.pages:
            words = sorted(p.words for p in self.pages.values())
            ms = sorted(r.ms for r in self.resp.values() if r.status == 200)
            out += [f"- Words per page: median {words[len(words) // 2]}, min {words[0]}",
                    f"- Response time: median {ms[len(ms) // 2]:.0f} ms, slowest {ms[-1]:.0f} ms" if ms else "", ""]
        for sev, label in (("error", "Errors"), ("warn", "Warnings"), ("info", "Notes")):
            items = by_sev[sev]
            if not items:
                continue
            out.append(f"## {label} ({len(items)})\n")
            groups = defaultdict(list)
            for f in items:
                groups[f.check].append(f)
            for check, fs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
                out.append(f"### {check} ({len(fs)})\n")
                for f in fs[:25]:
                    out.append(f"- `{urlparse(f.url).path or '/'}`: {f.detail}")
                if len(fs) > 25:
                    out.append(f"- ... and {len(fs) - 25} more")
                out.append("")
        return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--local", action="store_true", help="audit app/ in-process")
    g.add_argument("--url", help="audit a live site, e.g. https://sk-stat.vercel.app")
    ap.add_argument("--app-dir", default=str(Path(__file__).resolve().parents[4] / "app"))
    ap.add_argument("--max-pages", type=int, default=500)
    ap.add_argument("--out", help="write the markdown report here")
    ap.add_argument("--json", help="write findings as JSON here")
    a = ap.parse_args()
    fetch = LocalFetcher(Path(a.app_dir)) if a.local else HttpFetcher(a.url)
    audit = Audit(fetch, a.max_pages)
    audit.run()
    text = audit.report()
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"base": audit.base, "checked": audit.checked, "passed": audit.passed,
                                            "findings": [f.__dict__ for f in audit.findings]}, indent=1), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    return 1 if any(f.severity == "error" for f in audit.findings) else 0


if __name__ == "__main__":
    sys.exit(main())
