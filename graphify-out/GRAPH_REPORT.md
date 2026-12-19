# Graph Report - sk-stat  (2026-12-20)

## Corpus Check
- 86 files · ~179,161 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1571 nodes · 3643 edges · 84 communities (76 shown, 8 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 47 edges (avg confidence: 0.56)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8531d106`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- thesis.py
- test_longform.py
- test_realdata.py
- test_ui.py
- labels
- Content
- server.py
- test_planning.py
- modules.py
- test_new_modules.py
- parse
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
- test_advanced.py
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
- seo_pages.py
- test_reference_genetics.py
- e2e/test_writeup.py
- Result
- test_exports.py
- _Markdown
- convert.py
- test_celebrations.py
- test_tables_charts.py
- AgentDocs
- multivariate.py
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- SK Stat: what to build next (pick the numbers you want)
- __init__.py
- HeadAsGet
- _per_env
- lighthouse_summary.py
- feedback
- test_engine.py
- sitemap
- common.py
- catalog
- webmcp.js
- not_found_handler
- McpServer
- .grid
- Pages
- _load_env

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 62 edges
3. `Example` - 50 edges
4. `load()` - 48 edges
5. `tsv()` - 43 edges
6. `sig_mark()` - 39 edges
7. `esc()` - 37 edges
8. `labels()` - 32 edges
9. `open_module()` - 30 edges
10. `build()` - 29 edges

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

## Communities (84 total, 8 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (49): alignNum(), animateCharts(), attachNesting(), attachSE(), b64urlDecode(), b64urlEncode(), cellClass(), chartItems() (+41 more)

### Community 1 - "thesis.py"
Cohesion: 0.14
Nodes (18): Plots, The same plots with only value column i., _append(), character_blocks(), _complete(), _env_axis(), environment_blocks(), is_sheet() (+10 more)

### Community 2 - "test_longform.py"
Cohesion: 0.22
Nodes (18): convert(), merged_sheet(), The standard data sheet (one row per plot): reading it — including labels typed, run(), sheet_of(), test_convert_characters_side_by_side_and_blocks(), test_convert_keeps_missing_plots(), test_convert_legacy_layout_values_act_as_auto() (+10 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.12
Nodes (57): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+49 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "labels"
Cohesion: 0.14
Nodes (24): f_test(), labels(), _components(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters(), _griffing() (+16 more)

### Community 6 - "Content"
Cohesion: 0.20
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.07
Nodes (44): Markdown lines for llms.txt: the site pages that are not analyses., data_sheet_xlsx(), The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, analyses_index(), analyses_section(), analysis_page(), bing_verification(), compare_page() (+36 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (23): _control(), _counts(), _groups(), _missing_matrix(), _num(), _path_run(), _ragged_cols(), Module registry: describes every analysis (for the UI) and maps form input to en (+15 more)

### Community 10 - "test_new_modules.py"
Cohesion: 0.10
Nodes (34): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+26 more)

### Community 11 - "parse"
Cohesion: 0.14
Nodes (15): _plots(), The plots of a long-format sheet, or None when the data is a plain grid of numbe, _cell(), _fmt(), _is_rep_heading(), _natural(), parse(), The standard data sheet: one row per plot — factor columns, a Replication column (+7 more)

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
Cohesion: 0.17
Nodes (6): _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api()

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "parse_matrix"
Cohesion: 0.18
Nodes (11): _cols(), _diallel_entries(), Matrix pasted with variables in columns -> list of columns., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix(), Excel-style cell name for a 1-based row and column of the pasted data: (3, 2) ->, Parse text pasted from Excel (tabs, commas, or spaces). Blank cells allowed (+3 more)

### Community 18 - "esc"
Cohesion: 0.18
Nodes (23): angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML(), fieldMap() (+15 more)

### Community 19 - "sig_mark"
Cohesion: 0.20
Nodes (16): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+8 more)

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
Cohesion: 0.29
Nodes (10): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description). (+2 more)

### Community 36 - "analyze"
Cohesion: 0.16
Nodes (17): analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to (+9 more)

### Community 37 - "test_advanced.py"
Cohesion: 0.05
Nodes (77): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., Two-sided Dunnett critical value d with P(max|T_i| < d) = conf. (+69 more)

### Community 38 - "test_seo.py"
Cohesion: 0.05
Nodes (36): Words people (and AI assistants) search with: other names for each analysis, and, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, Google wants a stable icon URL at least 48 px; every page type declares the same, The landing page arrives as HTML, so it paints without layout shift and crawlers (+28 more)

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "test_reference_basic.py"
Cohesion: 0.13
Nodes (16): transform(), parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p(), test_chigof_matches_scipy(), test_correlation_and_partial_correlation_p_values(), test_grubbs_critical_value_formula_for_various_n() (+8 more)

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
Nodes (15): _factorial_ss(), _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), _pairwise_sed(), ndarray (+7 more)

### Community 47 - "test_inputs.py"
Cohesion: 0.12
Nodes (27): _accept_headings(), _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks (+19 more)

### Community 48 - "agent_discovery.py"
Cohesion: 0.28
Nodes (8): install(), prefers_markdown(), _q_values(), Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown(), FastAPI

### Community 49 - "toast"
Cohesion: 0.16
Nodes (19): blobToB64(), download(), downloadChart(), downloadCSV(), downloadSheet(), downloadXLSX(), exportToast(), fileStem() (+11 more)

### Community 50 - "compare.py"
Cohesion: 0.13
Nodes (26): _absorb(), compare_means(), critical_values(), letter_groups(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+18 more)

### Community 51 - "rbd"
Cohesion: 0.22
Nodes (19): ndarray, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, tukey_nonadditivity(), matrix: rows = treatments, columns = replications (blocks)., rbd(), assert_rows(), checks(), expected() (+11 more)

### Community 53 - "fileio.py"
Cohesion: 0.18
Nodes (15): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+7 more)

### Community 54 - "seo_pages.py"
Cohesion: 0.15
Nodes (12): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), ld_script(), Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60, _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the (+4 more)

### Community 55 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (14): eberhart_russell(), envs: either one t x r block per environment (replicated data), or a single geno, _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij +, (MS genotypes, MS error, r) of a genotype x replication matrix, via statsmodels (+6 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "Result"
Cohesion: 0.09
Nodes (22): add_assumption_checks(), compute_checks(), Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, Insert the 'Assumption checks' table (and its note) right after the ANOVA table, _safe(), _verdict() (+14 more)

### Community 58 - "test_exports.py"
Cohesion: 0.27
Nodes (12): _as_number(), export_xlsx(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports() (+4 more)

### Community 59 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 60 - "convert.py"
Cohesion: 0.25
Nodes (13): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+5 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.17
Nodes (22): check_scale(), _noise(), open_and_run(), v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a val, A long-format sheet: factor columns, Rep, then one column per character (Yield ~, The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heig, run_sheet(), se_cell() (+14 more)

### Community 64 - "multivariate.py"
Cohesion: 0.19
Nodes (13): _check_columns(), mahalanobis_d2(), partial_correlation(), pca(), ndarray, Multivariate analyses.  - Partial correlation matrix (each pair controlling fo, Tocher's method (Rao 1952): returns (clusters as lists of indices, threshold θ)., traits: one genotypes x replications matrix per character (RBD). (+5 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 67 - "SK Stat: what to build next (pick the numbers you want)"
Cohesion: 0.17
Nodes (11): A. New analyses theses still need, B. Make the results more useful, C. Field and workflow tools, Careers and learning, D. Platform and quality (from roadmap 34–45), E. Outside the code (reach and trust), F. Companion tools beyond the analysis app (under the SK Stat name, linking back to it), Lab and field (+3 more)

### Community 68 - "__init__.py"
Cohesion: 0.24
Nodes (9): SK Stat statistical engine., _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x (+1 more)

### Community 70 - "_per_env"
Cohesion: 0.25
Nodes (8): _char_names(), _factor_names(), _names(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Exactly n factor names; missing ones default to A, B, C ..., combine(), One report from per-character results: headings are prefixed with the character.

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "feedback"
Cohesion: 0.15
Nodes (17): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), no_trailing_slash(), /analyses/' and the like move permanently (308) to the address without the slash, Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er (+9 more)

### Community 73 - "test_engine.py"
Cohesion: 0.20
Nodes (10): long_rbd(), parametrize, Cross-checks the engine against statsmodels / scipy reference implementations., test_latin_square(), test_line_tester_effects_sum_to_zero(), test_parse_blocks_empty_raises(), test_pooled_rbd_runs(), test_rbd_vs_statsmodels() (+2 more)

### Community 75 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 76 - "common.py"
Cohesion: 0.13
Nodes (19): generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, _z_row(), fmt(), fmt_p(), is_p_column(), _is_sig_column() (+11 more)

### Community 77 - "catalog"
Cohesion: 0.19
Nodes (14): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., esc(), group_slug(), home_html(), _icon() (+6 more)

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

### Community 80 - "McpServer"
Cohesion: 0.24
Nodes (7): _add_vary(), _describe(), McpServer, _rpc_error(), _text(), JSONResponse, Response

### Community 86 - "Pages"
Cohesion: 0.14
Nodes (10): group_slug(), Pages, Path, Organization and WebSite structured data, on every page., Closing sticker card with the mascot: opens the analysis when there is one, othe, Markdown guide for AI assistants (the llms.txt convention): what the site is and, The worked example, computed by the engine on first use and kept., Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section (+2 more)

### Community 93 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

## Knowledge Gaps
- **57 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+52 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `thesis.py`, `test_longform.py`, `test_realdata.py`, `labels`, `test_planning.py`, `test_new_modules.py`, `build`, `sig_mark`, `designs.py`, `multichar.py`, `test_advanced.py`, `test_reference_basic.py`, `missing_latin`, `test_inputs.py`, `compare.py`, `rbd`, `test_reference_genetics.py`, `test_exports.py`, `convert.py`, `multivariate.py`, `__init__.py`, `_per_env`, `common.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Why does `catalog()` connect `catalog` to `test_seo.py`, `server.py`, `modules.py`, `test_agent_ready.py`, `test_inputs.py`, `seo_pages.py`, `Pages`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Why does `AgentDocs` connect `AgentDocs` to `agent_discovery.py`, `_Markdown`, `McpServer`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _57 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07102040816326531 - nodes in this community are weakly interconnected._
- **Should `thesis.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._