# Graph Report - sk-stat  (2026-12-16)

## Corpus Check
- 60 files · ~145,182 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1123 nodes · 2690 edges · 53 communities (49 shown, 4 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 35 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `767aba34`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- labels
- test_longform.py
- test_realdata.py
- test_ui.py
- nonparametric.py
- Pages
- server.py
- test_planning.py
- modules.py
- Result
- AnalyzeRequest
- SK Stat
- Content
- designs.py
- bind
- prism.py
- __init__.py
- esc
- test_advanced.py
- test_engine.py
- startUpload
- make_icons.py
- test_tooltips.py
- regions
- test_api_smoke.py
- Example
- select
- SK Stat — notes for Claude
- e2e/conftest.py
- test_reference_basic.py
- _load_env
- indexnow.py
- pull_request_template.md
- showHome
- catalog
- dose_response
- test_seo.py
- probit.py
- test_reference_genetics.py
- toast
- test_reference_designs.py
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- test_inputs.py
- run
- compare.py
- feedback
- breeding.py
- sitemap
- common.py
- multichar.py
- HeadAsGet

## God Nodes (most connected - your core abstractions)
1. `Result` - 78 edges
2. `bind()` - 51 edges
3. `Example` - 50 edges
4. `load()` - 48 edges
5. `sig_mark()` - 39 edges
6. `tsv()` - 39 edges
7. `labels()` - 32 edges
8. `esc()` - 32 edges
9. `open_module()` - 30 edges
10. `fmt()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Content` --uses--> `Pages`  [INFERRED]
  app/content_pages.py → app/seo_pages.py
- `AnalyzeRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `ExportRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `FeedbackRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `HeadAsGet` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py

## Import Cycles
- None detected.

## Communities (53 total, 4 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.12
Nodes (25): animateCharts(), cellClass(), FB_PROMPT, GROUP_DESC, GROUP_ICON, hexRgb(), ICON, inputSummary() (+17 more)

### Community 1 - "labels"
Cohesion: 0.11
Nodes (30): fmt_p(), labels(), p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals., _components(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters() (+22 more)

### Community 2 - "test_longform.py"
Cohesion: 0.06
Nodes (50): _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names() (+42 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (75): pca(), cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different. (+67 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "nonparametric.py"
Cohesion: 0.12
Nodes (25): _clean(), _exact_two_sided(), friedman(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ, matrix: rows = treatments, columns = blocks (replications). (+17 more)

### Community 6 - "Pages"
Cohesion: 0.12
Nodes (13): Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, Organization and WebSite structured data, on every page. (+5 more)

### Community 7 - "server.py"
Cohesion: 0.10
Nodes (32): Markdown lines for llms.txt: the site pages that are not analyses., data_sheet_xlsx(), The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, analyses_index(), analyses_section(), analysis_page(), compare_page(), _content_page() (+24 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (28): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _counts(), _factor_names(), _groups() (+20 more)

### Community 10 - "Result"
Cohesion: 0.12
Nodes (22): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+14 more)

### Community 11 - "AnalyzeRequest"
Cohesion: 0.19
Nodes (13): analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to (+5 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "Content"
Cohesion: 0.20
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 14 - "designs.py"
Cohesion: 0.10
Nodes (42): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, _add_comparison(), _anova_rows(), augmented_rbd(), crd(), factorial(), _factorial_ss() (+34 more)

### Community 15 - "bind"
Cohesion: 0.14
Nodes (21): afterPrint(), angle(), beforePrint(), bind(), bindNavResizer(), choosePick(), closePicks(), drawCharts() (+13 more)

### Community 16 - "prism.py"
Cohesion: 0.11
Nodes (25): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _effect_coding(), _err() (+17 more)

### Community 17 - "__init__.py"
Cohesion: 0.15
Nodes (14): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_blocks() (+6 more)

### Community 18 - "esc"
Cohesion: 0.25
Nodes (17): chartSVG(), contourMap(), css(), esc(), fieldHTML(), fieldMap(), fmtTick(), frame() (+9 more)

### Community 19 - "test_advanced.py"
Cohesion: 0.13
Nodes (34): dunnett_pvalue(), Two-sided adjusted p-value for an observed |t| statistic., fisher_exact(), one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg(), parametrize (+26 more)

### Community 20 - "test_engine.py"
Cohesion: 0.12
Nodes (19): matrix: rows = treatments, columns = replications (blocks)., Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*, Weighted t over any number of (weight, error MS, error df) terms., Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, Strip plot (split block) in RBD. Same layout as split plot: rows A1B1..A1Bb, A2B, rbd(), split_plot(), strip_plot() (+11 more)

### Community 21 - "startUpload"
Cohesion: 0.29
Nodes (7): httpErrorMessage(), insertUpload(), isLabelField(), readAsBase64(), renderUpload(), startUpload(), uploadRows()

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 25 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "select"
Cohesion: 0.23
Nodes (16): alignColumns(), clearAll(), colLetter(), defaults(), draftKey(), errorAction(), forgetMyData(), getValues() (+8 more)

### Community 28 - "SK Stat — notes for Claude"
Cohesion: 0.33
Nodes (5): graphify, Layout, Rules, Run and test, SK Stat — notes for Claude

### Community 29 - "e2e/conftest.py"
Cohesion: 0.40
Nodes (5): app_page(), live_server(), fixture, Playwright fixtures: run the real app on a free port and fail any test that logs, A page on the app with console errors collected; the test fails if any occur.

### Community 30 - "test_reference_basic.py"
Cohesion: 0.16
Nodes (14): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p(), test_chigof_matches_scipy(), test_correlation_and_partial_correlation_p_values() (+6 more)

### Community 31 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 34 - "showHome"
Cohesion: 0.17
Nodes (19): applyTheme(), buildNav(), cycleTheme(), enter(), groupSlug(), heroArt(), init(), moduleCard() (+11 more)

### Community 35 - "catalog"
Cohesion: 0.40
Nodes (5): catalog(), Built once per process. Callers must treat the result as read-only., list_modules(), test_every_field_has_an_explanation(), test_section_meta_covers_every_group()

### Community 36 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (22): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Words people (and AI assistants) search with: other names for each analysis, and, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, _sitemap_paths() (+14 more)

### Community 39 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 40 - "test_reference_genetics.py"
Cohesion: 0.24
Nodes (12): _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij +, (MS genotypes, MS error, r) of a genotype x replication matrix, via statsmodels, _rbd_ms(), test_diallel_standard_errors_and_model2_components() (+4 more)

### Community 41 - "toast"
Cohesion: 0.20
Nodes (14): blobToB64(), chartItems(), copyText(), download(), downloadChart(), downloadCSV(), downloadSheet(), downloadXLSX() (+6 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.33
Nodes (13): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_crd_unequal_replication_pairwise_cd(), test_latin_square_se_cd() (+5 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "test_inputs.py"
Cohesion: 0.07
Nodes (51): _as_number(), _cell_text(), _check_xlsx_zip(), _decode(), export_xlsx(), _is_number(), _number_format(), parse_upload() (+43 more)

### Community 47 - "run"
Cohesion: 0.40
Nodes (6): announce(), errorBox(), errorButtons(), run(), touchRecent(), verb()

### Community 49 - "compare.py"
Cohesion: 0.10
Nodes (32): _absorb(), compare_means(), critical_values(), dunnett_cdf(), _dunnett_crit(), letter_groups(), _letters_for(), letters_from_significance() (+24 more)

### Community 50 - "feedback"
Cohesion: 0.17
Nodes (15): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er, The visitor's IP behind Vercel's proxy: first x-forwarded-for entry, else x-real, Store a feature request / feedback / bug report as one JSON line. (+7 more)

### Community 53 - "breeding.py"
Cohesion: 0.20
Nodes (11): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), f_test(), line_tester() (+3 more)

### Community 54 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 59 - "common.py"
Cohesion: 0.13
Nodes (18): Any, _accept_headings(), fmt(), is_p_column(), _is_sig_column(), _numeric_cell(), Shared helpers: result builder, parsing, significance formatting., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col (+10 more)

### Community 60 - "multichar.py"
Cohesion: 0.33
Nodes (9): t_crit(), identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role() (+1 more)

## Knowledge Gaps
- **40 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+35 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `labels`, `test_longform.py`, `test_realdata.py`, `nonparametric.py`, `test_planning.py`, `modules.py`, `designs.py`, `prism.py`, `__init__.py`, `test_advanced.py`, `test_engine.py`, `test_reference_basic.py`, `dose_response`, `probit.py`, `test_inputs.py`, `compare.py`, `breeding.py`, `common.py`, `multichar.py`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Why does `tsv()` connect `test_realdata.py` to `test_longform.py`, `common.py`, `test_inputs.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _40 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.12 - nodes in this community are weakly interconnected._
- **Should `labels` be split into smaller, more focused modules?**
  _Cohesion score 0.10887096774193548 - nodes in this community are weakly interconnected._