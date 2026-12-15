# Graph Report - agent-a866bac3d7d6e24e6  (2026-12-15)

## Corpus Check
- 47 files · ~104,739 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 854 nodes · 2061 edges · 40 communities (38 shown, 2 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 43 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7c2c9585`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_advanced.py
- test_longform.py
- test_realdata.py
- test_ui.py
- nonparametric.py
- designs.py
- server.py
- test_planning.py
- modules.py
- Result
- labels
- SK Stat
- Pages
- test_engine.py
- export
- compare.py
- fileio.py
- _missing_matrix
- feedback
- common.py
- __init__.py
- make_icons.py
- test_tooltips.py
- multivariate.py
- test_api_smoke.py
- export_xlsx
- probit.py
- SK Stat — notes for Claude
- e2e/conftest.py
- factorial
- _load_env
- indexnow.py
- pull_request_template.md
- missing_latin
- field_info.py
- strip_headings
- parse_matrix
- test_inputs.py
- test_new_modules.py

## God Nodes (most connected - your core abstractions)
1. `Result` - 76 edges
2. `load()` - 47 edges
3. `bind()` - 44 edges
4. `sig_mark()` - 37 edges
5. `tsv()` - 37 edges
6. `labels()` - 32 edges
7. `open_module()` - 30 edges
8. `esc()` - 28 edges
9. `analyze()` - 23 edges
10. `analyse()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `test_every_field_has_an_explanation()` --calls--> `catalog()`  [EXTRACTED]
  app/tests/test_inputs.py → app/modules.py
- `test_fmt_p()` --calls--> `fmt_p()`  [EXTRACTED]
  app/tests/test_inputs.py → app/opstat_engine/common.py
- `test_line_tester_effects_sum_to_zero()` --calls--> `line_tester()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/genetics.py
- `AnalyzeRequest` --uses--> `Pages`  [INFERRED]
  app/server.py → app/seo_pages.py
- `ExportRequest` --uses--> `Pages`  [INFERRED]
  app/server.py → app/seo_pages.py

## Import Cycles
- None detected.

## Communities (40 total, 2 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (113): afterPrint(), alignColumns(), angle(), animateCharts(), applyTheme(), beforePrint(), bind(), bindNavResizer() (+105 more)

### Community 1 - "test_advanced.py"
Cohesion: 0.06
Nodes (62): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description). (+54 more)

### Community 2 - "test_longform.py"
Cohesion: 0.07
Nodes (47): _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block() (+39 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.11
Nodes (58): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200)., cell(), groups(), letters_consistent() (+50 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "nonparametric.py"
Cohesion: 0.15
Nodes (22): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+14 more)

### Community 6 - "designs.py"
Cohesion: 0.15
Nodes (21): t_crit(), _anova_rows(), augmented_rbd(), Analysis of experimental designs used in agricultural field research.  Impleme, Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*, Weighted t over any number of (weight, error MS, error df) terms., Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, entries: list of (source, df, ss, error_tuple|None) where error_tuple=(ms_err, d (+13 more)

### Community 7 - "server.py"
Cohesion: 0.11
Nodes (26): analyses_index(), analyses_section(), analysis_page(), faq_page(), favicon(), feedback_inbox(), google_verification(), index() (+18 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.09
Nodes (19): _control(), _counts(), _factor_names(), _groups(), _long(), _names(), _num(), _plots() (+11 more)

### Community 10 - "Result"
Cohesion: 0.13
Nodes (20): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+12 more)

### Community 11 - "labels"
Cohesion: 0.13
Nodes (25): eberhart_russell(), envs: either one t x r block per environment (replicated data), or a single geno, f_test(), labels(), _components(), diallel(), _diallel_cells(), genetic_correlations() (+17 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (19): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, ⚙️ Configuration, ✨ Highlights (+11 more)

### Community 13 - "Pages"
Cohesion: 0.16
Nodes (9): catalog(), Words people (and AI assistants) search with: other names for each analysis, and, group_slug(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, Markdown guide for AI assistants (the llms.txt convention): what the site is and, Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section (+1 more)

### Community 14 - "test_engine.py"
Cohesion: 0.11
Nodes (22): _add_comparison(), crd(), latin_square(), natural_key(), pooled_rbd(), matrix: rows = treatments, columns = replications (blocks)., Sort 'T2' before 'T10'., F, SE and C.D. need a positive error mean square. (+14 more)

### Community 15 - "export"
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

### Community 19 - "feedback"
Cohesion: 0.22
Nodes (11): canonical_host(), email_configured(), feedback(), Store a feature request / feedback / bug report as one JSON line., Email one feedback entry to FEEDBACK_TO; replying goes straight to the sender wh, Log duration and payload size of every analysis call; flag slow ones., security_headers(), send_feedback_email() (+3 more)

### Community 20 - "common.py"
Cohesion: 0.22
Nodes (11): Any, fmt(), fmt_p(), is_p_column(), _is_sig_column(), Shared helpers: result builder, parsing, significance formatting., p values as read in a thesis: '< 0.001', otherwise four decimals., Displayed table: p-value columns as '< 0.001' / 0.0123; a significance-mark colu (+3 more)

### Community 21 - "__init__.py"
Cohesion: 0.29
Nodes (6): generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, _z_row(), SK Stat statistical engine., test_generation_mean_scaling_tests_and_models()

### Community 22 - "make_icons.py"
Cohesion: 0.23
Nodes (16): bezier(), build_svg(), diag_gradient(), flat(), font(), hx(), lerp(), main() (+8 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 24 - "multivariate.py"
Cohesion: 0.23
Nodes (11): _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., traits: one genotypes x replications matrix per character (RBD). (+3 more)

### Community 25 - "test_api_smoke.py"
Cohesion: 0.31
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 26 - "export_xlsx"
Cohesion: 0.39
Nodes (8): export_xlsx(), _number_format(), Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports(), test_number_formats_keep_significant_digits(), test_workbook_layout_formats_images_and_inputs()

### Community 27 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 28 - "SK Stat — notes for Claude"
Cohesion: 0.33
Nodes (5): graphify, Layout, Rules, Run and test, SK Stat — notes for Claude

### Community 29 - "e2e/conftest.py"
Cohesion: 0.40
Nodes (5): app_page(), live_server(), fixture, Playwright fixtures: run the real app on a free port and fail any test that logs, A page on the app with console errors collected; the test fails if any occur.

### Community 30 - "factorial"
Cohesion: 0.40
Nodes (5): factorial(), _factorial_ss(), arr shape: levels... x reps. Returns dict effect(tuple of factor idx) -> SS (bal, matrix rows = treatment combinations with the FIRST factor varying slowest, test_factorial_three_factor_vs_statsmodels()

### Community 31 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 34 - "missing_latin"
Cohesion: 0.23
Nodes (16): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), _pairwise_sed() (+8 more)

### Community 35 - "field_info.py"
Cohesion: 0.40
Nodes (4): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down.

### Community 37 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 38 - "parse_matrix"
Cohesion: 0.15
Nodes (14): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_blocks() (+6 more)

### Community 46 - "test_inputs.py"
Cohesion: 0.19
Nodes (16): explain_error(), The message shown to the user for a failed analysis., parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table(), test_errors_name_the_field_or_cell(), test_every_field_has_an_explanation() (+8 more)

### Community 49 - "test_new_modules.py"
Cohesion: 0.24
Nodes (12): anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long(), test_augmented_design_kling_matches_ols(), test_eberhart_russell_omer_sorghum(), test_mahalanobis_d2_matches_scipy_with_error_covariance() (+4 more)

## Knowledge Gaps
- **32 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+27 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_advanced.py`, `test_longform.py`, `missing_latin`, `test_realdata.py`, `nonparametric.py`, `designs.py`, `test_planning.py`, `modules.py`, `labels`, `test_engine.py`, `test_inputs.py`, `compare.py`, `common.py`, `__init__.py`, `multivariate.py`, `probit.py`, `factorial`?**
  _High betweenness centrality (0.138) - this node is a cross-community bridge._
- **Why does `tsv()` connect `test_realdata.py` to `test_longform.py`, `strip_headings`, `test_inputs.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Why does `load()` connect `test_realdata.py` to `test_advanced.py`, `nonparametric.py`, `test_planning.py`, `Result`, `test_new_modules.py`, `multivariate.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _32 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.051389535786368574 - nodes in this community are weakly interconnected._
- **Should `test_advanced.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06060606060606061 - nodes in this community are weakly interconnected._