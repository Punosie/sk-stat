# Graph Report - agent-a35ddad889d14a79c  (2026-12-16)

## Corpus Check
- 57 files · ~150,237 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1060 nodes · 2559 edges · 45 communities (42 shown, 3 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 31 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e69ca010`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_advanced.py
- test_longform.py
- test_realdata.py
- test_ui.py
- labels
- split_plot
- server.py
- test_planning.py
- modules.py
- sig_mark
- genetics.py
- SK Stat
- Pages
- rbd
- feedback
- compare.py
- fileio.py
- Content
- test_reference_basic.py
- common.py
- breeding.py
- multichar.py
- test_tooltips.py
- multivariate.py
- test_api_smoke.py
- Example
- data_sheet_xlsx
- SK Stat — notes for Claude
- e2e/conftest.py
- _load_env
- indexnow.py
- pull_request_template.md
- designs.py
- catalog
- test_engine.py
- test_seo.py
- test_reference_genetics.py
- Result
- test_reference_designs.py
- test_exports.py
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- test_inputs.py
- _long

## God Nodes (most connected - your core abstractions)
1. `Result` - 78 edges
2. `Example` - 50 edges
3. `load()` - 48 edges
4. `bind()` - 44 edges
5. `sig_mark()` - 39 edges
6. `tsv()` - 37 edges
7. `labels()` - 32 edges
8. `open_module()` - 30 edges
9. `esc()` - 29 edges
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
- `SheetRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py

## Import Cycles
- None detected.

## Communities (45 total, 3 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (114): afterPrint(), alignColumns(), angle(), animateCharts(), applyTheme(), beforePrint(), bind(), bindNavResizer() (+106 more)

### Community 1 - "test_advanced.py"
Cohesion: 0.07
Nodes (63): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, dunnett_pvalue(), Two-sided adjusted p-value for an observed |t| statistic., _4pl(), _anderson_darling(), _bars_chart(), _clean_groups() (+55 more)

### Community 2 - "test_longform.py"
Cohesion: 0.06
Nodes (49): _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names() (+41 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (77): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+69 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "labels"
Cohesion: 0.24
Nodes (17): labels(), _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray (+9 more)

### Community 6 - "split_plot"
Cohesion: 0.20
Nodes (10): Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*, Weighted t over any number of (weight, error MS, error df) terms., Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, Strip plot (split block) in RBD. Same layout as split plot: rows A1B1..A1Bb, A2B, split_plot(), strip_plot(), _weighted_t(), _weighted_t_n() (+2 more)

### Community 7 - "server.py"
Cohesion: 0.09
Nodes (37): Markdown lines for llms.txt: the site pages that are not analyses., analyses_index(), analyses_section(), analysis_page(), canonical_host(), compare_page(), _content_page(), faq_page() (+29 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (28): _cols(), _control(), _counts(), _diallel_entries(), _factor_names(), _groups(), _missing_matrix(), _names() (+20 more)

### Community 10 - "sig_mark"
Cohesion: 0.18
Nodes (17): chi_contingency(), correlation(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), t_one_sample(), t_paired() (+9 more)

### Community 11 - "genetics.py"
Cohesion: 0.16
Nodes (18): f_test(), _components(), genetic_correlations(), genetic_parameters(), _griffing(), line_tester(), _mean_products(), path_analysis() (+10 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (19): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, ⚙️ Configuration, ✨ Highlights (+11 more)

### Community 13 - "Pages"
Cohesion: 0.12
Nodes (13): Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, Markdown guide for AI assistants (the llms.txt convention): what the site is and (+5 more)

### Community 14 - "rbd"
Cohesion: 0.11
Nodes (24): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, _add_comparison(), crd(), factorial(), latin_square(), pooled_rbd(), matrix: rows = treatments, columns = replications (blocks). (+16 more)

### Community 15 - "feedback"
Cohesion: 0.14
Nodes (18): analyze(), AnalyzeRequest, email_configured(), export(), ExportRequest, feedback(), FeedbackRequest, filled_sheet() (+10 more)

### Community 16 - "compare.py"
Cohesion: 0.11
Nodes (30): _absorb(), compare_means(), critical_values(), dunnett_cdf(), _dunnett_crit(), letter_groups(), _letters_for(), letters_from_significance() (+22 more)

### Community 17 - "fileio.py"
Cohesion: 0.22
Nodes (12): _as_number(), _cell_text(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+4 more)

### Community 18 - "Content"
Cohesion: 0.17
Nodes (8): clean_qa(), Content, _list(), plain(), Path, _qa_html(), Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 19 - "test_reference_basic.py"
Cohesion: 0.12
Nodes (19): chi_goodness(), transform(), grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p() (+11 more)

### Community 20 - "common.py"
Cohesion: 0.12
Nodes (23): Any, cell_ref(), fmt(), is_p_column(), _is_sig_column(), parse_blocks(), parse_matrix(), Shared helpers: result builder, parsing, significance formatting. (+15 more)

### Community 21 - "breeding.py"
Cohesion: 0.22
Nodes (10): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+2 more)

### Community 22 - "multichar.py"
Cohesion: 0.27
Nodes (10): identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role(), _split() (+2 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 24 - "multivariate.py"
Cohesion: 0.25
Nodes (10): _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., traits: one genotypes x replications matrix per character (RBD). (+2 more)

### Community 25 - "test_api_smoke.py"
Cohesion: 0.24
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "data_sheet_xlsx"
Cohesion: 0.50
Nodes (4): data_sheet_xlsx(), The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, The standard data sheet with a worked example (or headings only) and the filling, template()

### Community 28 - "SK Stat — notes for Claude"
Cohesion: 0.33
Nodes (5): graphify, Layout, Rules, Run and test, SK Stat — notes for Claude

### Community 29 - "e2e/conftest.py"
Cohesion: 0.40
Nodes (5): app_page(), live_server(), fixture, Playwright fixtures: run the real app on a free port and fail any test that logs, A page on the app with console errors collected; the test fails if any occur.

### Community 31 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 34 - "designs.py"
Cohesion: 0.17
Nodes (24): t_crit(), _anova_rows(), augmented_rbd(), _factorial_ss(), _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin() (+16 more)

### Community 35 - "catalog"
Cohesion: 0.29
Nodes (7): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), test_every_field_has_an_explanation(), test_section_meta_covers_every_group()

### Community 36 - "test_engine.py"
Cohesion: 0.25
Nodes (8): long_rbd(), parametrize, Cross-checks the engine against statsmodels / scipy reference implementations., test_fmt_keeps_precision(), test_line_tester_effects_sum_to_zero(), test_parse_blocks_empty_raises(), test_rbd_vs_statsmodels(), test_studentized_range_matches_scipy()

### Community 38 - "test_seo.py"
Cohesion: 0.09
Nodes (23): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, Words people (and AI assistants) search with: other names for each analysis, and, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p (+15 more)

### Community 40 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (16): diallel(), _diallel_cells(), Ordered (i, j) cells (0-based) that the method requires., Griffing's (1956) diallel analysis, Model I (fixed), with entries in an RBD., _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co (+8 more)

### Community 41 - "Result"
Cohesion: 0.14
Nodes (7): descriptive(), columns: each inner list is one variable., A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use., Result

### Community 42 - "test_reference_designs.py"
Cohesion: 0.37
Nodes (12): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_latin_square_se_cd(), test_rbd_se_cd_and_relative_efficiency() (+4 more)

### Community 43 - "test_exports.py"
Cohesion: 0.36
Nodes (9): export_xlsx(), _number_format(), Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports(), test_exported_cells_use_four_decimal_formats_at_every_magnitude(), test_number_formats_keep_significant_digits() (+1 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "test_inputs.py"
Cohesion: 0.16
Nodes (19): _accept_headings(), explain_error(), The message shown to the user for a failed analysis., _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), parametrize, Input handling shared by every analysis: headings and labels in the data, explan (+11 more)

## Knowledge Gaps
- **37 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+32 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_advanced.py`, `test_longform.py`, `test_realdata.py`, `labels`, `split_plot`, `test_planning.py`, `modules.py`, `sig_mark`, `genetics.py`, `rbd`, `compare.py`, `test_reference_basic.py`, `common.py`, `breeding.py`, `multichar.py`, `multivariate.py`, `designs.py`, `test_reference_genetics.py`, `test_exports.py`, `test_inputs.py`, `_long`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Why does `Pages` connect `Pages` to `Content`, `feedback`, `server.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _37 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05110602593440122 - nodes in this community are weakly interconnected._
- **Should `test_advanced.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0662004662004662 - nodes in this community are weakly interconnected._