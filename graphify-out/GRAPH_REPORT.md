# Graph Report - sk-stat  (2026-12-16)

## Corpus Check
- 76 files · ~165,575 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1390 nodes · 3330 edges · 71 communities (66 shown, 5 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 40 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1a9bb0b0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_longform.py
- missing_latin
- test_realdata.py
- test_ui.py
- test_reference_basic.py
- Content
- server.py
- test_planning.py
- modules.py
- Result
- test_advanced.py
- SK Stat
- build
- multichar.py
- labels
- __init__.py
- parse_matrix
- esc
- compare.py
- prism.py
- run
- make_icons.py
- test_tooltips.py
- regions
- test_api_smoke.py
- Example
- select
- SK Stat — notes for Claude
- e2e/conftest.py
- test_wizard_examples.py
- test_thesis_sheet.py
- indexnow.py
- pull_request_template.md
- showHome
- common.py
- check_text_size
- feedback
- test_seo.py
- test_share_nav.py
- srange_ppf
- bind
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- fileio.py
- test_inputs.py
- test_reference_genetics.py
- test_engine.py
- designs.py
- tests/test_assumptions.py
- test_char_tabs.py
- cycleTheme
- test_exports.py
- stars
- e2e/test_writeup.py
- _missing_matrix
- assumptions.py
- grubbs
- shareLink
- test_celebrations.py
- test_tables_charts.py
- dose_response
- survival
- .llms_lines
- e2e/test_assumptions.py
- catalog
- _load_env
- not_found_handler

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 61 edges
3. `Example` - 50 edges
4. `load()` - 48 edges
5. `tsv()` - 43 edges
6. `sig_mark()` - 39 edges
7. `esc()` - 38 edges
8. `labels()` - 32 edges
9. `open_module()` - 30 edges
10. `build()` - 29 edges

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

## Communities (71 total, 5 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (50): afterPrint(), animateCharts(), attachNesting(), attachSE(), beforePrint(), bindNavResizer(), cellClass(), chartItems() (+42 more)

### Community 1 - "test_longform.py"
Cohesion: 0.05
Nodes (61): _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block() (+53 more)

### Community 2 - "missing_latin"
Cohesion: 0.25
Nodes (14): _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), _pairwise_sed(), ndarray, Latin square with missing plots (NaN cells). (+6 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (76): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+68 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "test_reference_basic.py"
Cohesion: 0.11
Nodes (30): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+22 more)

### Community 6 - "Content"
Cohesion: 0.06
Nodes (26): Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, clean_qa(), Content, _list(), plain(), Path, _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog (+18 more)

### Community 7 - "server.py"
Cohesion: 0.11
Nodes (30): analyses_index(), analyses_section(), analysis_page(), compare_page(), _content_page(), faq_page(), favicon(), google_verification() (+22 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (27): _char_names(), _control(), _counts(), _factor_names(), _groups(), _long(), _names(), _num() (+19 more)

### Community 10 - "Result"
Cohesion: 0.10
Nodes (25): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+17 more)

### Community 11 - "test_advanced.py"
Cohesion: 0.17
Nodes (27): one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg(), parametrize, Advanced analyses and the quick-paste multi-character module, checked against pu, Unrounded table rows (the browser gets values rounded for display)., Independent reference: nested scipy.integrate.quad over chi(df) and the shared c (+19 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.08
Nodes (53): build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means(), _group_tables() (+45 more)

### Community 14 - "multichar.py"
Cohesion: 0.31
Nodes (9): identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role(), _split() (+1 more)

### Community 15 - "labels"
Cohesion: 0.10
Nodes (33): labels(), _components(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters(), _griffing(), _mean_products() (+25 more)

### Community 16 - "__init__.py"
Cohesion: 0.24
Nodes (9): SK Stat statistical engine., _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x (+1 more)

### Community 17 - "parse_matrix"
Cohesion: 0.18
Nodes (12): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix() (+4 more)

### Community 18 - "esc"
Cohesion: 0.15
Nodes (26): alignNum(), angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML() (+18 more)

### Community 19 - "compare.py"
Cohesion: 0.17
Nodes (16): _absorb(), dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), _letters_for(), letters_from_significance(), _range_cdf(), Multiple comparison of means: LSD (C.D.), Duncan's Multiple Range Test, Tukey HS (+8 more)

### Community 20 - "prism.py"
Cohesion: 0.18
Nodes (16): _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _effect_coding(), _err(), ndarray, Advanced analyses with publication graphs: column statistics and normality, outl (+8 more)

### Community 21 - "run"
Cohesion: 0.21
Nodes (12): announce(), errorBox(), errorButtons(), getValues(), httpErrorMessage(), maybeSparkle(), reducedMotion(), run() (+4 more)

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
Cohesion: 0.18
Nodes (25): alignColumns(), assumptionFix(), backupDraft(), backupKey(), carryTo(), clearAll(), colLetter(), defaults() (+17 more)

### Community 28 - "SK Stat — notes for Claude"
Cohesion: 0.33
Nodes (5): graphify, Layout, Rules, Run and test, SK Stat — notes for Claude

### Community 29 - "e2e/conftest.py"
Cohesion: 0.40
Nodes (5): app_page(), live_server(), fixture, Playwright fixtures: run the real app on a free port and fail any test that logs, A page on the app with console errors collected; the test fails if any occur.

### Community 30 - "test_wizard_examples.py"
Cohesion: 0.32
Nodes (4): choose(), Which-test wizard, example links and gallery, and the row-order preview for grid, test_wizard_ranks_path_to_mann_whitney(), test_wizard_rbd_path()

### Community 31 - "test_thesis_sheet.py"
Cohesion: 0.28
Nodes (18): parse_blocks(), Split pasted text into several matrices separated by blank lines., assert_same(), assert_same_table(), _block(), env_sheet(), parametrize, The thesis-set analyses read the one-row-per-plot sheet: every result table must (+10 more)

### Community 34 - "showHome"
Cohesion: 0.16
Nodes (22): buildNav(), enter(), groupSlug(), hasExample(), hashId(), hashParam(), hashShare(), heroArt() (+14 more)

### Community 35 - "common.py"
Cohesion: 0.14
Nodes (20): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), f_test(), fmt() (+12 more)

### Community 36 - "check_text_size"
Cohesion: 0.15
Nodes (17): check_text_size(), Raise a user-facing ValueError when pasted text is larger than SK Stat handles., analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet() (+9 more)

### Community 37 - "feedback"
Cohesion: 0.15
Nodes (17): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), feedback_inbox(), Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er, The visitor's IP behind Vercel's proxy: first x-forwarded-for entry, else x-real (+9 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (22): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, _sitemap_paths(), test_analysis_page_links_to_example_and_wizard() (+14 more)

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "srange_ppf"
Cohesion: 0.18
Nodes (11): _pairwise_significance(), Unequal replication: pairwise LSD, Tukey-Kramer, or Duncan with Kramer's (1956), Quantile of the studentized range distribution (cached across requests)., srange_ppf(), Satterthwaite degrees of freedom of sum(w*E) over (weight, error MS, error df) t, _satterthwaite_df(), _pairwise(), All-pairs multiple comparisons with pooled variance. Returns (rows, number of co (+3 more)

### Community 41 - "bind"
Cohesion: 0.12
Nodes (31): bind(), blobToB64(), choosePick(), closePicks(), copyText(), copyWriteup(), download(), downloadChart() (+23 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.33
Nodes (13): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_crd_unequal_replication_pairwise_cd(), test_latin_square_se_cd() (+5 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "fileio.py"
Cohesion: 0.14
Nodes (19): _as_number(), _cell_text(), _check_xlsx_zip(), data_sheet_xlsx(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results. (+11 more)

### Community 47 - "test_inputs.py"
Cohesion: 0.12
Nodes (27): _accept_headings(), _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks (+19 more)

### Community 48 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (14): line_tester(), Line x Tester analysis in RBD.     crosses: (l*t) x r matrix, rows ordered L1xT, test_line_tester_effects_sum_to_zero(), _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij + (+6 more)

### Community 49 - "test_engine.py"
Cohesion: 0.15
Nodes (14): critical_values(), Return a function crit(p) giving the critical difference for two means that, long_rbd(), Cross-checks the engine against statsmodels / scipy reference implementations., test_crd_unequal_vs_scipy(), test_factorial_three_factor_vs_statsmodels(), test_fmt_keeps_precision(), test_latin_square() (+6 more)

### Community 50 - "designs.py"
Cohesion: 0.10
Nodes (46): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the ANOVA table, clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, t_crit(), compare_means(), letter_groups(), Contiguous-range letter assignment on means sorted in descending order.     Ret (+38 more)

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.31
Nodes (14): assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_constant_data_does_not_crash(), test_crd_checks_match_statsmodels_and_scipy(), test_factorial_checks_match_statsmodels_and_scipy() (+6 more)

### Community 53 - "cycleTheme"
Cohesion: 0.60
Nodes (5): applyTheme(), cycleTheme(), init(), savedTheme(), THEMES

### Community 54 - "test_exports.py"
Cohesion: 0.35
Nodes (10): export_xlsx(), _number_format(), Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports(), test_exported_cells_use_four_decimal_formats_at_every_magnitude(), test_number_formats_keep_significant_digits() (+2 more)

### Community 55 - "stars"
Cohesion: 0.22
Nodes (8): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, fisher_exact(), Significance summary: ns, *, **, ***, ****., stars(), test_fisher_exact_tea_tasting_matches_r(), test_fisher_relative_risk_ci_uses_exact_normal_quantile(), str

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_missing_matrix"
Cohesion: 0.29
Nodes (7): _missing_matrix(), Augmented design: one plot per row as block, entry, value. A heading row is skip, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c, _records(), _split(), _survival_records()

### Community 58 - "assumptions.py"
Cohesion: 0.24
Nodes (9): compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), tukey_nonadditivity() (+1 more)

### Community 59 - "grubbs"
Cohesion: 0.25
Nodes (8): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_grubbs_finds_the_planted_outlier(), NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 60 - "shareLink"
Cohesion: 0.33
Nodes (6): b64urlDecode(), b64urlEncode(), decodeShare(), encodeShare(), pipeBytes(), shareLink()

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.17
Nodes (22): check_scale(), _noise(), open_and_run(), v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a val, A long-format sheet: factor columns, Rep, then one column per character (Yield ~, The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heig, run_sheet(), se_cell() (+14 more)

### Community 63 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 64 - "survival"
Cohesion: 0.40
Nodes (5): _km(), records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox), survival(), test_kaplan_meier_and_logrank_aml_match_r(), test_survival_hazard_ratio_ci_uses_exact_normal_quantile()

### Community 65 - ".llms_lines"
Cohesion: 0.50
Nodes (3): Markdown lines for llms.txt: the site pages that are not analyses., llms_txt(), Short guide to the site for AI assistants (llmstxt.org convention).

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 70 - "catalog"
Cohesion: 0.25
Nodes (8): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), Built once per process. Callers must treat the result as read-only., test_every_field_has_an_explanation(), test_section_meta_covers_every_group()

### Community 71 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 72 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

## Knowledge Gaps
- **44 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+39 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_longform.py`, `missing_latin`, `test_realdata.py`, `test_reference_basic.py`, `test_planning.py`, `modules.py`, `test_advanced.py`, `build`, `multichar.py`, `labels`, `__init__.py`, `prism.py`, `common.py`, `srange_ppf`, `test_inputs.py`, `test_reference_genetics.py`, `designs.py`, `test_exports.py`, `stars`, `assumptions.py`, `grubbs`, `dose_response`, `survival`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Why does `Pages` connect `Content` to `check_text_size`, `server.py`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Why does `parse_blocks()` connect `test_thesis_sheet.py` to `common.py`, `check_text_size`, `modules.py`, `__init__.py`, `parse_matrix`, `test_engine.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _44 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07215686274509804 - nodes in this community are weakly interconnected._
- **Should `test_longform.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05311871227364185 - nodes in this community are weakly interconnected._