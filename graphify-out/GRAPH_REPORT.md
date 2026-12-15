# Graph Report - agent-ae3c60b33b829a217  (2026-12-15)

## Corpus Check
- 57 files · ~148,966 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1057 nodes · 2553 edges · 50 communities (46 shown, 4 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 31 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `119f4210`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_advanced.py
- test_longform.py
- test_realdata.py
- test_ui.py
- nonparametric.py
- split_plot
- server.py
- test_planning.py
- modules.py
- sig_mark
- labels
- SK Stat
- Content
- _anova_rows
- AnalyzeRequest
- compare.py
- fileio.py
- _missing_matrix
- timing
- common.py
- breeding.py
- multichar.py
- test_tooltips.py
- multivariate.py
- test_api_smoke.py
- Example
- probit.py
- SK Stat — notes for Claude
- e2e/conftest.py
- feedback
- sitemap
- indexnow.py
- pull_request_template.md
- designs.py
- catalog
- test_engine.py
- strip_headings
- test_seo.py
- test_new_modules.py
- test_reference_genetics.py
- Result
- test_reference_designs.py
- test_exports.py
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- test_inputs.py
- .llms_lines
- _long
- _two_way_grid

## God Nodes (most connected - your core abstractions)
1. `Result` - 78 edges
2. `Example` - 50 edges
3. `load()` - 48 edges
4. `bind()` - 44 edges
5. `sig_mark()` - 39 edges
6. `tsv()` - 37 edges
7. `labels()` - 32 edges
8. `open_module()` - 30 edges
9. `fmt()` - 28 edges
10. `esc()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `AnalyzeRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `ExportRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `FeedbackRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `SheetRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `UploadRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py

## Import Cycles
- None detected.

## Communities (50 total, 4 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (113): afterPrint(), alignColumns(), angle(), animateCharts(), applyTheme(), beforePrint(), bind(), bindNavResizer() (+105 more)

### Community 1 - "test_advanced.py"
Cohesion: 0.06
Nodes (70): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., Two-sided Dunnett critical value d with P(max|T_i| < d) = conf. (+62 more)

### Community 2 - "test_longform.py"
Cohesion: 0.07
Nodes (41): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+33 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.10
Nodes (64): convert(), Split-split plot with main plots in RBD (Gomez & Gomez 1984, ch. 3).     Rows =, split_split_plot(), cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables. (+56 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "nonparametric.py"
Cohesion: 0.11
Nodes (27): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+19 more)

### Community 6 - "split_plot"
Cohesion: 0.67
Nodes (3): Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, split_plot(), test_split_plot_error_terms()

### Community 7 - "server.py"
Cohesion: 0.14
Nodes (24): analyses_index(), analyses_section(), analysis_page(), compare_page(), _content_page(), faq_page(), favicon(), google_verification() (+16 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (21): _cols(), _control(), _counts(), _diallel_entries(), _factor_names(), _groups(), _names(), _num() (+13 more)

### Community 10 - "sig_mark"
Cohesion: 0.11
Nodes (28): chi_contingency(), chi_goodness(), correlation(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), t_one_sample() (+20 more)

### Community 11 - "labels"
Cohesion: 0.14
Nodes (24): f_test(), labels(), _components(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters(), _griffing() (+16 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (19): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, ⚙️ Configuration, ✨ Highlights (+11 more)

### Community 13 - "Content"
Cohesion: 0.07
Nodes (23): Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, clean_qa(), Content, _list(), plain(), Path, _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog (+15 more)

### Community 14 - "_anova_rows"
Cohesion: 0.12
Nodes (24): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, _add_comparison(), _anova_rows(), crd(), factorial(), _factorial_ss(), latin_square() (+16 more)

### Community 15 - "AnalyzeRequest"
Cohesion: 0.19
Nodes (13): analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to (+5 more)

### Community 16 - "compare.py"
Cohesion: 0.12
Nodes (28): _absorb(), compare_means(), critical_values(), letter_groups(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+20 more)

### Community 17 - "fileio.py"
Cohesion: 0.20
Nodes (14): _as_number(), _cell_text(), data_sheet_xlsx(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc (+6 more)

### Community 18 - "_missing_matrix"
Cohesion: 0.29
Nodes (7): _missing_matrix(), Augmented design: one plot per row as block, entry, value. A heading row is skip, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c, _records(), _split(), _survival_records()

### Community 19 - "timing"
Cohesion: 0.32
Nodes (8): canonical_host(), feedback_inbox(), Read submitted feedback. Only from the computer running SK Stat, so users cannot, Log duration and payload size of every analysis call; flag slow ones., security_headers(), timing(), middleware, Request

### Community 20 - "common.py"
Cohesion: 0.17
Nodes (17): Any, cell_ref(), fmt(), fmt_p(), is_p_column(), _is_sig_column(), parse_blocks(), parse_matrix() (+9 more)

### Community 21 - "breeding.py"
Cohesion: 0.20
Nodes (11): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+3 more)

### Community 22 - "multichar.py"
Cohesion: 0.39
Nodes (7): identify(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role(), _split()

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 24 - "multivariate.py"
Cohesion: 0.19
Nodes (13): _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., traits: one genotypes x replications matrix per character (RBD). (+5 more)

### Community 25 - "test_api_smoke.py"
Cohesion: 0.31
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 28 - "SK Stat — notes for Claude"
Cohesion: 0.33
Nodes (5): graphify, Layout, Rules, Run and test, SK Stat — notes for Claude

### Community 29 - "e2e/conftest.py"
Cohesion: 0.40
Nodes (5): app_page(), live_server(), fixture, Playwright fixtures: run the real app on a free port and fail any test that logs, A page on the app with console errors collected; the test fails if any occur.

### Community 30 - "feedback"
Cohesion: 0.40
Nodes (5): email_configured(), feedback(), Store a feature request / feedback / bug report as one JSON line., Email one feedback entry to FEEDBACK_TO; replying goes straight to the sender wh, send_feedback_email()

### Community 31 - "sitemap"
Cohesion: 0.29
Nodes (7): _load_env(), _mtime(), Path, Newest modification time of the files (or of the files in a folder) a page is bu, The pages a search engine should index. Analyses live behind #fragments on the h, Read KEY=value lines from a local .env file (never committed) into the environme, sitemap()

### Community 34 - "designs.py"
Cohesion: 0.16
Nodes (24): t_crit(), augmented_rbd(), _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), natural_key() (+16 more)

### Community 35 - "catalog"
Cohesion: 0.29
Nodes (7): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), test_every_field_has_an_explanation(), test_section_meta_covers_every_group()

### Community 36 - "test_engine.py"
Cohesion: 0.20
Nodes (11): matrix: rows = treatments, columns = replications (blocks)., rbd(), long_rbd(), parametrize, Cross-checks the engine against statsmodels / scipy reference implementations., test_fmt_keeps_precision(), test_line_tester_effects_sum_to_zero(), test_parse_blocks_empty_raises() (+3 more)

### Community 37 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 38 - "test_seo.py"
Cohesion: 0.11
Nodes (21): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, _sitemap_paths(), test_analysis_page_title_and_description_lengths() (+13 more)

### Community 39 - "test_new_modules.py"
Cohesion: 0.24
Nodes (12): anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long(), test_augmented_design_kling_matches_ols(), test_eberhart_russell_omer_sorghum(), test_mahalanobis_d2_matches_scipy_with_error_covariance() (+4 more)

### Community 40 - "test_reference_genetics.py"
Cohesion: 0.24
Nodes (11): _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij +, (MS genotypes, MS error, r) of a genotype x replication matrix, via statsmodels, _rbd_ms(), test_genetic_correlations_from_covariance_anova() (+3 more)

### Community 41 - "Result"
Cohesion: 0.14
Nodes (7): descriptive(), columns: each inner list is one variable., A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use., Result

### Community 42 - "test_reference_designs.py"
Cohesion: 0.33
Nodes (13): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_crd_unequal_replication_pairwise_cd(), test_latin_square_se_cd() (+5 more)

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
Cohesion: 0.23
Nodes (14): explain_error(), The message shown to the user for a failed analysis., parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table(), test_errors_name_the_field_or_cell(), test_heading_row_names_columns() (+6 more)

### Community 47 - ".llms_lines"
Cohesion: 0.50
Nodes (3): Markdown lines for llms.txt: the site pages that are not analyses., llms_txt(), Short guide to the site for AI assistants (llmstxt.org convention).

## Knowledge Gaps
- **37 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+32 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_advanced.py`, `test_longform.py`, `test_realdata.py`, `nonparametric.py`, `split_plot`, `test_planning.py`, `modules.py`, `sig_mark`, `labels`, `_anova_rows`, `compare.py`, `common.py`, `breeding.py`, `multichar.py`, `multivariate.py`, `probit.py`, `designs.py`, `test_engine.py`, `test_exports.py`, `test_inputs.py`, `_long`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Why does `Pages` connect `Content` to `AnalyzeRequest`, `server.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _37 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.051389535786368574 - nodes in this community are weakly interconnected._
- **Should `test_advanced.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05859969558599695 - nodes in this community are weakly interconnected._