# Graph Report - sk-stat  (2026-12-19)

## Corpus Check
- 86 files · ~179,076 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1573 nodes · 3584 edges · 98 communities (83 shown, 15 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 34 edges (avg confidence: 0.57)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `14984aab`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- thesis.py
- factorial
- test_realdata.py
- test_ui.py
- common.py
- Content
- server.py
- test_planning.py
- modules.py
- labels
- test_advanced.py
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- parse_matrix
- esc
- sig_mark
- designs.py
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
- route
- multichar.py
- analyze
- _per_env
- test_seo.py
- test_share_nav.py
- test_reference_basic.py
- bind
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- missing_latin
- test_inputs.py
- agent_discovery.py
- toast
- compare.py
- rbd
- test_char_tabs.py
- fileio.py
- genetics.py
- test_reference_genetics.py
- e2e/test_writeup.py
- Result
- test_exports.py
- _Markdown
- test_longform.py
- test_celebrations.py
- test_tables_charts.py
- AgentDocs
- SK Stat: what to build next (pick the numbers you want)
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- __init__.py
- parse
- HeadAsGet
- not_found_handler
- lighthouse_summary.py
- Request
- test_engine.py
- convert.py
- breeding.py
- home_page.py
- webmcp.js
- feedback
- .handle
- sitemap
- og_image_png
- Path
- parametrize
- parametrize
- Path
- parametrize
- crd
- _ld_blocks
- _description
- _sitemap_paths
- css_bundle
- _load_env
- .grid
- seo_content.py
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 62 edges
3. `Example` - 48 edges
4. `load()` - 48 edges
5. `tsv()` - 43 edges
6. `sig_mark()` - 39 edges
7. `esc()` - 37 edges
8. `labels()` - 32 edges
9. `open_module()` - 30 edges
10. `build()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `test_mcp_run_matches_http_api()` --calls--> `analyze()`  [INFERRED]
  app/tests/test_agent_ready.py → app/server.py
- `analyze()` --indirect_call--> `_call()`  [INFERRED]
  app/tests/conftest.py → app/tests/test_agent_ready.py
- `analyze()` --indirect_call--> `_call()`  [INFERRED]
  app/tests/test_realdata.py → app/tests/test_agent_ready.py
- `_path_run()` --calls--> `path_analysis()`  [EXTRACTED]
  app/modules.py → app/opstat_engine/genetics.py
- `test_every_field_has_an_explanation()` --calls--> `catalog()`  [EXTRACTED]
  app/tests/test_inputs.py → app/modules.py

## Import Cycles
- None detected.

## Communities (98 total, 15 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (49): alignNum(), animateCharts(), attachNesting(), attachSE(), b64urlDecode(), b64urlEncode(), cellClass(), chartItems() (+41 more)

### Community 1 - "thesis.py"
Cohesion: 0.16
Nodes (15): Plots, The same plots with only value column i., character_blocks(), _complete(), _env_axis(), environment_blocks(), is_sheet(), pick_names() (+7 more)

### Community 2 - "factorial"
Cohesion: 0.14
Nodes (16): add_assumption_checks(), compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, Insert the 'Assumption checks' table (and its note) right after the ANOVA table (+8 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (77): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+69 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "common.py"
Cohesion: 0.15
Nodes (19): fmt(), fmt_p(), is_p_column(), _is_sig_column(), Any, Shared helpers: result builder, parsing, significance formatting., p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col (+11 more)

### Community 6 - "Content"
Cohesion: 0.06
Nodes (29): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, clean_qa(), Content, _list(), plain(), Path, _qa_html() (+21 more)

### Community 7 - "server.py"
Cohesion: 0.10
Nodes (31): analyses_index(), analyses_section(), analysis_page(), bing_verification(), compare_page(), _content_page(), faq_page(), favicon() (+23 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (28): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), _control(), _counts(), _groups() (+20 more)

### Community 10 - "labels"
Cohesion: 0.24
Nodes (17): labels(), _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray (+9 more)

### Community 11 - "test_advanced.py"
Cohesion: 0.05
Nodes (74): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., Two-sided Dunnett critical value d with P(max|T_i| < d) = conf. (+66 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.08
Nodes (55): build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means(), _group_tables() (+47 more)

### Community 14 - "_fit_title"
Cohesion: 0.42
Nodes (8): _fit_title(), _font(), Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /anal, The largest size at which the title fits in three lines (shortened with an ellip, render(), _wrap(), FreeTypeFont, ImageDraw

### Community 15 - "test_agent_ready.py"
Cohesion: 0.16
Nodes (6): _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api()

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "parse_matrix"
Cohesion: 0.15
Nodes (14): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix() (+6 more)

### Community 18 - "esc"
Cohesion: 0.18
Nodes (23): angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML(), fieldMap() (+15 more)

### Community 19 - "sig_mark"
Cohesion: 0.21
Nodes (15): chi_contingency(), correlation(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), t_one_sample(), t_paired() (+7 more)

### Community 20 - "designs.py"
Cohesion: 0.13
Nodes (27): t_crit(), _add_comparison(), _anova_rows(), augmented_rbd(), latin_square(), natural_key(), pooled_rbd(), Analysis of experimental designs used in agricultural field research.  Impleme (+19 more)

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

### Community 34 - "route"
Cohesion: 0.21
Nodes (18): buildNav(), enter(), groupSlug(), hasExample(), hashId(), hashParam(), hashShare(), moduleCard() (+10 more)

### Community 35 - "multichar.py"
Cohesion: 0.39
Nodes (7): identify(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role(), _split()

### Community 36 - "analyze"
Cohesion: 0.16
Nodes (17): analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to (+9 more)

### Community 37 - "_per_env"
Cohesion: 0.25
Nodes (8): _char_names(), _factor_names(), _names(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Exactly n factor names; missing ones default to A, B, C ..., combine(), One report from per-character results: headings are prefixed with the character.

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (3): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "test_reference_basic.py"
Cohesion: 0.12
Nodes (17): chi_goodness(), transform(), parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p(), test_chigof_matches_scipy(), test_correlation_and_partial_correlation_p_values() (+9 more)

### Community 41 - "bind"
Cohesion: 0.10
Nodes (31): afterPrint(), applyTheme(), beforePrint(), bind(), bindNavResizer(), chartWidth(), choosePick(), closePicks() (+23 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.37
Nodes (12): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_latin_square_se_cd(), test_rbd_se_cd_and_relative_efficiency() (+4 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "missing_latin"
Cohesion: 0.23
Nodes (16): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), _pairwise_sed() (+8 more)

### Community 47 - "test_inputs.py"
Cohesion: 0.11
Nodes (28): _accept_headings(), _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks (+20 more)

### Community 48 - "agent_discovery.py"
Cohesion: 0.21
Nodes (9): _describe(), install(), McpServer, prefers_markdown(), _q_values(), Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, True when the client names text/markdown and ranks it at least as high as text/h, _text() (+1 more)

### Community 49 - "toast"
Cohesion: 0.16
Nodes (19): blobToB64(), download(), downloadChart(), downloadCSV(), downloadSheet(), downloadXLSX(), exportToast(), fileStem() (+11 more)

### Community 50 - "compare.py"
Cohesion: 0.12
Nodes (28): _absorb(), compare_means(), critical_values(), letter_groups(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+20 more)

### Community 51 - "rbd"
Cohesion: 0.28
Nodes (16): matrix: rows = treatments, columns = replications (blocks)., rbd(), assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_crd_checks_match_statsmodels_and_scipy() (+8 more)

### Community 53 - "fileio.py"
Cohesion: 0.14
Nodes (19): _as_number(), _cell_text(), _check_xlsx_zip(), data_sheet_xlsx(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results. (+11 more)

### Community 54 - "genetics.py"
Cohesion: 0.14
Nodes (21): f_test(), _components(), genetic_correlations(), genetic_parameters(), _griffing(), line_tester(), _mean_products(), path_analysis() (+13 more)

### Community 55 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (16): diallel(), _diallel_cells(), Ordered (i, j) cells (0-based) that the method requires., Griffing's (1956) diallel analysis, Model I (fixed), with entries in an RBD., _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co (+8 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "Result"
Cohesion: 0.14
Nodes (7): descriptive(), columns: each inner list is one variable., A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use., Result

### Community 58 - "test_exports.py"
Cohesion: 0.35
Nodes (10): export_xlsx(), _number_format(), Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports(), test_exported_cells_use_four_decimal_formats_at_every_magnitude(), test_number_formats_keep_significant_digits() (+2 more)

### Community 59 - "_Markdown"
Cohesion: 0.29
Nodes (4): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li

### Community 60 - "test_longform.py"
Cohesion: 0.22
Nodes (18): convert(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots(), test_convert_legacy_layout_values_act_as_auto() (+10 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.17
Nodes (22): check_scale(), _noise(), open_and_run(), v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a val, A long-format sheet: factor columns, Rep, then one column per character (Yield ~, The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heig, run_sheet(), se_cell() (+14 more)

### Community 64 - "SK Stat: what to build next (pick the numbers you want)"
Cohesion: 0.17
Nodes (11): A. New analyses theses still need, B. Make the results more useful, C. Field and workflow tools, Careers and learning, D. Platform and quality (from roadmap 34–45), E. Outside the code (reach and trust), F. Companion tools beyond the analysis app (under the SK Stat name, linking back to it), Lab and field (+3 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 67 - "__init__.py"
Cohesion: 0.24
Nodes (9): SK Stat statistical engine., _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x (+1 more)

### Community 68 - "parse"
Cohesion: 0.16
Nodes (13): _cell(), _fmt(), _is_rep_heading(), _natural(), parse(), The standard data sheet: one row per plot — factor columns, a Replication column, Return the plots if `text` is a long-format sheet with label columns, else None, Replication', 'Rep.', 'Block' ... but not 'R1' (a replication's own column in a (+5 more)

### Community 70 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "Request"
Cohesion: 0.23
Nodes (12): canonical_host(), cdn_cache(), feedback_inbox(), no_trailing_slash(), /analyses/' and the like move permanently (308) to the address without the slash, Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er, Read submitted feedback. Only from the computer running SK Stat, so users cannot, Log duration and payload size of every analysis call; flag slow ones. (+4 more)

### Community 73 - "test_engine.py"
Cohesion: 0.22
Nodes (9): long_rbd(), parametrize, Cross-checks the engine against statsmodels / scipy reference implementations., test_line_tester_effects_sum_to_zero(), test_parse_blocks_empty_raises(), test_rbd_vs_statsmodels(), test_split_plot_error_terms(), test_strip_plot_error_terms() (+1 more)

### Community 75 - "convert.py"
Cohesion: 0.25
Nodes (13): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+5 more)

### Community 76 - "breeding.py"
Cohesion: 0.22
Nodes (10): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+2 more)

### Community 77 - "home_page.py"
Cohesion: 0.57
Nodes (6): esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "feedback"
Cohesion: 0.29
Nodes (7): client_ip(), email_configured(), feedback(), The visitor's IP behind Vercel's proxy: first x-forwarded-for entry, else x-real, Store a feature request / feedback / bug report as one JSON line., Email one feedback entry to FEEDBACK_TO; replying goes straight to the sender wh, send_feedback_email()

### Community 80 - ".handle"
Cohesion: 0.40
Nodes (4): _add_vary(), _rpc_error(), JSONResponse, Response

### Community 81 - "sitemap"
Cohesion: 0.50
Nodes (4): _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 82 - "og_image_png"
Cohesion: 0.50
Nodes (4): og_image_png(), The share-preview image of one content page (/og/analyses/rbd.png for /analyses/, Render a content page once so that its title is known (Pages._page records it)., _render_for_og()

### Community 85 - "parametrize"
Cohesion: 0.22
Nodes (9): test_prefers_markdown(), test_analysis_page_links_to_example_and_wizard(), test_bing_verification_file_answers_on_every_host(), test_content_pages_have_their_own_share_image(), test_every_page_has_the_grouped_footer(), test_fonts_preloaded_to_avoid_layout_shift(), test_legal_pages_have_social_tags(), test_one_stylesheet_per_page() (+1 more)

### Community 88 - "crd"
Cohesion: 0.29
Nodes (7): crd(), F, SE and C.D. need a positive error mean square., groups: one list of observations per treatment (unequal replication allowed)., _require_error(), test_constant_data_does_not_crash(), test_crd_unequal_vs_scipy(), test_crd_unequal_replication_pairwise_cd()

### Community 89 - "_ld_blocks"
Cohesion: 0.38
Nodes (7): _ld_blocks(), test_comparison_pages_state_independence_and_limits(), test_every_seo_page_has_organization_website_and_breadcrumbs(), test_glossary_has_defined_terms_and_anchors(), test_guide_page_structure(), test_guides_have_dated_structured_data_and_visible_faq(), _text()

### Community 90 - "_description"
Cohesion: 0.53
Nodes (6): _description(), test_analysis_page_title_and_description_lengths(), test_home_head(), test_index_faq_and_section_titles(), test_sitemap_lists_new_pages_and_every_url_is_a_good_page(), _title()

### Community 91 - "_sitemap_paths"
Cohesion: 0.33
Nodes (6): The site never links the owner's GitHub (third-party attributions on /licenses p, Every sitemap page is linked from at least one other page (the footer, the home, _sitemap_paths(), test_internal_links_resolve(), test_no_orphan_pages(), test_no_page_links_the_owners_github()

### Community 92 - "css_bundle"
Cohesion: 0.50
Nodes (4): css_bundle(), minify_css(), Conservative: drop comments, collapse whitespace, trim around braces and semicol, stylesheet()

### Community 93 - "_load_env"
Cohesion: 0.50
Nodes (4): _load_env(), Read KEY=value lines from a local .env file (never committed) into the environme, test_validation_table_rows_name_existing_test_files(), Path

## Knowledge Gaps
- **57 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+52 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `thesis.py`, `factorial`, `test_realdata.py`, `common.py`, `test_planning.py`, `labels`, `test_advanced.py`, `build`, `sig_mark`, `designs.py`, `multichar.py`, `_per_env`, `test_reference_basic.py`, `missing_latin`, `test_inputs.py`, `compare.py`, `rbd`, `genetics.py`, `test_reference_genetics.py`, `test_exports.py`, `test_longform.py`, `__init__.py`, `convert.py`, `breeding.py`, `crd`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `_Markdown` connect `_Markdown` to `agent_discovery.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _57 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07102040816326531 - nodes in this community are weakly interconnected._
- **Should `factorial` be split into smaller, more focused modules?**
  _Cohesion score 0.13970588235294118 - nodes in this community are weakly interconnected._
- **Should `test_realdata.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07816455696202532 - nodes in this community are weakly interconnected._