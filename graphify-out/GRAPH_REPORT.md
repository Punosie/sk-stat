# Graph Report - redesign  (2026-12-26)

## Corpus Check
- 116 files · ~263,502 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2463 nodes · 6019 edges · 137 communities (114 shown, 23 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 71 edges (avg confidence: 0.61)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c05e6260`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_ammi.py
- thesis.py
- tsv
- test_ui.py
- run
- Content
- server.py
- sphericity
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
- centred
- analyze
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
- fileio.py
- test_longform.py
- test_celebrations.py
- test_tables_charts.py
- srange_ppf
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- convert.py
- catalog
- test_ns_cd.py
- test_numeric_stability.py
- lighthouse_summary.py
- designs.py
- test_planning.py
- parse
- test_audit_dec2026.py
- test_realdata.py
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
- data_sheet_xlsx
- HeadAsGet
- _names
- test_input_reading.py
- parse_matrix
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
- test_reference_genetics.py
- test_redesign.py
- alpha_design
- anova
- response_surface
- test_audit_fixes.py
- sitemap
- grubbs
- copyAll
- .llms_lines
- read_plots
- _ragged_cols
- og_image_png
- attachNesting
- normalise_grid
- test_names_starting_with_equals_stay_text_in_excel
- _dunnett_crit
- test_chi_square_warns_about_non_counts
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
- test_augmented_two_characters_kling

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
10. `table()` - 36 edges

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

## Communities (137 total, 23 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.06
Nodes (52): alignColumns(), AUTO_COUNTS, b64urlDecode(), b64urlEncode(), bindPlan(), blobToB64(), chartImages(), confirmShareOnce() (+44 more)

### Community 1 - "test_ammi.py"
Cohesion: 0.14
Nodes (23): blocks(), data_ge(), made_up(), plrv(), parametrize, AMMI and GGE biplot, against published R output (agricolae, metan) and independe, Eigenvalues and vectors of the interaction residuals' cross product, residuals f, A made-up trial of the same size as data_ge: 10 genotypes x 14 environments x 3 (+15 more)

### Community 2 - "thesis.py"
Cohesion: 0.09
Nodes (22): _char_names(), _cell(), _fmt(), Plots, ndarray, The same plots with only value column i., Columns and rows of the standard data sheet (every label written out; blank = mi, Prism grouped table for two factors: rows = first factor, columns = second facto (+14 more)

### Community 3 - "tsv"
Cohesion: 0.16
Nodes (30): cell(), table(), tsv(), analyze(), _block(), _lxt_frames(), fixture, Run a module in-process and return the result with unrounded table values (rows (+22 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (43): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+35 more)

### Community 5 - "run"
Cohesion: 0.17
Nodes (12): L2: four names for three treatments were silently replaced by T1, T2, T3., M1: ten unadjusted t-tests appeared by default, even after a non-significant F., M2: n = 2 gave r = 1 with 'r at 5% = nan'; a constant column gave blank r., E2: n = 1 t-test and an all-zero chi-square table gave blank results., L1 for the one-factor designs: identical treatment means in every block give F p, run(), test_correlation_refuses_two_rows_and_constant_columns(), test_example_traits_have_genotypic_correlations_below_one() (+4 more)

### Community 6 - "Content"
Cohesion: 0.21
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.06
Nodes (57): analyses_index(), analyses_section(), analysis_page(), _analytics_stub(), bing_verification(), canonical_host(), cdn_cache(), client_ip() (+49 more)

### Community 8 - "sphericity"
Cohesion: 0.50
Nodes (3): ndarray, Mauchly's test and the epsilons from S = C·SSP·C' (C: orthonormal contrasts amon, sphericity()

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (22): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _finite_only(), _opt_num(), _path_run() (+14 more)

### Community 10 - "test_docx_export.py"
Cohesion: 0.11
Nodes (28): _border(), export_docx(), _need(), _one_table(), _p(), _parts(), _picture(), _png_size() (+20 more)

### Community 11 - "Pages"
Cohesion: 0.08
Nodes (22): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one (+14 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.07
Nodes (60): _at_par(), build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means() (+52 more)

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
Cohesion: 0.13
Nodes (31): fit(), All numbers of the analysis, unrounded., frame(), gls(), john(), pair_se(), parametrize, Alpha lattice analysis and layout, against published R output (lme4, agricolae) (+23 more)

### Community 21 - "contrasts.py"
Cohesion: 0.08
Nodes (35): p_words(), p = 0.0123' or 'p < 0.0001'., _anova_table(), check_names(), _contrast(), contrasts(), dose_trend(), dunnett() (+27 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.28
Nodes (12): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., Wait for scrolling to stop: a scroll hides the tooltip, and its event arrives a, settle(), test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details() (+4 more)

### Community 25 - "test_covariance.py"
Cohesion: 0.10
Nodes (34): is_label_heading(), Treatment', 'Genotype', 'Entry No.', 'S. No.' ...: a column under this heading n, _columns_swapped(), _is_plot_heading(), Is the replication in the first column and the treatment in the second? Stops wh, Rows of treatment, replication and values. A heading row names the value columns, read_plots(), check_text_size() (+26 more)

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

### Community 35 - "centred"
Cohesion: 0.14
Nodes (26): ammi(), _blocks(), _enough(), _env_names(), gge(), _hull(), ndarray, Multi-environment trials: AMMI (additive main effects and multiplicative interac (+18 more)

### Community 36 - "analyze"
Cohesion: 0.16
Nodes (18): analyze(), AnalyzeRequest, export(), export_word(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel (+10 more)

### Community 37 - "export_xlsx"
Cohesion: 0.18
Nodes (16): _as_number(), export_xlsx(), _neutralise_formulas(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Number format that keeps the decimals of a cell already rounded for display ('25, Text from the user (treatment names, headings, notes) must never run as a formul, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a (+8 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "load"
Cohesion: 0.13
Nodes (25): pca(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long() (+17 more)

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
Cohesion: 0.16
Nodes (26): compute_checks(), (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), _verdict(), assert_rows(), checks(), expected() (+18 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.15
Nodes (22): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+14 more)

### Community 54 - "test_experience.py"
Cohesion: 0.23
Nodes (12): analyse(), open_module(), parametrize, v0.7.0: example label, summary card, preview, decimals, Word export, and shorter, test_decimals_change_tables_summary_and_exports_not_p(), test_example_is_labelled_until_own_data_arrives(), test_leaving_for_a_menu_page_right_after_typing_is_quiet(), test_p_value_matrices_and_transformed_data_are_never_shortened() (+4 more)

### Community 55 - "common.py"
Cohesion: 0.11
Nodes (24): generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, _z_row(), fmt(), fmt_p(), holm(), is_p_column() (+16 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "fileio.py"
Cohesion: 0.18
Nodes (15): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+7 more)

### Community 60 - "test_longform.py"
Cohesion: 0.22
Nodes (18): convert(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots(), test_convert_legacy_layout_values_act_as_auto() (+10 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.12
Nodes (29): open_module(), v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-, test_d1_share_note_shows_once(), test_d2_drafts_section_only_with_drafts(), test_u2_analyse_closes_the_example_toast(), test_u3_tabs_come_first_and_section_links_follow_the_tab(), test_u5_check_on_example_data_is_amber_with_clear_example(), check_scale() (+21 more)

### Community 63 - "srange_ppf"
Cohesion: 0.18
Nodes (12): _pairwise_significance(), _range_cdf(), Unequal replication: pairwise LSD, Tukey-Kramer, or Duncan with Kramer's (1956), P(range of k iid N(0,1) < w) for an array of w., Quantile of the studentized range distribution (cached across requests)., _s_nodes(), srange_cdf(), srange_ppf() (+4 more)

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

### Community 68 - "catalog"
Cohesion: 0.12
Nodes (24): _bars(), esc(), example(), group_slug(), _hex(), home_html(), _lum(), _plan() (+16 more)

### Community 69 - "test_ns_cd.py"
Cohesion: 0.06
Nodes (69): _code_parts(), V1S1N2', 'V1 x S1 x N2', 'V1-S1-N2' -> [('V', '1'), ('S', '1'), ('N', '2')]; Non, The factors behind a single column of run-together treatment codes (V1S1N1, V1S1, split_codes(), dose_response(), Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_ec50_interval_from_the_analytic_jacobian(), test_missing_concentration_is_not_a_zero_dose() (+61 more)

### Community 70 - "test_numeric_stability.py"
Cohesion: 0.18
Nodes (16): defaults(), invariant_cells(), moved(), parametrize, Sums of squares must not depend on where the data sit on the number line: adding, NIST StRD Longley (higher difficulty): certified coefficients and residual stand, Perfectly additive data must be reported as such, not analysed with rounding noi, NIST StRD SmLs07 idea: nine digits in common (1e12 + small differences) defeat Σ (+8 more)

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "designs.py"
Cohesion: 0.06
Nodes (98): add_assumption_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Insert the 'Assumption checks' table (and its note) right after the (pooled) ANO, tukey_nonadditivity(), Cd, clean_ss() (+90 more)

### Community 73 - "test_planning.py"
Cohesion: 0.15
Nodes (22): fewest_meetings(), A lower bound for the largest number of blocks shared by a pair of treatments, o, field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario() (+14 more)

### Community 75 - "parse"
Cohesion: 0.12
Nodes (23): _check_gxe(), Grids of genotypes by replications or environments: stop when something in them, heading_row(), _numeric_cell(), Is a first row that holds numbers a heading ("Trt, 1, 2, 3") or the first treatm, _balanced(), _col_letter(), _holds_rep_codes() (+15 more)

### Community 76 - "test_audit_dec2026.py"
Cohesion: 0.09
Nodes (32): _check_x(), ndarray, Plain error when an X is constant or an exact combination of the X variables bef, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), _box_max(), _notes(), parametrize (+24 more)

### Community 77 - "test_realdata.py"
Cohesion: 0.16
Nodes (21): _diallel_entries(), _proj_ss(), Validation against real published datasets, run through the HTTP API.  Referen, (Ea, Eb, Ec), (dfa, dfb, dfc) from a statsmodels type-I ANOVA of the split-split, shift: added to one cell. It leaves every error term as it is and can make N x M, Unrounded rows of the Tukey letters table and the pairwise table of one slice., Balanced data with Ea > Eb > Ec: REML variance components equal the ANOVA estima, Gomez data have Eb < Ec, i.e. a negative ANOVA estimate of the sub-plot variance (+13 more)

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.14
Nodes (28): _default(), _diallel_shift(), _fields(), _grid(), parametrize, Several characters in the grid layout (one row per treatment combination, one co, Diallel rows: female, male, then replications; only the replication values chang, The same table with every number moved by `by` (a second, different character); (+20 more)

### Community 80 - "McpServer"
Cohesion: 0.24
Nodes (7): _add_vary(), _describe(), McpServer, _rpc_error(), _text(), JSONResponse, Response

### Community 81 - "Result"
Cohesion: 0.05
Nodes (78): _check_counts(), chi_contingency(), chi_goodness(), correlation(), descriptive(), _need(), _not_constant(), paired_diff() (+70 more)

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
Cohesion: 0.18
Nodes (25): cell_ref(), Excel-style cell name for a 1-based row and column of the pasted data: (3, 2) ->, anova(), lines(), notes(), parametrize, Input reading behind the v0.8.0 analyses: dose columns, level numbers, infinite, run() (+17 more)

### Community 87 - "is_rep_heading"
Cohesion: 0.19
Nodes (15): _numeric_block(), Strip a heading row and leading label columns; return (values, row labels, headi, _role(), is_name_heading(), is_rep_heading(), is_serial_heading(), Words of a heading without a bracketed remark and without No. / code / name; emp, Replication', 'Rep.', 'Block No.' ... as whole words: not 'Reproductive tillers' (+7 more)

### Community 88 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 89 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 90 - "missing_rbd"
Cohesion: 0.16
Nodes (20): _iterate_missing(), _latin_layout(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), natural_key(), _pairwise_sed() (+12 more)

### Community 91 - "test_label_matching.py"
Cohesion: 0.11
Nodes (40): _accept_headings(), _codes(), Distinct whole numbers: row codes rather than measurements., Two groups headed "Treatment, Control" hold measurements, not codes: codes run o, Remove a heading row and a label column from pasted data, block by block (blocks, _row_codes(), strip_headings(), test_strip_headings_per_block() (+32 more)

### Community 92 - "data_sheet_xlsx"
Cohesion: 0.25
Nodes (8): data_sheet_xlsx(), TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = trea, The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, table_layout_example(), The standard data sheet with a worked example (or headings only) and the filling, What the template page shows: the example sheet, the filling rules and the colum, template(), template_info()

### Community 94 - "_names"
Cohesion: 0.13
Nodes (18): _factor_names(), _gge(), _groups(), _label_grid(), _names(), _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, One list of observations per treatment (combination); missing plots dropped. (+10 more)

### Community 95 - "test_input_reading.py"
Cohesion: 0.16
Nodes (26): identify(), _natural(), _num(), Return (Y with shape k x t x r, character names, treatment names, description)., _split(), check(), parametrize, Reading pasted sheets: numeric treatment codes, replication and serial-number co (+18 more)

### Community 96 - "parse_matrix"
Cohesion: 0.13
Nodes (18): _by_label(), _cols(), _counts(), _crosses(), _diallel_entries(), _generations(), _gma(), _lxt_parents() (+10 more)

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
Cohesion: 0.13
Nodes (16): critical_values(), Return a function crit(p) giving the critical difference for two means that, long_rbd(), Cross-checks the engine against statsmodels / scipy reference implementations., test_crd_unequal_vs_scipy(), test_factorial_three_factor_vs_statsmodels(), test_fmt_keeps_precision(), test_latin_square() (+8 more)

### Community 101 - "two_way_anova"
Cohesion: 0.16
Nodes (14): _effect_coding(), _mean_sd(), ndarray, mean ± SD (n)'; a single value has no SD., Grouped table: rows = levels of factor A; columns = levels of factor B, each wit, _sse(), two_way_anova(), test_two_way_anova_toothgrowth_matches_r() (+6 more)

### Community 102 - "_number_labels"
Cohesion: 0.14
Nodes (18): _character_blocks(), _character_name(), _is_number(), _missing_matrix(), _name_repeated_rows(), _number_labels(), _per_character(), Pasted text split at blank lines: a list of blocks, each a list of its lines. (+10 more)

### Community 103 - "prism.py"
Cohesion: 0.08
Nodes (29): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _4pl(), _4pl_jacobian(), _anderson_darling(), _bars_chart(), _clean_groups(), column_stats() (+21 more)

### Community 104 - "test_input_guards_v080.py"
Cohesion: 0.22
Nodes (22): example(), grids(), plots(), parametrize, Pasted layouts that used to give plausible but wrong answers in the lattice, AMM, rows(), run(), test_a_typing_error_in_the_first_plot_is_reported() (+14 more)

### Community 107 - "test_reference_genetics.py"
Cohesion: 0.09
Nodes (30): _components(), genetic_correlations(), genetic_parameters(), _griffing(), _mean_products(), path_analysis(), ndarray, R: full correlation matrix of k variables; the LAST variable is the dependent (e (+22 more)

### Community 108 - "test_redesign.py"
Cohesion: 0.26
Nodes (10): open_module(), The redesigned flow: field plan, start page, menu, steps and the order of the re, run(), test_a_closed_section_stays_closed_when_another_opens(), test_analyses_link_goes_to_the_full_list(), test_answer_then_disclaimer_then_tables_in_reading_order(), test_menu_opens_where_you_are_and_can_be_closed(), test_print_shows_the_disclaimer_and_no_controls() (+2 more)

### Community 109 - "alpha_design"
Cohesion: 0.20
Nodes (11): alpha_design(), concurrence(), efficiency_factor(), _field(), ndarray, The ratio block variance / error variance with the largest restricted likelihood, Addition and multiplication tables of the field with q elements, or None when q, How often each pair of treatments shares a block (diagonal: replications). (+3 more)

### Community 110 - "anova"
Cohesion: 0.29
Nodes (14): groups(), letters_consistent(), {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., anova(), _pg_cols(), parametrize, test_crd_anova_and_tukey() (+6 more)

### Community 111 - "response_surface"
Cohesion: 0.19
Nodes (12): _box_max(), _design(), _fit(), Response surface methodology for two factors (e.g. N and P fertilizer rates): fu, Maximum of a₀ + a₁z₁ + a₂z₂ + a₁₁z₁² + a₂₂z₂² + a₁₂z₁z₂ on −1 ≤ z ≤ 1, exactly:, rows: x1, x2, y per observation (replicated design points allowed)., response_surface(), test_design_points_that_cannot_support_a_quadratic_are_refused() (+4 more)

### Community 112 - "test_audit_fixes.py"
Cohesion: 0.18
Nodes (9): Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md),, L6: the cards showed 47 analyses under 'Browse all 48 analyses'. The list and it, M1: the Holm-adjusted p of every pairwise t-test equals statsmodels' multipletes, E1: 'nan', 'inf' and 1e308-overflow cells returned HTTP 200 with blank ANOVA and, E3/E4/E5: ';' with decimal commas, tab-separated decimal commas and a trailing t, test_european_and_excel_pastes_are_read(), test_holm_adjustment_matches_statsmodels(), test_home_section_cards_add_up_to_the_total() (+1 more)

### Community 113 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 114 - "grubbs"
Cohesion: 0.29
Nodes (7): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 115 - "copyAll"
Cohesion: 0.29
Nodes (7): cellSafe(), copyAll(), copyText(), copyWriteup(), resultTabs(), tableHTML(), tableTSV()

### Community 116 - ".llms_lines"
Cohesion: 0.40
Nodes (4): Markdown lines for llms.txt: the site pages that are not analyses., llms_full_txt(), llms_txt(), Short guide to the site for AI assistants (llmstxt.org convention).

### Community 117 - "read_plots"
Cohesion: 0.25
Nodes (8): _layout(), _parts(), Connected parts of the graph with nodes 0 ... n-1., Names and index arrays of the plots, after checking that the design can be analy, Rows of (replication, block, genotype, value ...) -> the character names, one li, read_plots(), test_reading_the_sheet(), Record

### Community 118 - "_ragged_cols"
Cohesion: 0.50
Nodes (4): _one_sample(), _ragged_cols(), test(values) of a single sample. '4,17' on every line is a decimal comma here: t, Columns that may have different lengths (blank cells at the bottom).

### Community 119 - "og_image_png"
Cohesion: 0.50
Nodes (4): og_image_png(), The share-preview image of one content page (/og/analyses/rbd.png for /analyses/, Render a content page once so that its title is known (Pages._page records it)., _render_for_og()

### Community 120 - "attachNesting"
Cohesion: 0.43
Nodes (7): attachNesting(), attachSE(), chartItems(), natural(), reEsc(), sameChar(), splitChar()

### Community 121 - "normalise_grid"
Cohesion: 0.67
Nodes (3): normalise_grid(), Tidy a pasted table before any analysis reads it:     - European Excel: ';' bet, test_thousands_separators_are_not_read_as_decimals()

### Community 122 - "test_names_starting_with_equals_stay_text_in_excel"
Cohesion: 0.67
Nodes (3): _formula_cells(), S1: a treatment name '=HYPERLINK(...)' must not become a live formula in the exp, test_names_starting_with_equals_stay_text_in_excel()

## Knowledge Gaps
- **59 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_DESC` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `thesis.py`, `test_docx_export.py`, `build`, `contrasts.py`, `centred`, `export_xlsx`, `load`, `test_advanced.py`, `test_inputs.py`, `common.py`, `test_longform.py`, `convert.py`, `test_ns_cd.py`, `designs.py`, `test_planning.py`, `test_audit_dec2026.py`, `test_realdata.py`, `probit.py`, `missing_rbd`, `combine`, `two_way_anova`, `prism.py`, `test_reference_genetics.py`, `response_surface`, `grubbs`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Why does `Content` connect `Content` to `analyze`, `server.py`, `Pages`, `sitemap`, `.llms_lines`, `HeadAsGet`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Result` (e.g. with `Trial` and `PlotRows`) actually correct?**
  _`Result` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05805515239477504 - nodes in this community are weakly interconnected._