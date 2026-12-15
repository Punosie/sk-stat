# Graph Report - sk-stat  (2026-12-15)

## Corpus Check
- 46 files · ~106,685 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 816 nodes · 1965 edges · 33 communities (31 shown, 2 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 42 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1f21c10b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_advanced.py
- test_longform.py
- load
- test_ui.py
- nonparametric.py
- designs.py
- server.py
- test_planning.py
- modules.py
- Result
- genetics.py
- SK Stat
- Pages
- test_inputs.py
- feedback
- test_engine.py
- fileio.py
- __init__.py
- rbd
- common.py
- _anova_rows
- multichar.py
- test_tooltips.py
- multivariate.py
- test_api_smoke.py
- export_xlsx
- probit.py
- SK Stat — notes for Claude
- e2e/conftest.py
- _load_env
- indexnow.py
- pull_request_template.md

## God Nodes (most connected - your core abstractions)
1. `Result` - 74 edges
2. `load()` - 47 edges
3. `bind()` - 44 edges
4. `sig_mark()` - 36 edges
5. `tsv()` - 36 edges
6. `labels()` - 32 edges
7. `open_module()` - 30 edges
8. `esc()` - 28 edges
9. `analyze()` - 22 edges
10. `analyse()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `test_generation_mean_scaling_tests_and_models()` --calls--> `generation_mean()`  [EXTRACTED]
  app/tests/test_new_modules.py → app/opstat_engine/breeding.py
- `test_fmt_keeps_precision()` --calls--> `fmt()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/common.py
- `test_fmt_p()` --calls--> `fmt_p()`  [EXTRACTED]
  app/tests/test_inputs.py → app/opstat_engine/common.py
- `test_parse_blocks_empty_raises()` --calls--> `parse_blocks()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/common.py
- `AnalyzeRequest` --uses--> `Pages`  [INFERRED]
  app/server.py → app/seo_pages.py

## Import Cycles
- None detected.

## Communities (33 total, 2 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (113): afterPrint(), alignColumns(), angle(), animateCharts(), applyTheme(), beforePrint(), bind(), bindNavResizer() (+105 more)

### Community 1 - "test_advanced.py"
Cohesion: 0.05
Nodes (72): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _absorb(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf(), Multiple comparison of means: LSD (C.D.), Duncan's Multiple Range Test, Tukey HS (+64 more)

### Community 2 - "test_longform.py"
Cohesion: 0.06
Nodes (49): _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names() (+41 more)

### Community 3 - "load"
Cohesion: 0.10
Nodes (62): pca(), analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200)., cell(), groups() (+54 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "nonparametric.py"
Cohesion: 0.19
Nodes (17): _clean(), _exact_two_sided(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ, Σ (t³ − t) over groups of tied values., Number of subsets of {1..n} with each possible sum (exact null distribution of W (+9 more)

### Community 6 - "designs.py"
Cohesion: 0.14
Nodes (26): t_crit(), _factorial_ss(), _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), natural_key() (+18 more)

### Community 7 - "server.py"
Cohesion: 0.10
Nodes (32): analyses_index(), analyses_section(), analysis_page(), canonical_host(), faq_page(), favicon(), feedback_inbox(), google_verification() (+24 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (28): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _counts(), _factor_names(), _groups() (+20 more)

### Community 10 - "Result"
Cohesion: 0.11
Nodes (27): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+19 more)

### Community 11 - "genetics.py"
Cohesion: 0.15
Nodes (19): _components(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters(), _griffing(), _mean_products(), path_analysis() (+11 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (19): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, ⚙️ Configuration, ✨ Highlights (+11 more)

### Community 13 - "Pages"
Cohesion: 0.17
Nodes (8): Words people (and AI assistants) search with: other names for each analysis, and, group_slug(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, Markdown guide for AI assistants (the llms.txt convention): what the site is and, Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section, _short()

### Community 14 - "test_inputs.py"
Cohesion: 0.18
Nodes (17): catalog(), explain_error(), The message shown to the user for a failed analysis., parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table(), test_errors_name_the_field_or_cell() (+9 more)

### Community 15 - "feedback"
Cohesion: 0.14
Nodes (18): analyze(), AnalyzeRequest, email_configured(), export(), ExportRequest, feedback(), FeedbackRequest, filled_sheet() (+10 more)

### Community 16 - "test_engine.py"
Cohesion: 0.15
Nodes (16): critical_values(), letter_groups(), Return a function crit(p) giving the critical difference for two means that, Contiguous-range letter assignment on means sorted in descending order.     Ret, Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, Strip plot (split block) in RBD. Same layout as split plot: rows A1B1..A1Bb, A2B, split_plot(), strip_plot() (+8 more)

### Community 17 - "fileio.py"
Cohesion: 0.20
Nodes (14): _as_number(), _cell_text(), data_sheet_xlsx(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc (+6 more)

### Community 18 - "__init__.py"
Cohesion: 0.15
Nodes (14): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_blocks() (+6 more)

### Community 19 - "rbd"
Cohesion: 0.22
Nodes (11): _add_comparison(), crd(), latin_square(), matrix: rows = treatments, columns = replications (blocks)., F, SE and C.D. need a positive error mean square., groups: one list of observations per treatment (unequal replication allowed)., rbd(), _require_error() (+3 more)

### Community 20 - "common.py"
Cohesion: 0.16
Nodes (15): Any, _accept_headings(), fmt(), fmt_p(), is_p_column(), _is_sig_column(), _numeric_cell(), Shared helpers: result builder, parsing, significance formatting. (+7 more)

### Community 21 - "_anova_rows"
Cohesion: 0.15
Nodes (18): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), f_test(), _anova_rows() (+10 more)

### Community 22 - "multichar.py"
Cohesion: 0.19
Nodes (15): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, compare_means(), Return rows [name, mean, group] in descending order of mean, plus crit info., factorial(), matrix rows = treatment combinations with the FIRST factor varying slowest, identify(), multi_character() (+7 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 24 - "multivariate.py"
Cohesion: 0.38
Nodes (6): _check_columns(), partial_correlation(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., tocher()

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

### Community 31 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

## Knowledge Gaps
- **32 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+27 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_advanced.py`, `test_longform.py`, `load`, `nonparametric.py`, `designs.py`, `test_planning.py`, `modules.py`, `genetics.py`, `test_inputs.py`, `test_engine.py`, `__init__.py`, `rbd`, `common.py`, `_anova_rows`, `multichar.py`, `multivariate.py`, `probit.py`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Why does `tsv()` connect `load` to `test_longform.py`, `common.py`, `test_inputs.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Why does `load()` connect `load` to `test_planning.py`, `test_advanced.py`, `Result`, `nonparametric.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _32 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.051389535786368574 - nodes in this community are weakly interconnected._
- **Should `test_advanced.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05052631578947368 - nodes in this community are weakly interconnected._