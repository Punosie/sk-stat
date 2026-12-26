# Graph Report - v080  (2026-12-26)

## Corpus Check
- 118 files · ~269,837 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2549 nodes · 6329 edges · 136 communities (114 shown, 22 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 80 edges (avg confidence: 0.6)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `08994b06`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_ammi.py
- thesis.py
- test_realdata.py
- test_ui.py
- run
- Content
- server.py
- tests/test_writeup.py
- modules.py
- test_docx_export.py
- Pages
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- test_contrasts.py
- esc
- test_data_grid.py
- test_lattice.py
- contrasts.py
- make_icons.py
- test_tooltips.py
- regions
- test_covariance.py
- Example
- bind
- SK Stat — notes for Claude
- e2e/conftest.py
- test_wizard_examples.py
- test_thesis_sheet.py
- indexnow.py
- pull_request_template.md
- route
- ammi
- _run
- export_xlsx
- test_seo.py
- test_share_nav.py
- load
- drawCharts
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- analyze
- test_advanced.py
- SK Stat: full site audit (live v0.5.8)
- run
- toast
- render
- tests/test_assumptions.py
- test_char_tabs.py
- test_inputs.py
- test_experience.py
- common.py
- e2e/test_writeup.py
- _Markdown
- AgentDocs
- survival
- tsv
- test_celebrations.py
- test_tables_charts.py
- srange_ppf
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- convert.py
- test_review_fixes.py
- test_ns_cd.py
- test_numeric_stability.py
- lighthouse_summary.py
- designs.py
- test_planning.py
- longform.py
- test_audit_dec2026.py
- _ss_gomez
- webmcp.js
- test_multichar_grid.py
- McpServer
- Result
- _ld_blocks
- _description
- _sitemap_paths
- test_input_fixes_v080.py
- is_rep_heading
- test_api_smoke.py
- probit.py
- missing_rbd
- test_label_matching.py
- writeup_methods.py
- strip_headings
- _names
- parse
- test_writeup_methods.py
- combine
- agent_discovery.py
- test_results_position.py
- test_engine.py
- two_way_anova
- _number_labels
- prism.py
- test_input_guards_v080.py
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- sig_mark
- test_redesign.py
- alpha_design
- _by_label
- response_surface
- test_audit_fixes.py
- reject_non_finite
- grubbs
- copyAll
- _load_env
- _parts
- _ragged_cols
- test_names_starting_with_equals_stay_text_in_excel
- attachNesting
- normalise_grid
- build
- _dunnett_crit
- test_wrong_number_of_names_is_an_error
- test_cell_names_count_the_heading_row_and_label_column
- seo_content.py
- test_ragged_rows_without_a_majority_list_the_counts
- test_stray_word_in_a_headed_sheet_is_named_not_dropped
- test_every_example_runs_cleanly
- test_analytics_is_on_every_page_and_never_sends_the_fragment
- test_api_docs_pages_are_off_but_schema_stays
- test_raw_legal_fragments_are_not_served
- test_feedback_sent_too_fast_is_dropped_quietly
- test_feedback_has_a_ceiling_per_instance
- test_means_are_not_separated_when_treatment_f_is_not_significant

## God Nodes (most connected - your core abstractions)
1. `Result` - 101 edges
2. `bind()` - 73 edges
3. `load()` - 61 edges
4. `Example` - 50 edges
5. `tsv()` - 48 edges
6. `parse()` - 46 edges
7. `sig_mark()` - 43 edges
8. `esc()` - 43 edges
9. `labels()` - 36 edges
10. `build()` - 36 edges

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

## Communities (136 total, 22 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.06
Nodes (52): alignColumns(), AUTO_COUNTS, b64urlDecode(), b64urlEncode(), bindPlan(), blobToB64(), chartImages(), confirmShareOnce() (+44 more)

### Community 1 - "test_ammi.py"
Cohesion: 0.14
Nodes (24): blocks(), data_ge(), made_up(), plrv(), parametrize, AMMI and GGE biplot, against published R output (agricolae, metan) and independe, Eigenvalues and vectors of the interaction residuals' cross product, residuals f, A made-up trial of the same size as data_ge: 10 genotypes x 14 environments x 3 (+16 more)

### Community 2 - "thesis.py"
Cohesion: 0.12
Nodes (19): _char_names(), Plots, ndarray, The same plots with only value column i., Combinations x replications of the (single) value column., _append(), character_blocks(), _complete() (+11 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.13
Nodes (49): cell(), groups(), letters_consistent(), {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table(), analyze(), anova() (+41 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (43): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+35 more)

### Community 5 - "run"
Cohesion: 0.17
Nodes (12): M1: ten unadjusted t-tests appeared by default, even after a non-significant F., M2: n = 2 gave r = 1 with 'r at 5% = nan'; a constant column gave blank r., M3: fractional 'counts' were accepted silently., E2: n = 1 t-test and an all-zero chi-square table gave blank results., L1 for the one-factor designs: identical treatment means in every block give F p, run(), test_chi_square_warns_about_non_counts(), test_correlation_refuses_two_rows_and_constant_columns() (+4 more)

### Community 6 - "Content"
Cohesion: 0.17
Nodes (9): clean_qa(), Content, _list(), plain(), Path, _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p (+1 more)

### Community 7 - "server.py"
Cohesion: 0.05
Nodes (72): Markdown lines for llms.txt: the site pages that are not analyses., analyses_index(), analyses_section(), analysis_page(), _analytics_stub(), bing_verification(), canonical_host(), cdn_cache() (+64 more)

### Community 8 - "tests/test_writeup.py"
Cohesion: 0.25
Nodes (14): displayed(), numbers_quoted(), parametrize, The thesis write-up is templated from the result's own tables: every number it q, Every table cell as the table shows it, plus the numeric pieces inside strings (, results_text(), run(), test_at_par_follows_the_grouping_letters() (+6 more)

### Community 9 - "modules.py"
Cohesion: 0.09
Nodes (21): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _cols(), _control(), _diallel_entries(), _opt_num() (+13 more)

### Community 10 - "test_docx_export.py"
Cohesion: 0.11
Nodes (27): _border(), export_docx(), _need(), _one_table(), _p(), _parts(), _picture(), _png_size() (+19 more)

### Community 11 - "Pages"
Cohesion: 0.07
Nodes (24): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one (+16 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.14
Nodes (34): _at_par(), build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means() (+26 more)

### Community 14 - "_fit_title"
Cohesion: 0.36
Nodes (9): _fit_title(), _font(), Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /anal, axes: weight for Source Sans 3; weight and width for Anek Latin, in the order th, The largest size at which the title fits in three lines (shortened with an ellip, render(), _wrap(), FreeTypeFont (+1 more)

### Community 15 - "test_agent_ready.py"
Cohesion: 0.17
Nodes (6): _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api()

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "test_contrasts.py"
Cohesion: 0.10
Nodes (32): cases(), check_dunnett(), close(), frame(), p_dunnett(), parametrize, Dunnett's test, treatment contrasts and dose trends against independent referenc, Two-sided adjusted p: adaptive quadrature over the error SD, trapezium rule over (+24 more)

### Community 18 - "esc"
Cohesion: 0.20
Nodes (23): angle(), biplotSVG(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML() (+15 more)

### Community 19 - "test_data_grid.py"
Cohesion: 0.18
Nodes (27): box(), cell(), grid(), paste(), fixture, The table of cells over the data box: the box stays the source of truth, byte fo, Open an analysis with the table showing., Retype one cell with its own value in every example: the server must read the re (+19 more)

### Community 20 - "test_lattice.py"
Cohesion: 0.12
Nodes (35): alpha_lattice(), fit(), _layout(), Names and index arrays of the plots, after checking that the design can be analy, All numbers of the analysis, unrounded., records: (replication, block, genotype, value), one per plot., frame(), gls() (+27 more)

### Community 21 - "contrasts.py"
Cohesion: 0.08
Nodes (35): is_p_column(), The analyses write 'p'; a capital P alone is phosphorus, a variable of the user., _anova_table(), check_names(), _contrast(), contrasts(), dose_trend(), dunnett() (+27 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.28
Nodes (12): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., Wait for scrolling to stop: a scroll hides the tooltip, and its event arrives a, settle(), test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details() (+4 more)

### Community 25 - "test_covariance.py"
Cohesion: 0.12
Nodes (30): ndarray, Mauchly's test and the epsilons from S = C·SSP·C' (C: orthonormal contrasts amon, Treatments on plots, every plot measured at each time (columns of d.Y)., repeated_measures(), sphericity(), ancova(), close(), one_group() (+22 more)

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "bind"
Cohesion: 0.14
Nodes (36): assumptionFix(), backupDraft(), backupKey(), bind(), carryTo(), choosePick(), clearAll(), closePicks() (+28 more)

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

### Community 34 - "route"
Cohesion: 0.23
Nodes (16): buildNav(), groupSlug(), hasExample(), hashParam(), hashShare(), moduleCard(), openNav(), recentStamp() (+8 more)

### Community 35 - "ammi"
Cohesion: 0.25
Nodes (14): ammi(), _blocks(), _enough(), _env_names(), gge(), _hull(), ndarray, Multi-environment trials: AMMI (additive main effects and multiplicative interac (+6 more)

### Community 36 - "_run"
Cohesion: 0.15
Nodes (19): analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to (+11 more)

### Community 37 - "export_xlsx"
Cohesion: 0.27
Nodes (12): export_xlsx(), _number_format(), Number format that keeps the decimals of a cell already rounded for display ('25, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, _text_format(), Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports() (+4 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "load"
Cohesion: 0.14
Nodes (24): load(), Helpers shared by the API tests: bundled datasets and reading result tables., anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long(), test_augmented_design_kling_matches_ols() (+16 more)

### Community 41 - "drawCharts"
Cohesion: 0.19
Nodes (14): afterPrint(), applyTheme(), beforePrint(), bindNavResizer(), chartWidth(), cycleTheme(), drawCharts(), init() (+6 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.33
Nodes (13): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_crd_unequal_replication_pairwise_cd(), test_latin_square_se_cd() (+5 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "analyze"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "test_advanced.py"
Cohesion: 0.13
Nodes (34): dunnett_cdf(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg() (+26 more)

### Community 47 - "SK Stat: full site audit (live v0.5.8)"
Cohesion: 0.15
Nodes (12): 1. Security and availability, 2. Logic bugs, 3. Maths and statistical presentation, 4. UX journey, 5. UI bugs, 6. Edge cases not handled, 7. Legal, 8. General overview (UI/UX and theme) (+4 more)

### Community 48 - "run"
Cohesion: 0.18
Nodes (13): announce(), colLetter(), dataPreview(), errorBox(), errorButtons(), namedCell(), previewError(), queueDataPreview() (+5 more)

### Community 49 - "toast"
Cohesion: 0.24
Nodes (14): download(), downloadChart(), downloadCSV(), downloadDOCX(), downloadSheet(), downloadXLSX(), exportToast(), fileStem() (+6 more)

### Community 50 - "render"
Cohesion: 0.09
Nodes (35): alignNum(), animateCharts(), cellClass(), cellMap(), columnDecimals(), decimals(), enter(), exportFile() (+27 more)

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.13
Nodes (30): compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), tukey_nonadditivity() (+22 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.08
Nodes (44): _as_number(), _cell_text(), _check_xlsx_zip(), data_sheet_xlsx(), _decode(), _is_number(), _neutralise_formulas(), parse_upload() (+36 more)

### Community 54 - "test_experience.py"
Cohesion: 0.23
Nodes (12): analyse(), open_module(), parametrize, v0.7.0: example label, summary card, preview, decimals, Word export, and shorter, test_decimals_change_tables_summary_and_exports_not_p(), test_example_is_labelled_until_own_data_arrives(), test_leaving_for_a_menu_page_right_after_typing_is_quiet(), test_p_value_matrices_and_transformed_data_are_never_shortened() (+4 more)

### Community 55 - "common.py"
Cohesion: 0.06
Nodes (65): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), Cd, cell_ref() (+57 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.36
Nodes (6): _open(), parametrize, The Write-up button: draft thesis text appears under the results header and copi, test_equation_keeps_its_digits_with_two_decimals(), test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers(), test_writeup_of_the_newer_analyses()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "survival"
Cohesion: 0.14
Nodes (12): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, fisher_exact(), _km(), Significance summary: ns, *, **, ***, ****., records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox), stars(), survival() (+4 more)

### Community 60 - "tsv"
Cohesion: 0.23
Nodes (21): convert(), tsv(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots() (+13 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.12
Nodes (29): open_module(), v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-, test_d1_share_note_shows_once(), test_d2_drafts_section_only_with_drafts(), test_u2_analyse_closes_the_example_toast(), test_u3_tabs_come_first_and_section_links_follow_the_tab(), test_u5_check_on_example_data_is_amber_with_clear_example(), check_scale() (+21 more)

### Community 63 - "srange_ppf"
Cohesion: 0.22
Nodes (10): _range_cdf(), P(range of k iid N(0,1) < w) for an array of w., Quantile of the studentized range distribution (cached across requests)., _s_nodes(), srange_cdf(), srange_ppf(), _pairwise(), All-pairs multiple comparisons with pooled variance. Returns (rows, number of co (+2 more)

### Community 64 - "parametrize"
Cohesion: 0.20
Nodes (10): parametrize, Ahrefs: 'article page missing Article schema' and 'missing machine-readable date, test_analysis_page_links_to_example_and_wizard(), test_article_pages_have_article_schema_and_dates(), test_bing_verification_file_answers_on_every_host(), test_content_pages_have_their_own_share_image(), test_every_page_has_the_grouped_footer(), test_fonts_preloaded_to_avoid_layout_shift() (+2 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.57
Nodes (6): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_pooled_offers_no_fix_that_would_lose_its_environments(), test_rbd_example_shows_assumption_checks()

### Community 67 - "convert.py"
Cohesion: 0.35
Nodes (10): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), Convert data in any of the usual layouts into the standard data sheet (one row p, The plots and the layout they were read in. (+2 more)

### Community 68 - "test_review_fixes.py"
Cohesion: 0.26
Nodes (13): _anova_result(), methods(), Regression tests for the v0.4 review findings: write-up design wording and facto, run(), test_assumption_note_says_where_levene_and_bartlett_are_computed(), test_environment_is_the_season_column_not_local_check(), test_factor_named_row_spacing_is_reported(), test_factorial_crd_and_rbd_are_named_correctly() (+5 more)

### Community 69 - "test_ns_cd.py"
Cohesion: 0.06
Nodes (68): _code_parts(), V1S1N2', 'V1 x S1 x N2', 'V1-S1-N2' -> [('V', '1'), ('S', '1'), ('N', '2')]; Non, The factors behind a single column of run-together treatment codes (V1S1N1, V1S1, split_codes(), dose_response(), Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_ec50_interval_from_the_analytic_jacobian(), test_missing_concentration_is_not_a_zero_dose() (+60 more)

### Community 70 - "test_numeric_stability.py"
Cohesion: 0.20
Nodes (15): defaults(), invariant_cells(), moved(), parametrize, Sums of squares must not depend on where the data sit on the number line: adding, NIST StRD Longley (higher difficulty): certified coefficients and residual stand, Perfectly additive data must be reported as such, not analysed with rounding noi, NIST StRD SmLs07 idea: nine digits in common (1e12 + small differences) defeat Σ (+7 more)

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "designs.py"
Cohesion: 0.07
Nodes (76): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the (pooled) ANO, centred(), ndarray, Y minus its mean. Sums of squares do not change when a constant is taken off eve, cd_note(), compare_means(), letter_groups() (+68 more)

### Community 73 - "test_planning.py"
Cohesion: 0.15
Nodes (21): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), test_layout_is_reproducible_and_explains_bad_sizes(), _book() (+13 more)

### Community 75 - "longform.py"
Cohesion: 0.10
Nodes (19): _check_gxe(), Grids of genotypes by replications or environments: stop when something in them, _balanced(), _cell(), _col_letter(), _fmt(), _holds_rep_codes(), _is_num() (+11 more)

### Community 76 - "test_audit_dec2026.py"
Cohesion: 0.09
Nodes (32): _check_x(), ndarray, Plain error when an X is constant or an exact combination of the X variables bef, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), _box_max(), _notes(), parametrize (+24 more)

### Community 77 - "_ss_gomez"
Cohesion: 0.15
Nodes (16): (Ea, Eb, Ec), (dfa, dfb, dfc) from a statsmodels type-I ANOVA of the split-split, shift: added to one cell. It leaves every error term as it is and can make N x M, Unrounded rows of the Tukey letters table and the pairwise table of one slice., Balanced data with Ea > Eb > Ec: REML variance components equal the ANOVA estima, Gomez data have Eb < Ec, i.e. a negative ANOVA estimate of the sub-plot variance, _simulate_split_split(), _splitsplit_rows(), _ss_errors() (+8 more)

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.06
Nodes (52): _bars(), esc(), example(), group_slug(), _hex(), home_html(), _lum(), _plan() (+44 more)

### Community 80 - "McpServer"
Cohesion: 0.24
Nodes (7): _add_vary(), _describe(), McpServer, _rpc_error(), _text(), JSONResponse, Response

### Community 81 - "Result"
Cohesion: 0.06
Nodes (44): _check_counts(), chi_contingency(), chi_goodness(), correlation(), descriptive(), _need(), _not_constant(), _r_crit() (+36 more)

### Community 82 - "_ld_blocks"
Cohesion: 0.38
Nodes (7): _ld_blocks(), test_comparison_pages_state_independence_and_limits(), test_every_seo_page_has_organization_website_and_breadcrumbs(), test_glossary_has_defined_terms_and_anchors(), test_guide_page_structure(), test_guides_have_dated_structured_data_and_visible_faq(), _text()

### Community 84 - "_description"
Cohesion: 0.53
Nodes (6): _description(), test_analysis_page_title_and_description_lengths(), test_home_head(), test_index_faq_and_section_titles(), test_sitemap_lists_new_pages_and_every_url_is_a_good_page(), _title()

### Community 85 - "_sitemap_paths"
Cohesion: 0.20
Nodes (10): The site never links the owner's GitHub (third-party attributions on /licenses p, Every sitemap page is linked from at least one other page (the footer, the home, Ahrefs 'page has links to redirect': link to the final address, not one that ans, Ahrefs: 'page has only one dofollow incoming internal link' (footer links aside,, _sitemap_paths(), test_every_page_has_at_least_two_internal_links_in(), test_internal_links_resolve(), test_no_links_to_known_redirects() (+2 more)

### Community 86 - "test_input_fixes_v080.py"
Cohesion: 0.20
Nodes (23): anova(), lines(), notes(), parametrize, Input reading behind the v0.8.0 analyses: dose columns, level numbers, infinite, run(), tables(), test_a_repeated_treatment_name_is_named() (+15 more)

### Community 87 - "is_rep_heading"
Cohesion: 0.17
Nodes (17): _numeric_block(), Strip a heading row and leading label columns; return (values, row labels, headi, Rows of (replication, block, genotype, value ...) -> the character names, one li, read_plots(), _role(), is_name_heading(), is_rep_heading(), is_serial_heading() (+9 more)

### Community 88 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 89 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 90 - "missing_rbd"
Cohesion: 0.22
Nodes (16): _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), _pairwise_sed(), ndarray, Least squares on an additive model with the given factors. Returns SSE, X and th (+8 more)

### Community 91 - "test_label_matching.py"
Cohesion: 0.16
Nodes (31): block(), coded_sheet(), ex(), grid(), notes(), parametrize, Pasted rows are matched by their labels, never by position when the labels say o, run() (+23 more)

### Community 92 - "writeup_methods.py"
Cohesion: 0.19
Nodes (30): _ammi(), _ancova(), _anova(), _cd(), _contrasts(), _cv(), _differed(), _dunnett() (+22 more)

### Community 93 - "strip_headings"
Cohesion: 0.18
Nodes (12): _accept_headings(), _codes(), heading_row(), _numeric_cell(), Is a first row that holds numbers a heading ("Trt, 1, 2, 3") or the first treatm, Distinct whole numbers: row codes rather than measurements., Two groups headed "Treatment, Control" hold measurements, not codes: codes run o, Remove a heading row and a label column from pasted data, block by block (blocks (+4 more)

### Community 94 - "_names"
Cohesion: 0.13
Nodes (18): _factor_names(), _gge(), _groups(), _label_grid(), _names(), _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, One list of observations per treatment (combination); missing plots dropped. (+10 more)

### Community 95 - "parse"
Cohesion: 0.16
Nodes (29): parse(), Return the plots if `text` is a long-format sheet with label columns, else None, identify(), _natural(), _num(), Return (Y with shape k x t x r, character names, treatment names, description)., _split(), check() (+21 more)

### Community 96 - "test_writeup_methods.py"
Cohesion: 0.21
Nodes (28): group_labels(), yzA' -> {y, z, A}; 'Za1' -> {Z, a1}, check(), fields(), methods(), parametrize, Write-ups of Dunnett, contrasts, dose trend, ANCOVA, repeated measures, alpha la, Numbers and citations of one write-up. (+20 more)

### Community 97 - "combine"
Cohesion: 0.25
Nodes (8): _augmented(), _lattice(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Augmented design: one plot per row as block, entry, then one value per character, _records_multi(), combine(), One report from per-character results: headings are prefixed with the character.

### Community 98 - "agent_discovery.py"
Cohesion: 0.28
Nodes (8): install(), prefers_markdown(), _q_values(), Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown(), FastAPI

### Community 99 - "test_results_position.py"
Cohesion: 0.33
Nodes (3): parametrize, Where the page lands after Analyse, the first help line, and the size of the inf, test_results_title_lands_below_the_top_bar()

### Community 100 - "test_engine.py"
Cohesion: 0.09
Nodes (26): fmt(), fmt_p(), _is_sig_column(), Any, p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col, The page can show 2 or 3 decimals, made from the 4 it is sent. A value sent as 1, Attach raw (unformatted) numbers for tests / downstream use. (+18 more)

### Community 101 - "two_way_anova"
Cohesion: 0.16
Nodes (14): _effect_coding(), _mean_sd(), ndarray, mean ± SD (n)'; a single value has no SD., Grouped table: rows = levels of factor A; columns = levels of factor B, each wit, _sse(), two_way_anova(), test_two_way_anova_toothgrowth_matches_r() (+6 more)

### Community 102 - "_number_labels"
Cohesion: 0.14
Nodes (18): _character_blocks(), _character_name(), _is_number(), _missing_matrix(), _name_repeated_rows(), _number_labels(), _per_character(), Pasted text split at blank lines: a list of blocks, each a list of its lines. (+10 more)

### Community 103 - "prism.py"
Cohesion: 0.15
Nodes (17): _4pl(), _4pl_jacobian(), _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _err(), _fit_4pl() (+9 more)

### Community 104 - "test_input_guards_v080.py"
Cohesion: 0.22
Nodes (22): example(), grids(), plots(), parametrize, Pasted layouts that used to give plausible but wrong answers in the lattice, AMM, rows(), run(), test_a_typing_error_in_the_first_plot_is_reported() (+14 more)

### Community 107 - "sig_mark"
Cohesion: 0.06
Nodes (63): _path_run(), paired_diff(), x − y without rounding noise: 4.6 − 4.8 and 6.0 − 6.2 differ in the 16th digit,, labels(), n names: the ones given, or prefix1, prefix2 ... when none are given. A list of, sig_mark(), _components(), diallel() (+55 more)

### Community 108 - "test_redesign.py"
Cohesion: 0.26
Nodes (10): open_module(), The redesigned flow: field plan, start page, menu, steps and the order of the re, run(), test_a_closed_section_stays_closed_when_another_opens(), test_analyses_link_goes_to_the_full_list(), test_answer_then_disclaimer_then_tables_in_reading_order(), test_menu_opens_where_you_are_and_can_be_closed(), test_print_shows_the_disclaimer_and_no_controls() (+2 more)

### Community 109 - "alpha_design"
Cohesion: 0.15
Nodes (15): alpha_design(), concurrence(), efficiency_factor(), fewest_meetings(), _field(), ndarray, The ratio block variance / error variance with the largest restricted likelihood, Addition and multiplication tables of the field with q elements, or None when q (+7 more)

### Community 110 - "_by_label"
Cohesion: 0.20
Nodes (11): _by_label(), _counts(), _crosses(), _generations(), _gma(), _lxt_parents(), _num(), Rows put in `order` by their labels; rows without labels are taken as pasted. (+3 more)

### Community 111 - "response_surface"
Cohesion: 0.19
Nodes (12): _box_max(), _design(), _fit(), Response surface methodology for two factors (e.g. N and P fertilizer rates): fu, Maximum of a₀ + a₁z₁ + a₂z₂ + a₁₁z₁² + a₂₂z₂² + a₁₂z₁z₂ on −1 ≤ z ≤ 1, exactly:, rows: x1, x2, y per observation (replicated design points allowed)., response_surface(), test_design_points_that_cannot_support_a_quadratic_are_refused() (+4 more)

### Community 112 - "test_audit_fixes.py"
Cohesion: 0.18
Nodes (9): Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md),, L6: the cards showed 47 analyses under 'Browse all 48 analyses'. The list and it, M1: the Holm-adjusted p of every pairwise t-test equals statsmodels' multipletes, E1: 'nan', 'inf' and 1e308-overflow cells returned HTTP 200 with blank ANOVA and, E3/E4/E5: ';' with decimal commas, tab-separated decimal commas and a trailing t, test_european_and_excel_pastes_are_read(), test_holm_adjustment_matches_statsmodels(), test_home_section_cards_add_up_to_the_total() (+1 more)

### Community 113 - "reject_non_finite"
Cohesion: 0.50
Nodes (4): _finite_only(), Every analysis refuses an infinite or not-a-number value in its data and number, Stop at a cell Python would read as infinite or not-a-number ('inf', '-nan', '1e, reject_non_finite()

### Community 114 - "grubbs"
Cohesion: 0.29
Nodes (7): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 115 - "copyAll"
Cohesion: 0.29
Nodes (7): cellSafe(), copyAll(), copyText(), copyWriteup(), resultTabs(), tableHTML(), tableTSV()

### Community 116 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 118 - "_ragged_cols"
Cohesion: 0.50
Nodes (4): _one_sample(), _ragged_cols(), test(values) of a single sample. '4,17' on every line is a decimal comma here: t, Columns that may have different lengths (blank cells at the bottom).

### Community 119 - "test_names_starting_with_equals_stay_text_in_excel"
Cohesion: 0.67
Nodes (3): _formula_cells(), S1: a treatment name '=HYPERLINK(...)' must not become a live formula in the exp, test_names_starting_with_equals_stay_text_in_excel()

### Community 120 - "attachNesting"
Cohesion: 0.43
Nodes (7): attachNesting(), attachSE(), chartItems(), natural(), reEsc(), sameChar(), splitChar()

### Community 121 - "normalise_grid"
Cohesion: 0.67
Nodes (3): normalise_grid(), Tidy a pasted table before any analysis reads it:     - European Excel: ';' bet, test_thousands_separators_are_not_read_as_decimals()

### Community 122 - "build"
Cohesion: 0.29
Nodes (8): assemble(), build(), _differs(), _parts(), Any, The write-up of one of these analyses; None when the result is of another kind., What is different in the methods of a later character: missing plots, a spherici, The parts every write-up shares: the software and its reference, the draft notic

## Knowledge Gaps
- **59 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_DESC` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `thesis.py`, `test_realdata.py`, `test_docx_export.py`, `test_lattice.py`, `contrasts.py`, `test_covariance.py`, `ammi`, `export_xlsx`, `test_advanced.py`, `tests/test_assumptions.py`, `test_inputs.py`, `common.py`, `survival`, `tsv`, `convert.py`, `test_review_fixes.py`, `test_ns_cd.py`, `designs.py`, `test_planning.py`, `test_audit_dec2026.py`, `probit.py`, `missing_rbd`, `combine`, `test_engine.py`, `two_way_anova`, `prism.py`, `sig_mark`, `response_surface`, `grubbs`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Why does `Content` connect `Content` to `Pages`, `_run`, `server.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `Sig` connect `survival` to `sig_mark`, `prism.py`, `common.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Result` (e.g. with `Trial` and `PlotRows`) actually correct?**
  _`Result` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05805515239477504 - nodes in this community are weakly interconnected._