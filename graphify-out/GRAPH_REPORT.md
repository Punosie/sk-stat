# Graph Report - v080  (2026-12-26)

## Corpus Check
- 100 files · ~217,323 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2078 nodes · 4958 edges · 106 communities (97 shown, 9 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 56 edges (avg confidence: 0.59)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `be045946`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_longform.py
- thesis.py
- test_realdata.py
- test_ui.py
- labels
- Content
- server.py
- common.py
- modules.py
- test_docx_export.py
- Pages
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- compare_means
- graphSVG
- feedback
- missing_latin
- longform.py
- make_icons.py
- test_tooltips.py
- regions
- two_way_anova
- Example
- select
- SK Stat — notes for Claude
- e2e/conftest.py
- test_wizard_examples.py
- test_thesis_sheet.py
- indexnow.py
- pull_request_template.md
- route
- seo_pages.py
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
- basic.py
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
- agent_discovery.py
- sig_mark
- _ld_blocks
- _description
- _sitemap_paths
- test_engine.py
- parse_matrix
- test_api_smoke.py
- Result
- column_stats
- test_label_matching.py
- sitemap
- HeadAsGet
- test_level_names.py
- parse
- combine
- prefers_markdown
- test_results_position.py
- multivariate.py
- _by_label
- _per_character
- prism.py
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- __init__.py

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

## Communities (106 total, 9 thin omitted)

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
Cohesion: 0.07
Nodes (86): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+78 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (43): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+35 more)

### Community 5 - "labels"
Cohesion: 0.12
Nodes (27): labels(), n names: the ones given, or prefix1, prefix2 ... when none are given. A list of, _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts() (+19 more)

### Community 6 - "Content"
Cohesion: 0.21
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.06
Nodes (52): Markdown lines for llms.txt: the site pages that are not analyses., data_sheet_xlsx(), TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = trea, The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, table_layout_example(), analyses_index(), analyses_section(), analysis_page() (+44 more)

### Community 8 - "common.py"
Cohesion: 0.14
Nodes (21): Cd, clean_ss(), fmt(), holm(), is_p_column(), _is_sig_column(), Any, Shared helpers: result builder, parsing, significance formatting. (+13 more)

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (24): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _factor_names(), _groups(), _names() (+16 more)

### Community 10 - "test_docx_export.py"
Cohesion: 0.11
Nodes (27): _border(), export_docx(), _need(), _one_table(), _p(), _parts(), _picture(), _png_size() (+19 more)

### Community 11 - "Pages"
Cohesion: 0.13
Nodes (11): group_slug(), ld_script(), Pages, Path, Organization and WebSite structured data, on every page., Closing sticker card with the mascot: opens the analysis when there is one, othe, Markdown guide for AI assistants (the llms.txt convention): what the site is and, The worked example, computed by the engine on first use and kept. (+3 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.07
Nodes (61): _at_par(), build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means() (+53 more)

### Community 14 - "_fit_title"
Cohesion: 0.42
Nodes (8): _fit_title(), _font(), Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /anal, The largest size at which the title fits in three lines (shortened with an ellip, render(), _wrap(), FreeTypeFont, ImageDraw

### Community 15 - "test_agent_ready.py"
Cohesion: 0.13
Nodes (11): catalog(), Built once per process. Callers must treat the result as read-only., _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api() (+3 more)

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "compare_means"
Cohesion: 0.15
Nodes (19): compare_means(), critical_values(), letter_groups(), Return a function crit(p) giving the critical difference for two means that, Contiguous-range letter assignment on means sorted in descending order.     Ret, Return rows [name, mean, group] in descending order of mean, plus crit info., Satterthwaite degrees of freedom of sum(w*E) over (weight, error MS, error df) t, Simple-effect comparison of the levels of one factor inside each 'outer' cell. (+11 more)

### Community 18 - "graphSVG"
Cohesion: 0.26
Nodes (15): angle(), chartSVG(), contourMap(), css(), fieldMap(), fmtTick(), frame(), graphSVG() (+7 more)

### Community 19 - "feedback"
Cohesion: 0.11
Nodes (22): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), no_trailing_slash(), not_found_handler(), _not_found_page() (+14 more)

### Community 20 - "missing_latin"
Cohesion: 0.18
Nodes (18): _iterate_missing(), _latin_layout(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), natural_key(), _pairwise_sed() (+10 more)

### Community 21 - "longform.py"
Cohesion: 0.09
Nodes (21): _balanced(), _cell(), _code_parts(), _col_letter(), _fmt(), _holds_rep_codes(), _natural(), The standard data sheet: one row per plot — factor columns, a Replication column (+13 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.28
Nodes (12): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., Wait for scrolling to stop: a scroll hides the tooltip, and its event arrives a, settle(), test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details() (+4 more)

### Community 25 - "two_way_anova"
Cohesion: 0.16
Nodes (14): _effect_coding(), _mean_sd(), ndarray, mean ± SD (n)'; a single value has no SD., Grouped table: rows = levels of factor A; columns = levels of factor B, each wit, _sse(), two_way_anova(), test_two_way_anova_toothgrowth_matches_r() (+6 more)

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

### Community 35 - "seo_pages.py"
Cohesion: 0.14
Nodes (12): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, Words people (and AI assistants) search with: other names for each analysis, and, full_title(), Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60, _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the (+4 more)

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
Cohesion: 0.15
Nodes (30): one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg(), parametrize, Advanced analyses and the quick-paste multi-character module, checked against pu, Unrounded table rows (the browser gets values rounded for display)., Independent reference: nested scipy.integrate.quad over chi(df) and the shared c (+22 more)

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
Cohesion: 0.16
Nodes (26): compute_checks(), (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), _verdict(), assert_rows(), checks(), expected() (+18 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.14
Nodes (24): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+16 more)

### Community 54 - "test_experience.py"
Cohesion: 0.25
Nodes (11): analyse(), open_module(), parametrize, v0.7.0: example label, summary card, preview, decimals, Word export, and shorter, test_decimals_change_tables_summary_and_exports_not_p(), test_example_is_labelled_until_own_data_arrives(), test_p_value_matrices_and_transformed_data_are_never_shortened(), test_phone_characters_fold_under_all_and_open_in_their_tab() (+3 more)

### Community 55 - "basic.py"
Cohesion: 0.12
Nodes (24): _check_counts(), _check_x(), chi_contingency(), chi_goodness(), correlation(), descriptive(), _need(), _not_constant() (+16 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "fileio.py"
Cohesion: 0.21
Nodes (13): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+5 more)

### Community 60 - "test_audit_fixes.py"
Cohesion: 0.05
Nodes (47): normalise_grid(), Tidy a pasted table before any analysis reads it:     - European Excel: ';' bet, _formula_cells(), Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md),, L2: four names for three treatments were silently replaced by T1, T2, T3., L3: after the heading row and label column are taken off, a bad cell is still na, L4: rows of 3, 2 and 4 values used to say 'most rows have 2'., M1: the Holm-adjusted p of every pairwise t-test equals statsmodels' multipletes (+39 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.12
Nodes (29): open_module(), v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-, test_d1_share_note_shows_once(), test_d2_drafts_section_only_with_drafts(), test_u2_analyse_closes_the_example_toast(), test_u3_tabs_come_first_and_section_links_follow_the_tab(), test_u5_check_on_example_data_is_amber_with_clear_example(), check_scale() (+21 more)

### Community 63 - "compare.py"
Cohesion: 0.14
Nodes (17): _absorb(), dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+9 more)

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
Cohesion: 0.15
Nodes (30): analyse(), aov(), augmented(), cd_table(), f_p(), gate_of(), long(), notes() (+22 more)

### Community 70 - "test_numeric_stability.py"
Cohesion: 0.20
Nodes (15): defaults(), invariant_cells(), moved(), parametrize, Sums of squares must not depend on where the data sit on the number line: adding, NIST StRD Longley (higher difficulty): certified coefficients and residual stand, Perfectly additive data must be reported as such, not analysed with rounding noi, NIST StRD SmLs07 idea: nine digits in common (1e12 + small differences) defeat Σ (+7 more)

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "designs.py"
Cohesion: 0.10
Nodes (55): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the (pooled) ANO, centred(), ndarray, Y minus its mean. Sums of squares do not change when a constant is taken off eve, cd_note(), protect(), Protected comparison: when the treatment F test is not significant at 5% the mea (+47 more)

### Community 73 - "test_planning.py"
Cohesion: 0.18
Nodes (19): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _book(), heady() (+11 more)

### Community 75 - "_numeric_block"
Cohesion: 0.16
Nodes (17): is_label_heading(), Treatment', 'Genotype', 'Entry No.', 'S. No.' ...: a column under this heading n, _numeric_block(), Strip a heading row and leading label columns; return (values, row labels, headi, is_name_heading(), _is_num(), is_rep_heading(), is_serial_heading() (+9 more)

### Community 76 - "test_audit_dec2026.py"
Cohesion: 0.09
Nodes (34): Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), transform(), _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, _box_max() (+26 more)

### Community 77 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.14
Nodes (27): _default(), _diallel_shift(), _fields(), _grid(), parametrize, Several characters in the grid layout (one row per treatment combination, one co, Diallel rows: female, male, then replications; only the replication values chang, The same table with every number moved by `by` (a second, different character); (+19 more)

### Community 80 - "agent_discovery.py"
Cohesion: 0.22
Nodes (10): _add_vary(), _describe(), install(), McpServer, Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, _rpc_error(), _text(), FastAPI (+2 more)

### Community 81 - "sig_mark"
Cohesion: 0.07
Nodes (49): _path_run(), eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), f_test() (+41 more)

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
Cohesion: 0.15
Nodes (13): long_rbd(), Cross-checks the engine against statsmodels / scipy reference implementations., test_crd_unequal_vs_scipy(), test_factorial_three_factor_vs_statsmodels(), test_fmt_keeps_precision(), test_latin_square(), test_line_tester_effects_sum_to_zero(), test_parse_blocks_empty_raises() (+5 more)

### Community 87 - "parse_matrix"
Cohesion: 0.13
Nodes (16): _cols(), _diallel_entries(), _one_sample(), _ragged_cols(), test(values) of a single sample. '4,17' on every line is a decimal comma here: t, Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]. (+8 more)

### Community 88 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 89 - "Result"
Cohesion: 0.09
Nodes (17): ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, tukey_nonadditivity(), A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use. (+9 more)

### Community 90 - "column_stats"
Cohesion: 0.17
Nodes (12): _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _err(), Half-width of the error bar for a sample., A² for normality with estimated mean/SD and its p-value (D'Agostino & Stephens 1, test_column_stats_and_normality() (+4 more)

### Community 91 - "test_label_matching.py"
Cohesion: 0.11
Nodes (40): _accept_headings(), _codes(), Distinct whole numbers: row codes rather than measurements., Two groups headed "Treatment, Control" hold measurements, not codes: codes run o, Remove a heading row and a label column from pasted data, block by block (blocks, _row_codes(), strip_headings(), test_strip_headings_per_block() (+32 more)

### Community 92 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 94 - "test_level_names.py"
Cohesion: 0.36
Nodes (10): numbers(), Split, strip and split-split plot read from a one-row-per-plot sheet keep the sh, Every numeric cell of every table, in order: labels may differ, numbers must not, run(), sheet(), tables(), test_grid_input_keeps_numbered_labels(), test_mismatched_level_names_fall_back_to_numbers() (+2 more)

### Community 95 - "parse"
Cohesion: 0.14
Nodes (31): Positions that put `other` in the order of `first`; None when nothing has to mov, _same_order(), parse(), Return the plots if `text` is a long-format sheet with label columns, else None, identify(), _natural(), _num(), Return (Y with shape k x t x r, character names, treatment names, description). (+23 more)

### Community 97 - "combine"
Cohesion: 0.17
Nodes (12): _augmented(), _missing_matrix(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Augmented design: one plot per row as block, entry, then one value per character, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c, _records_multi() (+4 more)

### Community 98 - "prefers_markdown"
Cohesion: 0.40
Nodes (5): prefers_markdown(), _q_values(), True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown()

### Community 99 - "test_results_position.py"
Cohesion: 0.33
Nodes (3): parametrize, Where the page lands after Analyse, the first help line, and the size of the inf, test_results_title_lands_below_the_top_bar()

### Community 100 - "multivariate.py"
Cohesion: 0.14
Nodes (18): fmt_p(), p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals., _components(), Return genotypic and phenotypic variance-covariance matrices and error matrix., _check_columns(), mahalanobis_d2(), partial_correlation(), pca() (+10 more)

### Community 101 - "_by_label"
Cohesion: 0.20
Nodes (11): _by_label(), _counts(), _crosses(), _generations(), _gma(), _lxt_parents(), _num(), Rows put in `order` by their labels; rows without labels are taken as pasted. (+3 more)

### Community 102 - "_per_character"
Cohesion: 0.33
Nodes (6): _character_name(), _per_character(), Pasted text split at blank lines: a list of blocks, each a list of its lines., A block's own name: a first line holding one word or phrase and no numbers (e.g., Grid layout with one block per character (blank line between): each block is ana, _text_blocks()

### Community 103 - "prism.py"
Cohesion: 0.14
Nodes (17): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, Quantile of the studentized range distribution (cached across requests)., srange_cdf(), srange_ppf(), fisher_exact(), _km(), _pairwise() (+9 more)

### Community 107 - "__init__.py"
Cohesion: 0.12
Nodes (18): SK Stat statistical engine., grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, _same_p() (+10 more)

## Knowledge Gaps
- **60 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+55 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_longform.py`, `thesis.py`, `test_realdata.py`, `labels`, `common.py`, `test_docx_export.py`, `build`, `compare_means`, `missing_latin`, `two_way_anova`, `export_xlsx`, `response_surface`, `test_advanced.py`, `test_inputs.py`, `basic.py`, `convert.py`, `designs.py`, `test_planning.py`, `test_audit_dec2026.py`, `sig_mark`, `column_stats`, `combine`, `multivariate.py`, `prism.py`, `__init__.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Why does `Content` connect `Content` to `analyze`, `server.py`, `Pages`, `sitemap`, `HeadAsGet`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `parse_matrix()` connect `parse_matrix` to `_by_label`, `common.py`, `modules.py`, `__init__.py`, `test_inputs.py`, `fileio.py`, `test_audit_fixes.py`, `test_thesis_sheet.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _60 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06560283687943262 - nodes in this community are weakly interconnected._
- **Should `thesis.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11384615384615385 - nodes in this community are weakly interconnected._