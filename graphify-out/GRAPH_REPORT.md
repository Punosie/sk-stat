# Graph Report - sk-stat  (2026-12-24)

## Corpus Check
- 95 files · ~732,303 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1959 nodes · 4653 edges · 123 communities (100 shown, 23 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 54 edges (avg confidence: 0.58)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f88dac4d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- tsv
- thesis.py
- test_realdata.py
- test_ui.py
- render
- Content
- server.py
- test_planning.py
- modules.py
- basic.py
- Pages
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- Result
- esc
- feedback
- designs.py
- parse
- make_icons.py
- test_tooltips.py
- regions
- prism.py
- Example
- bind
- SK Stat — notes for Claude
- e2e/conftest.py
- test_wizard_examples.py
- test_thesis_sheet.py
- indexnow.py
- pull_request_template.md
- route
- seo_pages.py
- analyze
- fileio.py
- test_seo.py
- test_share_nav.py
- test_level_names.py
- drawCharts
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- test_advanced.py
- SK Stat: full site audit (live v0.5.8)
- run
- downloadXLSX
- grubbs
- tests/test_assumptions.py
- test_char_tabs.py
- test_inputs.py
- assumptions.py
- common.py
- e2e/test_writeup.py
- _Markdown
- AgentDocs
- export_xlsx
- run
- test_celebrations.py
- test_tables_charts.py
- sig_mark
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- convert.py
- home_html
- test_ns_cd.py
- dose_response
- lighthouse_summary.py
- __init__.py
- sitemap
- labels
- test_audit_dec2026.py
- _load_env
- webmcp.js
- test_multichar_grid.py
- agent_discovery.py
- two_way_anova
- _ld_blocks
- _description
- _sitemap_paths
- prefers_markdown
- parse_matrix
- test_api_smoke.py
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- test_label_matching.py
- strip_headings
- probit.py
- _dunnett_crit
- test_input_reading.py
- attachNesting
- load
- helpers.py
- _ss_gomez
- response_surface
- _by_label
- combine
- srange_ppf
- test_audit_fixes.py
- _names
- not_found_handler
- .llms_lines
- HeadAsGet
- normalise_grid
- test_cell_names_count_the_heading_row_and_label_column
- test_ragged_rows_without_a_majority_list_the_counts
- test_home_section_cards_add_up_to_the_total
- test_holm_adjustment_matches_statsmodels
- test_chi_square_warns_about_non_counts
- test_european_and_excel_pastes_are_read
- test_stray_word_in_a_headed_sheet_is_named_not_dropped
- test_analytics_is_on_every_page_and_never_sends_the_fragment
- test_api_docs_pages_are_off_but_schema_stays
- test_raw_legal_fragments_are_not_served
- test_feedback_sent_too_fast_is_dropped_quietly
- test_feedback_has_a_ceiling_per_instance
- test_means_are_not_separated_when_treatment_f_is_not_significant

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 65 edges
3. `load()` - 53 edges
4. `Example` - 50 edges
5. `tsv()` - 48 edges
6. `parse()` - 45 edges
7. `sig_mark()` - 39 edges
8. `esc()` - 39 edges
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

## Communities (123 total, 23 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.06
Nodes (43): alignColumns(), AUTO_COUNTS, b64urlDecode(), b64urlEncode(), choosePick(), closePicks(), colLetter(), confirmShareOnce() (+35 more)

### Community 1 - "tsv"
Cohesion: 0.23
Nodes (21): convert(), tsv(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots() (+13 more)

### Community 2 - "thesis.py"
Cohesion: 0.09
Nodes (22): _char_names(), _cell(), _fmt(), Plots, ndarray, The same plots with only value column i., Columns and rows of the standard data sheet (every label written out; blank = mi, Prism grouped table for two factors: rows = first factor, columns = second facto (+14 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.14
Nodes (40): cell(), table(), analyze(), anova(), _block(), _diallel_entries(), _lxt_frames(), _proj_ss() (+32 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (43): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+35 more)

### Community 5 - "render"
Cohesion: 0.11
Nodes (22): alignNum(), animateCharts(), cellClass(), columnDecimals(), copyAll(), fitTables(), fixButtons(), inputSummary() (+14 more)

### Community 6 - "Content"
Cohesion: 0.21
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.07
Nodes (46): data_sheet_xlsx(), TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = trea, The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, table_layout_example(), analyses_index(), analyses_section(), analysis_page(), _analytics_stub() (+38 more)

### Community 8 - "test_planning.py"
Cohesion: 0.16
Nodes (20): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _book(), heady() (+12 more)

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (24): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _augmented(), _control(), _groups(), _missing_matrix() (+16 more)

### Community 10 - "basic.py"
Cohesion: 0.14
Nodes (21): _check_counts(), chi_contingency(), chi_goodness(), correlation(), descriptive(), _need(), _not_constant(), paired_diff() (+13 more)

### Community 11 - "Pages"
Cohesion: 0.13
Nodes (11): group_slug(), ld_script(), Pages, Path, Organization and WebSite structured data, on every page., Closing sticker card with the mascot: opens the analysis when there is one, othe, Markdown guide for AI assistants (the llms.txt convention): what the site is and, The worked example, computed by the engine on first use and kept. (+3 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.08
Nodes (53): build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means(), _group_tables() (+45 more)

### Community 14 - "_fit_title"
Cohesion: 0.42
Nodes (8): _fit_title(), _font(), Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /anal, The largest size at which the title fits in three lines (shortened with an ellip, render(), _wrap(), FreeTypeFont, ImageDraw

### Community 15 - "test_agent_ready.py"
Cohesion: 0.13
Nodes (11): catalog(), Built once per process. Callers must treat the result as read-only., _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api() (+3 more)

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "Result"
Cohesion: 0.09
Nodes (29): A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Result, _components(), diallel(), _diallel_cells(), genetic_correlations() (+21 more)

### Community 18 - "esc"
Cohesion: 0.18
Nodes (23): angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML(), fieldMap() (+15 more)

### Community 19 - "feedback"
Cohesion: 0.14
Nodes (18): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), FeedbackRequest, no_trailing_slash(), /analyses/' and the like move permanently (308) to the address without the slash (+10 more)

### Community 20 - "designs.py"
Cohesion: 0.07
Nodes (75): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the ANOVA table, cd_note(), protect(), Protected comparison: when the treatment F test is not significant at 5% the mea, One note naming every effect (name, p) whose F test is not significant, for desi, Explain NS under the table just added, when any of its C.D. cells shows it., unseparated_note() (+67 more)

### Community 21 - "parse"
Cohesion: 0.12
Nodes (27): is_label_heading(), Treatment', 'Genotype', 'Entry No.', 'S. No.' ...: a column under this heading n, _balanced(), _col_letter(), _holds_rep_codes(), is_name_heading(), _is_num(), is_rep_heading() (+19 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.28
Nodes (12): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., Wait for scrolling to stop: a scroll hides the tooltip, and its event arrives a, settle(), test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details() (+4 more)

### Community 25 - "prism.py"
Cohesion: 0.10
Nodes (24): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _err(), fisher_exact() (+16 more)

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "bind"
Cohesion: 0.18
Nodes (32): assumptionFix(), backupDraft(), backupKey(), bind(), carryTo(), clearAll(), copyText(), copyWriteup() (+24 more)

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
Nodes (17): buildNav(), enter(), groupSlug(), hasExample(), hashParam(), hashShare(), moduleCard(), openNav() (+9 more)

### Community 35 - "seo_pages.py"
Cohesion: 0.14
Nodes (12): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, Words people (and AI assistants) search with: other names for each analysis, and, full_title(), Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60, _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the (+4 more)

### Community 36 - "analyze"
Cohesion: 0.17
Nodes (16): analyze(), AnalyzeRequest, export(), ExportRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to, Draft thesis text (results, methods, references) for a design analysis, from the (+8 more)

### Community 37 - "fileio.py"
Cohesion: 0.18
Nodes (15): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+7 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "test_level_names.py"
Cohesion: 0.36
Nodes (10): numbers(), Split, strip and split-split plot read from a one-row-per-plot sheet keep the sh, Every numeric cell of every table, in order: labels may differ, numbers must not, run(), sheet(), tables(), test_grid_input_keeps_numbered_labels(), test_mismatched_level_names_fall_back_to_numbers() (+2 more)

### Community 41 - "drawCharts"
Cohesion: 0.19
Nodes (14): afterPrint(), applyTheme(), beforePrint(), bindNavResizer(), chartWidth(), cycleTheme(), drawCharts(), init() (+6 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.33
Nodes (13): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_crd_unequal_replication_pairwise_cd(), test_latin_square_se_cd() (+5 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "test_advanced.py"
Cohesion: 0.13
Nodes (34): dunnett_cdf(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg() (+26 more)

### Community 47 - "SK Stat: full site audit (live v0.5.8)"
Cohesion: 0.15
Nodes (12): 1. Security and availability, 2. Logic bugs, 3. Maths and statistical presentation, 4. UX journey, 5. UI bugs, 6. Edge cases not handled, 7. Legal, 8. General overview (UI/UX and theme) (+4 more)

### Community 48 - "run"
Cohesion: 0.11
Nodes (22): announce(), errorBox(), errorButtons(), getValues(), httpErrorMessage(), isLabelField(), markStale(), mascot() (+14 more)

### Community 49 - "downloadXLSX"
Cohesion: 0.29
Nodes (10): blobToB64(), cellSafe(), download(), downloadChart(), downloadCSV(), downloadXLSX(), exportToast(), fileStem() (+2 more)

### Community 50 - "grubbs"
Cohesion: 0.29
Nodes (7): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.31
Nodes (14): assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_constant_data_does_not_crash(), test_crd_checks_match_statsmodels_and_scipy(), test_factorial_checks_match_statsmodels_and_scipy() (+6 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.15
Nodes (22): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+14 more)

### Community 54 - "assumptions.py"
Cohesion: 0.24
Nodes (9): compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), tukey_nonadditivity() (+1 more)

### Community 55 - "common.py"
Cohesion: 0.19
Nodes (13): fmt(), fmt_p(), is_p_column(), _is_sig_column(), p_text(), Any, Shared helpers: result builder, parsing, significance formatting., p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals. (+5 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "export_xlsx"
Cohesion: 0.22
Nodes (14): _as_number(), export_xlsx(), _neutralise_formulas(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Text from the user (treatment names, headings, notes) must never run as a formul, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd (+6 more)

### Community 60 - "run"
Cohesion: 0.17
Nodes (12): L2: four names for three treatments were silently replaced by T1, T2, T3., M1: ten unadjusted t-tests appeared by default, even after a non-significant F., M2: n = 2 gave r = 1 with 'r at 5% = nan'; a constant column gave blank r., E2: n = 1 t-test and an all-zero chi-square table gave blank results., L1 for the one-factor designs: identical treatment means in every block give F p, run(), test_correlation_refuses_two_rows_and_constant_columns(), test_example_traits_have_genotypic_correlations_below_one() (+4 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.12
Nodes (29): open_module(), v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-, test_d1_share_note_shows_once(), test_d2_drafts_section_only_with_drafts(), test_u2_analyse_closes_the_example_toast(), test_u3_tabs_come_first_and_section_links_follow_the_tab(), test_u5_check_on_example_data_is_amber_with_clear_example(), check_scale() (+21 more)

### Community 63 - "sig_mark"
Cohesion: 0.11
Nodes (28): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), Cd, f_test() (+20 more)

### Community 64 - "parametrize"
Cohesion: 0.20
Nodes (10): parametrize, Ahrefs: 'article page missing Article schema' and 'missing machine-readable date, test_analysis_page_links_to_example_and_wizard(), test_article_pages_have_article_schema_and_dates(), test_bing_verification_file_answers_on_every_host(), test_content_pages_have_their_own_share_image(), test_every_page_has_the_grouped_footer(), test_fonts_preloaded_to_avoid_layout_shift() (+2 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 67 - "convert.py"
Cohesion: 0.23
Nodes (14): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+6 more)

### Community 68 - "home_html"
Cohesion: 0.50
Nodes (7): _count(), esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final

### Community 69 - "test_ns_cd.py"
Cohesion: 0.11
Nodes (39): _code_parts(), V1S1N2', 'V1 x S1 x N2', 'V1-S1-N2' -> [('V', '1'), ('S', '1'), ('N', '2')]; Non, The factors behind a single column of run-together treatment codes (V1S1N1, V1S1, split_codes(), aov(), augmented(), brute_letters_ok(), cd_table() (+31 more)

### Community 70 - "dose_response"
Cohesion: 0.33
Nodes (6): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_ec50_interval_from_the_analytic_jacobian(), test_missing_concentration_is_not_a_zero_dose()

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "__init__.py"
Cohesion: 0.07
Nodes (41): clean_ss(), holm(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, Holm's step-down adjusted p values (family-wise error), in the input order; None, t_crit(), _absorb(), compare_means(), critical_values() (+33 more)

### Community 73 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 75 - "labels"
Cohesion: 0.07
Nodes (47): labels(), n names: the ones given, or prefix1, prefix2 ... when none are given. A list of, _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo (+39 more)

### Community 76 - "test_audit_dec2026.py"
Cohesion: 0.10
Nodes (30): _check_x(), ndarray, Plain error when an X is constant or an exact combination of the X variables bef, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), transform(), _box_max(), _notes() (+22 more)

### Community 77 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.14
Nodes (26): _default(), _diallel_shift(), _fields(), _grid(), parametrize, Several characters in the grid layout (one row per treatment combination, one co, Diallel rows: female, male, then replications; only the replication values chang, The same table with every number moved by `by` (a second, different character); (+18 more)

### Community 80 - "agent_discovery.py"
Cohesion: 0.22
Nodes (10): _add_vary(), _describe(), install(), McpServer, Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, _rpc_error(), _text(), FastAPI (+2 more)

### Community 81 - "two_way_anova"
Cohesion: 0.16
Nodes (14): _effect_coding(), _mean_sd(), ndarray, mean ± SD (n)'; a single value has no SD., Grouped table: rows = levels of factor A; columns = levels of factor B, each wit, _sse(), two_way_anova(), test_two_way_anova_toothgrowth_matches_r() (+6 more)

### Community 82 - "_ld_blocks"
Cohesion: 0.38
Nodes (7): _ld_blocks(), test_comparison_pages_state_independence_and_limits(), test_every_seo_page_has_organization_website_and_breadcrumbs(), test_glossary_has_defined_terms_and_anchors(), test_guide_page_structure(), test_guides_have_dated_structured_data_and_visible_faq(), _text()

### Community 84 - "_description"
Cohesion: 0.53
Nodes (6): _description(), test_analysis_page_title_and_description_lengths(), test_home_head(), test_index_faq_and_section_titles(), test_sitemap_lists_new_pages_and_every_url_is_a_good_page(), _title()

### Community 85 - "_sitemap_paths"
Cohesion: 0.20
Nodes (10): The site never links the owner's GitHub (third-party attributions on /licenses p, Every sitemap page is linked from at least one other page (the footer, the home, Ahrefs 'page has links to redirect': link to the final address, not one that ans, Ahrefs: 'page has only one dofollow incoming internal link' (footer links aside,, _sitemap_paths(), test_every_page_has_at_least_two_internal_links_in(), test_internal_links_resolve(), test_no_links_to_known_redirects() (+2 more)

### Community 86 - "prefers_markdown"
Cohesion: 0.40
Nodes (5): prefers_markdown(), _q_values(), True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown()

### Community 87 - "parse_matrix"
Cohesion: 0.13
Nodes (16): _cols(), _diallel_entries(), _one_sample(), _ragged_cols(), test(values) of a single sample. '4,17' on every line is a decimal comma here: t, Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]. (+8 more)

### Community 88 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 91 - "test_label_matching.py"
Cohesion: 0.17
Nodes (30): block(), coded_sheet(), ex(), grid(), notes(), parametrize, Pasted rows are matched by their labels, never by position when the labels say o, run() (+22 more)

### Community 92 - "strip_headings"
Cohesion: 0.15
Nodes (14): _accept_headings(), _codes(), heading_row(), _numeric_cell(), Is a first row that holds numbers a heading ("Trt, 1, 2, 3") or the first treatm, Distinct whole numbers: row codes rather than measurements., Two groups headed "Treatment, Control" hold measurements, not codes: codes run o, Positions that put `other` in the order of `first`; None when nothing has to mov (+6 more)

### Community 93 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 95 - "test_input_reading.py"
Cohesion: 0.15
Nodes (27): identify(), _natural(), _num(), Return (Y with shape k x t x r, character names, treatment names, description)., _split(), check(), parametrize, Reading pasted sheets: numeric treatment codes, replication and serial-number co (+19 more)

### Community 96 - "attachNesting"
Cohesion: 0.43
Nodes (7): attachNesting(), attachSE(), chartItems(), natural(), reEsc(), sameChar(), splitChar()

### Community 97 - "load"
Cohesion: 0.18
Nodes (20): load(), anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long(), test_augmented_design_kling_matches_ols(), test_eberhart_russell_omer_sorghum() (+12 more)

### Community 98 - "helpers.py"
Cohesion: 0.23
Nodes (13): groups(), letters_consistent(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., _pg_cols(), parametrize, test_crd_anova_and_tukey() (+5 more)

### Community 99 - "_ss_gomez"
Cohesion: 0.16
Nodes (14): (Ea, Eb, Ec), (dfa, dfb, dfc) from a statsmodels type-I ANOVA of the split-split, shift: added to one cell. It leaves every error term as it is and can make N x M, Unrounded rows of the Tukey letters table and the pairwise table of one slice., Balanced data with Ea > Eb > Ec: REML variance components equal the ANOVA estima, Gomez data have Eb < Ec, i.e. a negative ANOVA estimate of the sub-plot variance, _simulate_split_split(), _ss_errors(), _ss_gomez() (+6 more)

### Community 100 - "response_surface"
Cohesion: 0.19
Nodes (12): _box_max(), _design(), _fit(), Response surface methodology for two factors (e.g. N and P fertilizer rates): fu, Maximum of a₀ + a₁z₁ + a₂z₂ + a₁₁z₁² + a₂₂z₂² + a₁₂z₁z₂ on −1 ≤ z ≤ 1, exactly:, rows: x1, x2, y per observation (replicated design points allowed)., response_surface(), test_design_points_that_cannot_support_a_quadratic_are_refused() (+4 more)

### Community 101 - "_by_label"
Cohesion: 0.20
Nodes (11): _by_label(), _counts(), _crosses(), _generations(), _gma(), _lxt_parents(), _num(), Rows put in `order` by their labels; rows without labels are taken as pasted. (+3 more)

### Community 102 - "combine"
Cohesion: 0.20
Nodes (10): _character_name(), _per_character(), _per_env(), Pasted text split at blank lines: a list of blocks, each a list of its lines., A block's own name: a first line holding one word or phrase and no numbers (e.g., Grid layout with one block per character (blank line between): each block is ana, Sheet with Genotype and Environment columns: the analysis of each character from, _text_blocks() (+2 more)

### Community 103 - "srange_ppf"
Cohesion: 0.22
Nodes (10): _range_cdf(), P(range of k iid N(0,1) < w) for an array of w., Quantile of the studentized range distribution (cached across requests)., _s_nodes(), srange_cdf(), srange_ppf(), _pairwise(), All-pairs multiple comparisons with pooled variance. Returns (rows, number of co (+2 more)

### Community 104 - "test_audit_fixes.py"
Cohesion: 0.22
Nodes (8): _formula_cells(), Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md),, S1: a treatment name '=HYPERLINK(...)' must not become a live formula in the exp, E1: 'nan', 'inf' and 1e308-overflow cells returned HTTP 200 with blank ANOVA and, Each analysis's example (the field defaults, also used by the gallery) runs, rai, test_every_example_runs_cleanly(), test_names_starting_with_equals_stay_text_in_excel(), test_non_finite_and_nan_cells_are_named()

### Community 105 - "_names"
Cohesion: 0.22
Nodes (9): _factor_names(), _names(), _opt_num(), _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, (replications, error MS) for a pasted table of means. The example's own values b, Exactly n factor names; missing ones default to A, B, C ..., _stability() (+1 more)

### Community 106 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

### Community 107 - ".llms_lines"
Cohesion: 0.50
Nodes (3): Markdown lines for llms.txt: the site pages that are not analyses., llms_txt(), Short guide to the site for AI assistants (llmstxt.org convention).

### Community 109 - "normalise_grid"
Cohesion: 0.67
Nodes (3): normalise_grid(), Tidy a pasted table before any analysis reads it:     - European Excel: ';' betw, test_thousands_separators_are_not_read_as_decimals()

## Knowledge Gaps
- **59 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `tsv`, `thesis.py`, `test_realdata.py`, `test_planning.py`, `basic.py`, `build`, `designs.py`, `prism.py`, `test_advanced.py`, `grubbs`, `test_inputs.py`, `assumptions.py`, `common.py`, `export_xlsx`, `sig_mark`, `convert.py`, `dose_response`, `__init__.py`, `labels`, `test_audit_dec2026.py`, `two_way_anova`, `probit.py`, `response_surface`, `combine`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `Pages` connect `Pages` to `seo_pages.py`, `analyze`, `Content`, `server.py`, `sitemap`, `HeadAsGet`, `feedback`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06448202959830866 - nodes in this community are weakly interconnected._
- **Should `thesis.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._