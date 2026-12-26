# Graph Report - v080  (2026-12-26)

## Corpus Check
- 100 files · ~217,375 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2079 nodes · 4960 edges · 119 communities (102 shown, 17 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 56 edges (avg confidence: 0.59)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f7232dd9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_longform.py
- thesis.py
- test_realdata.py
- test_ui.py
- run
- Content
- server.py
- multichar.py
- modules.py
- docx_export.py
- Pages
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- tests/test_writeup.py
- graphSVG
- feedback
- test_docx_export.py
- breeding.py
- make_icons.py
- test_tooltips.py
- regions
- test_review_fixes.py
- Example
- select
- SK Stat — notes for Claude
- e2e/conftest.py
- test_wizard_examples.py
- test_thesis_sheet.py
- indexnow.py
- pull_request_template.md
- route
- site_footer
- analyze
- export_xlsx
- test_seo.py
- test_share_nav.py
- response_surface
- drawCharts
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- analyze
- test_advanced.py
- SK Stat: full site audit (live v0.5.8)
- esc
- bind
- render
- tests/test_assumptions.py
- test_char_tabs.py
- test_inputs.py
- test_experience.py
- Result
- e2e/test_writeup.py
- _Markdown
- AgentDocs
- fileio.py
- test_audit_fixes.py
- test_celebrations.py
- test_tables_charts.py
- compare.py
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- convert.py
- home_html
- test_ns_cd.py
- test_numeric_stability.py
- lighthouse_summary.py
- designs.py
- test_planning.py
- _numeric_block
- test_audit_dec2026.py
- _load_env
- webmcp.js
- test_multichar_grid.py
- McpServer
- test_reference_genetics.py
- _ld_blocks
- _description
- _sitemap_paths
- test_engine.py
- parse_matrix
- test_api_smoke.py
- test_new_modules.py
- column_stats
- test_label_matching.py
- data_sheet_xlsx
- HeadAsGet
- dose_response
- parse
- catalog
- combine
- agent_discovery.py
- test_results_position.py
- common.py
- _by_label
- _per_character
- prism.py
- not_found_handler
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- grubbs
- normalise_grid
- content_glossary.py
- test_cell_names_count_the_heading_row_and_label_column
- test_ragged_rows_without_a_majority_list_the_counts
- test_non_finite_and_nan_cells_are_named
- test_stray_word_in_a_headed_sheet_is_named_not_dropped
- test_api_docs_pages_are_off_but_schema_stays
- test_raw_legal_fragments_are_not_served
- test_feedback_has_a_ceiling_per_instance
- longform.py
- identify

## God Nodes (most connected - your core abstractions)
1. `Result` - 86 edges
2. `bind()` - 70 edges
3. `load()` - 53 edges
4. `Example` - 50 edges
5. `tsv()` - 48 edges
6. `parse()` - 45 edges
7. `esc()` - 42 edges
8. `sig_mark()` - 39 edges
9. `open_module()` - 34 edges
10. `labels()` - 33 edges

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

## Communities (119 total, 17 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (47): attachNesting(), attachSE(), AUTO_COUNTS, b64urlDecode(), b64urlEncode(), blobToB64(), chartImages(), chartItems() (+39 more)

### Community 1 - "test_longform.py"
Cohesion: 0.19
Nodes (20): convert(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots(), test_convert_legacy_layout_values_act_as_auto() (+12 more)

### Community 2 - "thesis.py"
Cohesion: 0.11
Nodes (21): _char_names(), Plots, ndarray, The same plots with only value column i., Combinations x replications of the (single) value column., _append(), character_blocks(), _complete() (+13 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (80): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+72 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (43): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+35 more)

### Community 5 - "run"
Cohesion: 0.12
Nodes (16): L2: four names for three treatments were silently replaced by T1, T2, T3., M1: ten unadjusted t-tests appeared by default, even after a non-significant F., M2: n = 2 gave r = 1 with 'r at 5% = nan'; a constant column gave blank r., M3: fractional 'counts' were accepted silently., E2: n = 1 t-test and an all-zero chi-square table gave blank results., L1: the quick-paste example's Grain (F p = 0.1265) gave letters a/ab/b while the, L1 for the one-factor designs: identical treatment means in every block give F p, run() (+8 more)

### Community 6 - "Content"
Cohesion: 0.17
Nodes (9): clean_qa(), Content, _list(), plain(), Path, _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p (+1 more)

### Community 7 - "server.py"
Cohesion: 0.07
Nodes (46): Markdown lines for llms.txt: the site pages that are not analyses., analyses_index(), analyses_section(), analysis_page(), _analytics_stub(), bing_verification(), compare_page(), _content_page() (+38 more)

### Community 8 - "multichar.py"
Cohesion: 0.33
Nodes (8): clean_ss(), holm(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, Holm's step-down adjusted p values (family-wise error), in the input order; None, t_crit(), protect_note(), multi_character(), Quick-paste analysis of several characters at once. The user states the design a

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (24): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _factor_names(), _groups(), _names() (+16 more)

### Community 10 - "docx_export.py"
Cohesion: 0.18
Nodes (15): _border(), export_docx(), _need(), _one_table(), _p(), _parts(), _picture(), _png_size() (+7 more)

### Community 11 - "Pages"
Cohesion: 0.10
Nodes (16): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Words people (and AI assistants) search with: other names for each analysis, and, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one (+8 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.14
Nodes (33): _at_par(), build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means() (+25 more)

### Community 14 - "_fit_title"
Cohesion: 0.42
Nodes (8): _fit_title(), _font(), Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /anal, The largest size at which the title fits in three lines (shortened with an ellip, render(), _wrap(), FreeTypeFont, ImageDraw

### Community 15 - "test_agent_ready.py"
Cohesion: 0.17
Nodes (6): _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api()

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "tests/test_writeup.py"
Cohesion: 0.25
Nodes (14): displayed(), numbers_quoted(), parametrize, The thesis write-up is templated from the result's own tables: every number it q, Every table cell as the table shows it, plus the numeric pieces inside strings (, results_text(), run(), test_at_par_follows_the_grouping_letters() (+6 more)

### Community 18 - "graphSVG"
Cohesion: 0.26
Nodes (15): angle(), chartSVG(), contourMap(), css(), fieldMap(), fmtTick(), frame(), graphSVG() (+7 more)

### Community 19 - "feedback"
Cohesion: 0.13
Nodes (19): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), feedback_inbox(), no_trailing_slash(), /analyses/' and the like move permanently (308) to the address without the slash (+11 more)

### Community 20 - "test_docx_export.py"
Cohesion: 0.25
Nodes (13): example(), png(), parametrize, Word export: a valid package that holds every table cell, plus the 2/3-decimal d, read(), tables(), test_other_analyses_have_no_summary(), test_rounding_flags_match_the_unrounded_values() (+5 more)

### Community 21 - "breeding.py"
Cohesion: 0.19
Nodes (13): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), Cd, f_test() (+5 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.28
Nodes (12): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., Wait for scrolling to stop: a scroll hides the tooltip, and its event arrives a, settle(), test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details() (+4 more)

### Community 25 - "test_review_fixes.py"
Cohesion: 0.26
Nodes (13): _anova_result(), methods(), Regression tests for the v0.4 review findings: write-up design wording and facto, run(), test_assumption_note_says_where_levene_and_bartlett_are_computed(), test_environment_is_the_season_column_not_local_check(), test_factor_named_row_spacing_is_reported(), test_factorial_crd_and_rbd_are_named_correctly() (+5 more)

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "select"
Cohesion: 0.14
Nodes (32): alignColumns(), assumptionFix(), backupDraft(), backupKey(), carryTo(), clearAll(), colLetter(), dataPreview() (+24 more)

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
Cohesion: 0.17
Nodes (21): buildNav(), enter(), groupSlug(), hasExample(), hashId(), hashParam(), hashShare(), moduleCard() (+13 more)

### Community 35 - "site_footer"
Cohesion: 0.38
Nodes (6): _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the, Share with your batch': opens WhatsApp (the app on phones, WhatsApp Web on compu, share_link(), site_footer(), _slug()

### Community 36 - "analyze"
Cohesion: 0.18
Nodes (15): analyze(), AnalyzeRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to, Draft thesis text (results, methods, references) for a design analysis, from the, The MCP server's run_analysis: the same path and messages as POST /api/analyze. (+7 more)

### Community 37 - "export_xlsx"
Cohesion: 0.18
Nodes (16): _as_number(), export_xlsx(), _neutralise_formulas(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Number format that keeps the decimals of a cell already rounded for display ('25, Text from the user (treatment names, headings, notes) must never run as a formul, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a (+8 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "response_surface"
Cohesion: 0.19
Nodes (12): _box_max(), _design(), _fit(), Response surface methodology for two factors (e.g. N and P fertilizer rates): fu, Maximum of a₀ + a₁z₁ + a₂z₂ + a₁₁z₁² + a₂₂z₂² + a₁₂z₁z₂ on −1 ≤ z ≤ 1, exactly:, rows: x1, x2, y per observation (replicated design points allowed)., response_surface(), test_design_points_that_cannot_support_a_quadratic_are_refused() (+4 more)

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
Cohesion: 0.14
Nodes (33): dunnett_pvalue(), Two-sided adjusted p-value for an observed |t| statistic., fisher_exact(), one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg(), parametrize (+25 more)

### Community 47 - "SK Stat: full site audit (live v0.5.8)"
Cohesion: 0.15
Nodes (12): 1. Security and availability, 2. Logic bugs, 3. Maths and statistical presentation, 4. UX journey, 5. UI bugs, 6. Edge cases not handled, 7. Legal, 8. General overview (UI/UX and theme) (+4 more)

### Community 48 - "esc"
Cohesion: 0.12
Nodes (26): announce(), errorBox(), errorButtons(), esc(), fieldHTML(), homeSearch(), httpErrorMessage(), infoPanel() (+18 more)

### Community 49 - "bind"
Cohesion: 0.14
Nodes (29): bind(), cellSafe(), choosePick(), closePicks(), confirmShareOnce(), copyText(), copyWriteup(), download() (+21 more)

### Community 50 - "render"
Cohesion: 0.09
Nodes (30): alignNum(), animateCharts(), cellClass(), cellMap(), columnDecimals(), copyAll(), decimals(), exportFile() (+22 more)

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.13
Nodes (30): compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), tukey_nonadditivity() (+22 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.14
Nodes (23): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+15 more)

### Community 54 - "test_experience.py"
Cohesion: 0.23
Nodes (12): analyse(), open_module(), parametrize, v0.7.0: example label, summary card, preview, decimals, Word export, and shorter, test_decimals_change_tables_summary_and_exports_not_p(), test_example_is_labelled_until_own_data_arrives(), test_leaving_for_a_menu_page_right_after_typing_is_quiet(), test_p_value_matrices_and_transformed_data_are_never_shortened() (+4 more)

### Community 55 - "Result"
Cohesion: 0.05
Nodes (64): _check_counts(), _check_x(), chi_contingency(), chi_goodness(), correlation(), descriptive(), _need(), _not_constant() (+56 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "fileio.py"
Cohesion: 0.18
Nodes (15): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+7 more)

### Community 60 - "test_audit_fixes.py"
Cohesion: 0.13
Nodes (14): _formula_cells(), Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md),, M1: the Holm-adjusted p of every pairwise t-test equals statsmodels' multipletes, S1: a treatment name '=HYPERLINK(...)' must not become a live formula in the exp, E3/E4/E5: ';' with decimal commas, tab-separated decimal commas and a trailing t, Each analysis's example (the field defaults, also used by the gallery) runs, rai, Share links carry the data after '#': the beforeSend hook must reduce every URL, S2: a form sent within 2.5 s of opening is a script: silent OK, nothing stored. (+6 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.12
Nodes (29): open_module(), v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-, test_d1_share_note_shows_once(), test_d2_drafts_section_only_with_drafts(), test_u2_analyse_closes_the_example_toast(), test_u3_tabs_come_first_and_section_links_follow_the_tab(), test_u5_check_on_example_data_is_amber_with_clear_example(), check_scale() (+21 more)

### Community 63 - "compare.py"
Cohesion: 0.16
Nodes (15): _absorb(), dunnett_cdf(), _dunnett_crit(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf(), Multiple comparison of means: LSD (C.D.), Duncan's Multiple Range Test, Tukey HS (+7 more)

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
Cohesion: 0.24
Nodes (13): heading_row(), _numeric_cell(), Is a first row that holds numbers a heading ("Trt, 1, 2, 3") or the first treatm, _blocks(), _char_names(), _factor_names(), _ints(), _level_names() (+5 more)

### Community 68 - "home_html"
Cohesion: 0.36
Nodes (9): _count(), esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final, L6: the cards showed 47 analyses under 'Browse all 48 analyses'. (+1 more)

### Community 69 - "test_ns_cd.py"
Cohesion: 0.10
Nodes (42): critical_values(), Return a function crit(p) giving the critical difference for two means that, _code_parts(), V1S1N2', 'V1 x S1 x N2', 'V1-S1-N2' -> [('V', '1'), ('S', '1'), ('N', '2')]; Non, The factors behind a single column of run-together treatment codes (V1S1N1, V1S1, split_codes(), test_letters(), aov() (+34 more)

### Community 70 - "test_numeric_stability.py"
Cohesion: 0.20
Nodes (15): defaults(), invariant_cells(), moved(), parametrize, Sums of squares must not depend on where the data sit on the number line: adding, NIST StRD Longley (higher difficulty): certified coefficients and residual stand, Perfectly additive data must be reported as such, not analysed with rounding noi, NIST StRD SmLs07 idea: nine digits in common (1e12 + small differences) defeat Σ (+7 more)

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "designs.py"
Cohesion: 0.07
Nodes (87): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the (pooled) ANO, centred(), ndarray, Y minus its mean. Sums of squares do not change when a constant is taken off eve, cd_note(), compare_means(), letter_groups() (+79 more)

### Community 73 - "test_planning.py"
Cohesion: 0.18
Nodes (19): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _book(), heady() (+11 more)

### Community 75 - "_numeric_block"
Cohesion: 0.16
Nodes (17): is_label_heading(), Treatment', 'Genotype', 'Entry No.', 'S. No.' ...: a column under this heading n, _numeric_block(), Strip a heading row and leading label columns; return (values, row labels, headi, is_name_heading(), _is_num(), is_rep_heading(), is_serial_heading() (+9 more)

### Community 76 - "test_audit_dec2026.py"
Cohesion: 0.12
Nodes (26): transform(), _box_max(), _notes(), parametrize, Defects found by the December 2026 audit. Each test compares the engine with an, Global maximum of a smooth function on a box: bounded optimiser from many starts, HR = (O1/E1)/(O2/E2) with 95% limits HR·exp(± z·√(1/E1 + 1/E2)); O and E from st, _stability() (+18 more)

### Community 77 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.14
Nodes (27): _default(), _diallel_shift(), _fields(), _grid(), parametrize, Several characters in the grid layout (one row per treatment combination, one co, Diallel rows: female, male, then replications; only the replication values chang, The same table with every number moved by `by` (a second, different character); (+19 more)

### Community 80 - "McpServer"
Cohesion: 0.24
Nodes (7): _add_vary(), _describe(), McpServer, _rpc_error(), _text(), JSONResponse, Response

### Community 81 - "test_reference_genetics.py"
Cohesion: 0.10
Nodes (29): _path_run(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters(), path_analysis(), R: full correlation matrix of k variables; the LAST variable is the dependent (e, Ordered (i, j) cells (0-based) that the method requires. (+21 more)

### Community 82 - "_ld_blocks"
Cohesion: 0.38
Nodes (7): _ld_blocks(), test_comparison_pages_state_independence_and_limits(), test_every_seo_page_has_organization_website_and_breadcrumbs(), test_glossary_has_defined_terms_and_anchors(), test_guide_page_structure(), test_guides_have_dated_structured_data_and_visible_faq(), _text()

### Community 84 - "_description"
Cohesion: 0.53
Nodes (6): _description(), test_analysis_page_title_and_description_lengths(), test_home_head(), test_index_faq_and_section_titles(), test_sitemap_lists_new_pages_and_every_url_is_a_good_page(), _title()

### Community 85 - "_sitemap_paths"
Cohesion: 0.20
Nodes (10): The site never links the owner's GitHub (third-party attributions on /licenses p, Every sitemap page is linked from at least one other page (the footer, the home, Ahrefs 'page has links to redirect': link to the final address, not one that ans, Ahrefs: 'page has only one dofollow incoming internal link' (footer links aside,, _sitemap_paths(), test_every_page_has_at_least_two_internal_links_in(), test_internal_links_resolve(), test_no_links_to_known_redirects() (+2 more)

### Community 86 - "test_engine.py"
Cohesion: 0.13
Nodes (15): line_tester(), Line x Tester analysis in RBD.     crosses: (l*t) x r matrix, rows ordered L1xT, long_rbd(), Cross-checks the engine against statsmodels / scipy reference implementations., test_crd_unequal_vs_scipy(), test_factorial_three_factor_vs_statsmodels(), test_fmt_keeps_precision(), test_latin_square() (+7 more)

### Community 87 - "parse_matrix"
Cohesion: 0.13
Nodes (16): _cols(), _diallel_entries(), _one_sample(), _ragged_cols(), test(values) of a single sample. '4,17' on every line is a decimal comma here: t, Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]. (+8 more)

### Community 88 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 89 - "test_new_modules.py"
Cohesion: 0.10
Nodes (25): _fieller(), _fit(), probit(), ndarray, ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at, anova() (+17 more)

### Community 90 - "column_stats"
Cohesion: 0.22
Nodes (9): _anderson_darling(), _clean_groups(), column_stats(), A² for normality with estimated mean/SD and its p-value (D'Agostino & Stephens 1, test_column_stats_and_normality(), test_column_stats_dagostino_k2(), A² and the D'Agostino & Stephens (1986) p (as in R nortest::ad.test) vs statsmod, test_anderson_darling_matches_statsmodels_on_every_branch() (+1 more)

### Community 91 - "test_label_matching.py"
Cohesion: 0.11
Nodes (40): _accept_headings(), _codes(), Distinct whole numbers: row codes rather than measurements., Two groups headed "Treatment, Control" hold measurements, not codes: codes run o, Remove a heading row and a label column from pasted data, block by block (blocks, _row_codes(), strip_headings(), test_strip_headings_per_block() (+32 more)

### Community 92 - "data_sheet_xlsx"
Cohesion: 0.25
Nodes (8): data_sheet_xlsx(), TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = trea, The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, table_layout_example(), The standard data sheet with a worked example (or headings only) and the filling, What the template page shows: the example sheet, the filling rules and the colum, template(), template_info()

### Community 94 - "dose_response"
Cohesion: 0.29
Nodes (7): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc(), test_ec50_interval_from_the_analytic_jacobian(), test_missing_concentration_is_not_a_zero_dose()

### Community 95 - "parse"
Cohesion: 0.22
Nodes (22): parse(), Return the plots if `text` is a long-format sheet with label columns, else None, check(), parametrize, Reading pasted sheets: numeric treatment codes, replication and serial-number co, Boron levels B1, B2 were taken as blocks 1 and 2., k = 3 = replications also used to be read as three character columns, one row pe, sheet() (+14 more)

### Community 96 - "catalog"
Cohesion: 0.40
Nodes (5): catalog(), Built once per process. Callers must treat the result as read-only., test_every_field_has_an_explanation(), test_analyses_that_read_their_own_headings_import_uploads_unchanged(), test_section_meta_covers_every_group()

### Community 97 - "combine"
Cohesion: 0.17
Nodes (12): _augmented(), _missing_matrix(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Augmented design: one plot per row as block, entry, then one value per character, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c, _records_multi() (+4 more)

### Community 98 - "agent_discovery.py"
Cohesion: 0.28
Nodes (8): install(), prefers_markdown(), _q_values(), Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown(), FastAPI

### Community 99 - "test_results_position.py"
Cohesion: 0.33
Nodes (3): parametrize, Where the page lands after Analyse, the first help line, and the size of the inf, test_results_title_lands_below_the_top_bar()

### Community 100 - "common.py"
Cohesion: 0.07
Nodes (38): fmt(), fmt_p(), is_p_column(), _is_sig_column(), labels(), Any, Shared helpers: result builder, parsing, significance formatting., p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals. (+30 more)

### Community 101 - "_by_label"
Cohesion: 0.20
Nodes (11): _by_label(), _counts(), _crosses(), _generations(), _gma(), _lxt_parents(), _num(), Rows put in `order` by their labels; rows without labels are taken as pasted. (+3 more)

### Community 102 - "_per_character"
Cohesion: 0.33
Nodes (6): _character_name(), _per_character(), Pasted text split at blank lines: a list of blocks, each a list of its lines., A block's own name: a first line holding one word or phrase and no numbers (e.g., Grid layout with one block per character (blank line between): each block is ana, _text_blocks()

### Community 103 - "prism.py"
Cohesion: 0.09
Nodes (30): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, Quantile of the studentized range distribution (cached across requests)., srange_cdf(), srange_ppf(), _bars_chart(), _effect_coding(), _err() (+22 more)

### Community 104 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

### Community 107 - "grubbs"
Cohesion: 0.25
Nodes (8): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_grubbs_finds_the_planted_outlier(), NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 108 - "normalise_grid"
Cohesion: 0.67
Nodes (3): normalise_grid(), Tidy a pasted table before any analysis reads it:     - European Excel: ';' bet, test_thousands_separators_are_not_read_as_decimals()

### Community 117 - "longform.py"
Cohesion: 0.11
Nodes (16): _balanced(), _cell(), _col_letter(), _fmt(), _holds_rep_codes(), _natural(), The standard data sheet: one row per plot — factor columns, a Replication column, Columns and rows of the standard data sheet (every label written out; blank = mi (+8 more)

### Community 118 - "identify"
Cohesion: 0.22
Nodes (9): Positions that put `other` in the order of `first`; None when nothing has to mov, _same_order(), identify(), _natural(), _num(), Return (Y with shape k x t x r, character names, treatment names, description)., _split(), test_long_sheet_with_blank_rows_between_replications_stays_long() (+1 more)

## Knowledge Gaps
- **60 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+55 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_longform.py`, `thesis.py`, `test_realdata.py`, `multichar.py`, `test_docx_export.py`, `breeding.py`, `test_review_fixes.py`, `export_xlsx`, `response_surface`, `test_advanced.py`, `tests/test_assumptions.py`, `test_inputs.py`, `convert.py`, `designs.py`, `test_planning.py`, `test_audit_dec2026.py`, `test_reference_genetics.py`, `test_engine.py`, `test_new_modules.py`, `column_stats`, `dose_response`, `combine`, `common.py`, `prism.py`, `grubbs`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Why does `Content` connect `Content` to `Pages`, `analyze`, `HeadAsGet`, `server.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `sig_mark()` connect `Result` to `common.py`, `prism.py`, `designs.py`, `multichar.py`, `response_surface`, `test_reference_genetics.py`, `breeding.py`, `test_engine.py`, `test_inputs.py`, `test_new_modules.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _60 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06560283687943262 - nodes in this community are weakly interconnected._
- **Should `thesis.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11384615384615385 - nodes in this community are weakly interconnected._