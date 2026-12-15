# Graph Report - agent-ac9fb2321cc1930d0  (2026-12-15)

## Corpus Check
- 49 files · ~115,662 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 905 nodes · 2196 edges · 52 communities (45 shown, 7 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `88e3ae5a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_advanced.py
- Plots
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
- _anova_rows
- export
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
- test_reference_basic.py
- probit.py
- SK Stat — notes for Claude
- e2e/conftest.py
- feedback
- _load_env
- indexnow.py
- pull_request_template.md
- designs.py
- catalog
- test_engine.py
- strip_headings
- _cols
- test_longform.py
- test_reference_genetics.py
- Result
- test_reference_designs.py
- convert.py
- parse
- tests/conftest.py
- test_inputs.py
- data_sheet_xlsx
- _diallel_entries
- _groups
- _ragged_cols
- _two_nums

## God Nodes (most connected - your core abstractions)
1. `Result` - 78 edges
2. `load()` - 48 edges
3. `bind()` - 44 edges
4. `sig_mark()` - 39 edges
5. `tsv()` - 37 edges
6. `labels()` - 32 edges
7. `open_module()` - 30 edges
8. `esc()` - 28 edges
9. `analyze()` - 23 edges
10. `analyse()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `test_generation_mean_scaling_tests_and_models()` --calls--> `generation_mean()`  [EXTRACTED]
  app/tests/test_new_modules.py → app/opstat_engine/breeding.py
- `test_fmt_keeps_precision()` --calls--> `fmt()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/common.py
- `test_parse_blocks_empty_raises()` --calls--> `parse_blocks()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/common.py
- `test_latin_square()` --calls--> `latin_square()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/designs.py
- `test_line_tester_effects_sum_to_zero()` --calls--> `line_tester()`  [EXTRACTED]
  app/tests/test_engine.py → app/opstat_engine/genetics.py

## Import Cycles
- None detected.

## Communities (52 total, 7 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (113): afterPrint(), alignColumns(), angle(), animateCharts(), applyTheme(), beforePrint(), bind(), bindNavResizer() (+105 more)

### Community 1 - "test_advanced.py"
Cohesion: 0.06
Nodes (68): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, dunnett_cdf(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., multi_character(), _4pl() (+60 more)

### Community 2 - "Plots"
Cohesion: 0.12
Nodes (12): _numeric_block(), Strip a heading row and leading label columns; return (values, row labels, headi, _cell(), _fmt(), _is_num(), Plots, ndarray, The same plots with only value column i. (+4 more)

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
Nodes (10): Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*E, Weighted t over any number of (weight, error MS, error df) terms., Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, Strip plot (split block) in RBD. Same layout as split plot: rows A1B1..A1Bb, A2B, split_plot(), strip_plot(), _weighted_t(), _weighted_t_n() (+2 more)

### Community 7 - "server.py"
Cohesion: 0.13
Nodes (22): analyses_index(), analyses_section(), analysis_page(), faq_page(), favicon(), google_verification(), index(), indexnow_key() (+14 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.10
Nodes (15): _control(), _counts(), _factor_names(), _long(), _names(), _num(), _plots(), Module registry: describes every analysis (for the UI) and maps form input to en (+7 more)

### Community 10 - "sig_mark"
Cohesion: 0.21
Nodes (15): chi_contingency(), correlation(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), t_one_sample(), t_paired() (+7 more)

### Community 11 - "genetics.py"
Cohesion: 0.16
Nodes (18): f_test(), _components(), genetic_correlations(), genetic_parameters(), _griffing(), line_tester(), _mean_products(), path_analysis() (+10 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (19): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, ⚙️ Configuration, ✨ Highlights (+11 more)

### Community 13 - "Pages"
Cohesion: 0.17
Nodes (8): Words people (and AI assistants) search with: other names for each analysis, and, group_slug(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, Markdown guide for AI assistants (the llms.txt convention): what the site is and, Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section, _short()

### Community 14 - "_anova_rows"
Cohesion: 0.14
Nodes (18): t_crit(), _add_comparison(), _anova_rows(), augmented_rbd(), crd(), pooled_rbd(), entries: list of (source, df, ss, error_tuple|None) where error_tuple=(ms_err, d, Split-split plot with main plots in RBD (Gomez & Gomez 1984, ch. 3).     Rows = (+10 more)

### Community 15 - "export"
Cohesion: 0.19
Nodes (13): analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to (+5 more)

### Community 16 - "compare.py"
Cohesion: 0.12
Nodes (28): _absorb(), compare_means(), critical_values(), _dunnett_crit(), letter_groups(), _letters_for(), letters_from_significance(), _pairwise_significance() (+20 more)

### Community 17 - "fileio.py"
Cohesion: 0.15
Nodes (21): _as_number(), _cell_text(), _decode(), export_xlsx(), _is_number(), _number_format(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results. (+13 more)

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
Cohesion: 0.22
Nodes (10): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+2 more)

### Community 22 - "multichar.py"
Cohesion: 0.39
Nodes (7): identify(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role(), _split()

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 24 - "multivariate.py"
Cohesion: 0.25
Nodes (10): _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., traits: one genotypes x replications matrix per character (RBD). (+2 more)

### Community 25 - "test_api_smoke.py"
Cohesion: 0.31
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 26 - "test_reference_basic.py"
Cohesion: 0.12
Nodes (18): chi_goodness(), transform(), grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p() (+10 more)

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

### Community 31 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 34 - "designs.py"
Cohesion: 0.15
Nodes (27): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, factorial(), _factorial_ss(), _iterate_missing(), latin_square(), _ls_fit(), _missing_cells() (+19 more)

### Community 35 - "catalog"
Cohesion: 0.33
Nodes (6): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), test_every_field_has_an_explanation()

### Community 36 - "test_engine.py"
Cohesion: 0.18
Nodes (12): matrix: rows = treatments, columns = replications (blocks)., rbd(), long_rbd(), parametrize, Cross-checks the engine against statsmodels / scipy reference implementations., test_fmt_keeps_precision(), test_latin_square(), test_line_tester_effects_sum_to_zero() (+4 more)

### Community 37 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 39 - "test_longform.py"
Cohesion: 0.25
Nodes (16): convert(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots(), test_convert_opstat_grid() (+8 more)

### Community 40 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (16): diallel(), _diallel_cells(), Ordered (i, j) cells (0-based) that the method requires., Griffing's (1956) diallel analysis, Model I (fixed), with entries in an RBD., _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co (+8 more)

### Community 41 - "Result"
Cohesion: 0.14
Nodes (7): descriptive(), columns: each inner list is one variable., A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use., Result

### Community 42 - "test_reference_designs.py"
Cohesion: 0.37
Nodes (12): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_latin_square_se_cd(), test_rbd_se_cd_and_relative_efficiency() (+4 more)

### Community 43 - "convert.py"
Cohesion: 0.35
Nodes (10): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), Convert data in any of the usual layouts into the standard data sheet (one row p, The plots and the layout they were read in. (+2 more)

### Community 44 - "parse"
Cohesion: 0.27
Nodes (9): _is_rep_heading(), _natural(), parse(), The standard data sheet: one row per plot — factor columns, a Replication column, Return the plots if `text` is a long-format sheet with label columns, else None, Replication', 'Rep.', 'Block' ... but not 'R1' (a replication's own column in a, _split(), test_numeric_levels_left_of_replication_are_labels() (+1 more)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "test_inputs.py"
Cohesion: 0.23
Nodes (14): explain_error(), The message shown to the user for a failed analysis., parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table(), test_errors_name_the_field_or_cell(), test_heading_row_names_columns() (+6 more)

### Community 47 - "data_sheet_xlsx"
Cohesion: 0.50
Nodes (4): data_sheet_xlsx(), The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, The standard data sheet with a worked example (or headings only) and the filling, template()

## Knowledge Gaps
- **32 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+27 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_advanced.py`, `test_realdata.py`, `labels`, `split_plot`, `test_planning.py`, `modules.py`, `sig_mark`, `genetics.py`, `_anova_rows`, `compare.py`, `fileio.py`, `common.py`, `breeding.py`, `multichar.py`, `multivariate.py`, `test_reference_basic.py`, `probit.py`, `designs.py`, `test_engine.py`, `test_longform.py`, `test_reference_genetics.py`, `convert.py`, `test_inputs.py`?**
  _High betweenness centrality (0.150) - this node is a cross-community bridge._
- **Why does `sig_mark()` connect `sig_mark` to `test_advanced.py`, `designs.py`, `labels`, `test_reference_genetics.py`, `test_planning.py`, `genetics.py`, `_anova_rows`, `test_inputs.py`, `compare.py`, `common.py`, `breeding.py`, `multichar.py`, `multivariate.py`, `test_reference_basic.py`, `probit.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Why does `load()` connect `test_realdata.py` to `test_planning.py`, `test_advanced.py`, `sig_mark`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _32 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.051389535786368574 - nodes in this community are weakly interconnected._
- **Should `test_advanced.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06116700201207243 - nodes in this community are weakly interconnected._