---
name: seo-audit
description: SEO audit of SK Stat, locally (in-process, before a release) or against the live site. Crawls robots.txt and the sitemap and checks every page's indexability, title, description, canonical, headings, social tags, JSON-LD, images and links, plus site-wide duplicates, broken links, orphans, click depth, 404s and redirects; adds Lighthouse (performance, accessibility, best practices, SEO). Use when asked to check, audit or improve SEO, before shipping new pages, or after changing seo_pages.py, seo_content.py, content_*.py, templates, robots.txt or the sitemap.
---

# SEO audit (SK Stat)

Two scripts in `scripts/`, run with the app's Python (`app/.venv/Scripts/python`, Linux/macOS `app/.venv/bin/python`).
Write reports to the scratchpad or a temp folder, never into the repo.

## 1. Crawl audit: local first, then live

```
app/.venv/Scripts/python .claude/skills/seo-audit/scripts/seo_audit.py --local --out <tmp>/seo-local.md
app/.venv/Scripts/python .claude/skills/seo-audit/scripts/seo_audit.py --url https://sk-stat.vercel.app --out <tmp>/seo-live.md
```

- `--local` imports `app/server.py` and uses FastAPI's TestClient: no server, no network, takes about 1-2 minutes
  for ~90 pages. Use it before opening a PR that touches pages. Canonical URLs still point at `SITE_URL`.
- `--url` crawls over HTTP (8 workers). It adds speed, HTTPS redirect and HSTS checks. Right after a deploy the
  first hits are serverless cold starts (2-4 s): re-time slow pages with `curl -w "%{time_total}"` before you report
  them.
- Exit code 1 means at least one **error**: fix those first. `--json` writes the findings for diffing.
- Thresholds: title ≤ 60 chars, description 70-160, one `<h1>`, ≥ 250 words, sitemap pages indexable and
  self-canonical, `og:*` + `twitter:card` present, JSON-LD parses and has the fields Google needs (FAQPage,
  BreadcrumbList, SoftwareApplication/WebApplication, Article, Organization).

## 2. Lighthouse (lab performance, accessibility, best practices, SEO)

Needs Node and Chrome. Mobile is the default; add `--preset=desktop` for desktop.

```
npx -y lighthouse@12 https://sk-stat.vercel.app/<path> --quiet --output=json --output-path=<tmp>/lh/<name>-mobile.json \
  --only-categories=performance,accessibility,best-practices,seo --chrome-flags="--headless=new"
app/.venv/Scripts/python .claude/skills/seo-audit/scripts/lighthouse_summary.py <tmp>/lh --out <tmp>/lighthouse.md
```

Test one page of each kind: `/`, `/analyses/rbd`, `/faq`, a `/guides/...` page.
Google's PageSpeed Insights API (`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=...&strategy=mobile`)
gives the same report plus real-user Chrome UX data. Without an API key its shared daily quota is often used up;
`lighthouse_summary.py` also reads those JSON files.

## 3. What only the owner can see

Ask the user for these; Claude cannot sign in:
- **Google Search Console**: *Pages* (why pages are not indexed), *Performance* (queries, CTR), *Core Web Vitals*.
- **Bing Webmaster Tools**: *Site Scan*, *SEO Reports*. Bing also feeds ChatGPT search and Copilot.
- **Rich Results Test** (search.google.com/test/rich-results) for one page of each kind.

## 4. Report

Merge the three sources into one list, highest impact first: errors, then indexability and crawl problems
(orphans, broken links, redirects), then content (thin pages, duplicate titles or descriptions), then speed and
Core Web Vitals, then polish. For each item name the page(s), the evidence and the file to change
(`app/seo_pages.py`, `seo_content.py`, `content_*.py`, `static/seo/page.html`, `static/legal/shell.html`, `server.py`).

## Known trade-offs on this site

- `robots.txt` carries `Content-Signal` (and `Agentmap`) lines for agent-readiness (isitagentready.com). Lighthouse's
  `robots-txt` audit calls any unknown directive an error, which costs 8 points of the Lighthouse SEO score.
  Google's real robots.txt parser ignores unsupported lines, so search ranking is not affected. Decide with the
  user which score matters more.
- FAQPage markup no longer earns FAQ rich results for most sites (Google, 2023). Keep it for AI answers and Bing,
  but don't promise rich results.
- Results pages and exports must keep the "verify before you publish" disclaimer (CLAUDE.md).
