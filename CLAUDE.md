# SK Stat — notes for Claude

Free statistics web app for agricultural research. FastAPI server + a pure-Python statistics engine; deployed on Vercel
from `app/`.

## Layout
- `app/opstat_engine/` — the statistics (designs, compare, breeding, genetics, nonparametric, prism, probit, rsm, ...).
  Every function returns a `Result` (`common.py`) of titled tables and notes.
- `app/modules.py` — the analysis catalogue: form fields and how each one calls the engine. `field_info.py` holds help text.
- `app/server.py` — API, legal pages, robots/sitemap/llms.txt. `seo_pages.py` + `seo_content.py` render the crawlable
  `/analyses/*` and `/faq` pages from `static/seo/page.html`.
- `app/static/` — the single-page app (`index.html`, `app.js`, `app.css`), legal pages, icons.
- `app/tests/` — engine and API tests (`test_realdata.py` checks against R, statsmodels, SciPy and published examples);
  `tests/e2e/` are Playwright UI tests.

## Run and test
```
cd app
python -m venv .venv && .venv/Scripts/pip install -r requirements-dev.txt   # once
.venv/Scripts/python server.py                                                # http://127.0.0.1:8000
.venv/Scripts/python -m pytest -q -m "not e2e" --ignore=tests/e2e             # what CI runs
```

## Rules
- **Accuracy to 4 decimal places.** Every new or changed statistic is tested against an independent reference
  (R, statsmodels, SciPy or a published worked example) with a tolerance of 5e-5 or tighter. Never loosen a tolerance
  to make a test pass.
- **Every PR to `main` carries a fresh graph.** Before opening a PR into `main` (and before each later push to it), run
  `graphify update .` from the repo root and commit `graphify-out/graph.json` and `graphify-out/GRAPH_REPORT.md`
  (`chore: refresh graphify graph`). The `graphify` workflow fails the PR when the committed graph is stale.
- No secrets, `.env` files or personal data in commits. Results pages and exports must keep the "verify before you
  publish" disclaimer.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
