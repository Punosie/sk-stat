# Graph Report - agent-a866bac3d7d6e24e6  (2026-12-16)

## Corpus Check
- 58 files · ~143,440 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1070 nodes · 2575 edges · 52 communities (50 shown, 2 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 31 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c5b4c678`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_advanced.py
- test_longform.py
- test_realdata.py
- test_ui.py
- nonparametric.py
- test_engine.py
- server.py
- test_planning.py
- modules.py
- Result
- labels
- SK Stat
- Pages
- _anova_rows
- feedback
- compare.py
- fileio.py
- Content
- test_reference_basic.py
- common.py
- prism.py
- make_icons.py
- test_tooltips.py
- multivariate.py
- test_api_smoke.py
- Example
- data_sheet_xlsx
- SK Stat — notes for Claude
- e2e/conftest.py
- test_new_modules.py
- _mtime
- indexnow.py
- pull_request_template.md
- designs.py
- catalog
- multichar.py
- _missing_matrix
- test_seo.py
- _components
- test_reference_genetics.py
- probit.py
- test_reference_designs.py
- test_exports.py
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- test_inputs.py
- strip_headings
- dose_response
- survival
- friedman
- grubbs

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

## Communities (52 total, 2 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (114): afterPrint(), alignColumns(), angle(), animateCharts(), applyTheme(), beforePrint(), bind(), bindNavResizer() (+106 more)

### Community 1 - "test_advanced.py"
Cohesion: 0.17
Nodes (27): fisher_exact(), one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg(), parametrize, Advanced analyses and the quick-paste multi-character module, checked against pu, Unrounded table rows (the browser gets values rounded for display). (+19 more)

### Community 2 - "test_longform.py"
Cohesion: 0.07
Nodes (47): _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block() (+39 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.12
Nodes (56): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+48 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "nonparametric.py"
Cohesion: 0.13
Nodes (23): _clean(), _exact_two_sided(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ, Σ (t³ − t) over groups of tied values. (+15 more)

### Community 6 - "test_engine.py"
Cohesion: 0.12
Nodes (23): compare_means(), critical_values(), letter_groups(), Return a function crit(p) giving the critical difference for two means that, Contiguous-range letter assignment on means sorted in descending order.     Ret, Return rows [name, mean, group] in descending order of mean, plus crit info., Satterthwaite degrees of freedom of sum(w*E) over (weight, error MS, error df) t, Simple-effect comparison of the levels of one factor inside each 'outer' cell. (+15 more)

### Community 7 - "server.py"
Cohesion: 0.09
Nodes (35): Markdown lines for llms.txt: the site pages that are not analyses., analyses_index(), analyses_section(), analysis_page(), canonical_host(), compare_page(), _content_page(), faq_page() (+27 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (25): _cols(), _control(), _counts(), _diallel_entries(), _factor_names(), _groups(), _long(), _names() (+17 more)

### Community 10 - "Result"
Cohesion: 0.11
Nodes (25): chi_contingency(), chi_goodness(), correlation(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), t_one_sample() (+17 more)

### Community 11 - "labels"
Cohesion: 0.18
Nodes (17): descriptive(), columns: each inner list is one variable., eberhart_russell(), envs: either one t x r block per environment (replicated data), or a single geno, f_test(), labels(), genetic_correlations(), genetic_parameters() (+9 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (19): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, ⚙️ Configuration, ✨ Highlights (+11 more)

### Community 13 - "Pages"
Cohesion: 0.12
Nodes (13): Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, Markdown guide for AI assistants (the llms.txt convention): what the site is and (+5 more)

### Community 14 - "_anova_rows"
Cohesion: 0.12
Nodes (24): _add_comparison(), _anova_rows(), crd(), factorial(), latin_square(), pooled_rbd(), matrix: rows = treatments, columns = replications (blocks)., matrix rows = treatment combinations with the FIRST factor varying slowest (+16 more)

### Community 15 - "feedback"
Cohesion: 0.14
Nodes (18): analyze(), AnalyzeRequest, email_configured(), export(), ExportRequest, feedback(), FeedbackRequest, filled_sheet() (+10 more)

### Community 16 - "compare.py"
Cohesion: 0.12
Nodes (22): _absorb(), dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+14 more)

### Community 17 - "fileio.py"
Cohesion: 0.22
Nodes (12): _as_number(), _cell_text(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+4 more)

### Community 18 - "Content"
Cohesion: 0.17
Nodes (9): clean_qa(), Content, _list(), plain(), Path, _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p (+1 more)

### Community 19 - "test_reference_basic.py"
Cohesion: 0.20
Nodes (11): parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p(), test_chigof_matches_scipy(), test_correlation_and_partial_correlation_p_values(), test_grubbs_critical_value_formula_for_various_n(), test_normality_tests_match_scipy() (+3 more)

### Community 20 - "common.py"
Cohesion: 0.15
Nodes (18): Any, cell_ref(), fmt(), fmt_p(), is_p_column(), _is_sig_column(), parse_blocks(), parse_matrix() (+10 more)

### Community 21 - "prism.py"
Cohesion: 0.12
Nodes (24): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _effect_coding(), _err() (+16 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app ru, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 24 - "multivariate.py"
Cohesion: 0.19
Nodes (13): _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., traits: one genotypes x replications matrix per character (RBD). (+5 more)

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

### Community 30 - "test_new_modules.py"
Cohesion: 0.22
Nodes (13): anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long(), test_augmented_design_kling_matches_ols(), test_eberhart_russell_omer_sorghum(), test_generation_mean_scaling_tests_and_models() (+5 more)

### Community 31 - "_mtime"
Cohesion: 0.40
Nodes (5): _load_env(), _mtime(), Path, Newest modification time of the files (or of the files in a folder) a page is bu, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 34 - "designs.py"
Cohesion: 0.15
Nodes (26): t_crit(), augmented_rbd(), _factorial_ss(), _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd() (+18 more)

### Community 35 - "catalog"
Cohesion: 0.29
Nodes (7): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), test_every_field_has_an_explanation(), test_section_meta_covers_every_group()

### Community 36 - "multichar.py"
Cohesion: 0.29
Nodes (10): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description). (+2 more)

### Community 37 - "_missing_matrix"
Cohesion: 0.29
Nodes (7): _missing_matrix(), Augmented design: one plot per row as block, entry, value. A heading row is skip, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c, _records(), _split(), _survival_records()

### Community 38 - "test_seo.py"
Cohesion: 0.10
Nodes (22): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Words people (and AI assistants) search with: other names for each analysis, and, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, _sitemap_paths() (+14 more)

### Community 39 - "_components"
Cohesion: 0.33
Nodes (7): _components(), _griffing(), _mean_products(), ndarray, RBD analysis of covariance between traits X and Y (both t x r). Returns     (MP, Combining-ability analysis on the p x p table of entry means (cells outside the, Return genotypic and phenotypic variance-covariance matrices and error matrix.

### Community 40 - "test_reference_genetics.py"
Cohesion: 0.16
Nodes (17): diallel(), _diallel_cells(), Ordered (i, j) cells (0-based) that the method requires., Griffing's (1956) diallel analysis, Model I (fixed), with entries in an RBD., _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co (+9 more)

### Community 41 - "probit.py"
Cohesion: 0.33
Nodes (6): _fieller(), _fit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x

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
Cohesion: 0.18
Nodes (17): explain_error(), The message shown to the user for a failed analysis., p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table() (+9 more)

### Community 47 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 48 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 49 - "survival"
Cohesion: 0.40
Nodes (5): _km(), records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox), survival(), test_kaplan_meier_and_logrank_aml_match_r(), test_survival_hazard_ratio_ci_uses_exact_normal_quantile()

### Community 50 - "friedman"
Cohesion: 0.50
Nodes (4): friedman(), matrix: rows = treatments, columns = blocks (replications)., test_friedman_rounding_times_matches_r(), test_friedman_chi_p_and_kendall_w()

### Community 51 - "grubbs"
Cohesion: 0.50
Nodes (4): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_grubbs_finds_the_planted_outlier(), test_grubbs_critical_value_and_p()

## Knowledge Gaps
- **37 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+32 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_advanced.py`, `test_longform.py`, `test_realdata.py`, `nonparametric.py`, `test_engine.py`, `test_planning.py`, `modules.py`, `labels`, `_anova_rows`, `common.py`, `prism.py`, `multivariate.py`, `designs.py`, `multichar.py`, `test_reference_genetics.py`, `probit.py`, `test_exports.py`, `test_inputs.py`, `dose_response`, `survival`, `friedman`, `grubbs`?**
  _High betweenness centrality (0.121) - this node is a cross-community bridge._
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
- **Should `test_longform.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06704260651629072 - nodes in this community are weakly interconnected._