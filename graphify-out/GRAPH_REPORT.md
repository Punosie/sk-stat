# Graph Report - wt2  (2026-12-20)

## Corpus Check
- 86 files · ~180,023 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1591 nodes · 3707 edges · 96 communities (86 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 47 edges (avg confidence: 0.56)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c405b381`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- Pages
- multichar.py
- test_realdata.py
- test_ui.py
- genetics.py
- Content
- server.py
- test_planning.py
- modules.py
- nonparametric.py
- _per_env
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
- column_stats
- analyze
- _rows
- test_seo.py
- test_share_nav.py
- fileio.py
- bind
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- analyze
- seo_pages.py
- factorial
- compare.py
- toast
- test_engine.py
- rbd
- test_char_tabs.py
- test_inputs.py
- add_assumption_checks
- export_xlsx
- e2e/test_writeup.py
- _Markdown
- AgentDocs
- prism.py
- test_advanced.py
- test_celebrations.py
- test_tables_charts.py
- test_reference_basic.py
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- seo_content.py
- probit.py
- HeadAsGet
- test_new_modules.py
- lighthouse_summary.py
- test_reference_genetics.py
- breeding.py
- Result
- common.py
- home_page.py
- webmcp.js
- test_multichar_grid.py
- agent_discovery.py
- crd
- _ld_blocks
- sitemap
- _description
- _sitemap_paths
- prefers_markdown
- .llms_lines
- strip_headings
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- _load_env
- dose_response
- survival
- data_sheet_xlsx
- og_image_png

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 62 edges
3. `Example` - 50 edges
4. `load()` - 49 edges
5. `tsv()` - 44 edges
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

## Communities (96 total, 10 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (49): alignNum(), animateCharts(), attachNesting(), attachSE(), b64urlDecode(), b64urlEncode(), cellClass(), chartItems() (+41 more)

### Community 1 - "Pages"
Cohesion: 0.14
Nodes (10): group_slug(), Pages, Path, Organization and WebSite structured data, on every page., Closing sticker card with the mascot: opens the analysis when there is one, othe, Markdown guide for AI assistants (the llms.txt convention): what the site is and, The worked example, computed by the engine on first use and kept., Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section (+2 more)

### Community 2 - "multichar.py"
Cohesion: 0.06
Nodes (51): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+43 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (79): convert(), cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different. (+71 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "genetics.py"
Cohesion: 0.12
Nodes (24): f_test(), _components(), diallel(), _diallel_cells(), genetic_correlations(), genetic_parameters(), _griffing(), line_tester() (+16 more)

### Community 6 - "Content"
Cohesion: 0.21
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.07
Nodes (53): analyses_index(), analyses_section(), analysis_page(), bing_verification(), canonical_host(), cdn_cache(), client_ip(), compare_page() (+45 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.07
Nodes (28): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _counts(), _groups(), _missing_matrix() (+20 more)

### Community 10 - "nonparametric.py"
Cohesion: 0.13
Nodes (23): _clean(), _exact_two_sided(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ, Σ (t³ − t) over groups of tied values. (+15 more)

### Community 11 - "_per_env"
Cohesion: 0.14
Nodes (14): _char_names(), _character_name(), _factor_names(), _names(), _per_character(), _per_env(), A block's own name: a first line holding one word or phrase and no numbers (e.g., Grid layout with one block per character (blank line between): each block is ana (+6 more)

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
Cohesion: 0.14
Nodes (10): catalog(), Built once per process. Callers must treat the result as read-only., _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api() (+2 more)

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "parse_matrix"
Cohesion: 0.18
Nodes (12): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix() (+4 more)

### Community 18 - "esc"
Cohesion: 0.18
Nodes (23): angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML(), fieldMap() (+15 more)

### Community 19 - "sig_mark"
Cohesion: 0.17
Nodes (19): chi_contingency(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression() (+11 more)

### Community 20 - "designs.py"
Cohesion: 0.17
Nodes (24): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, t_crit(), _anova_rows(), augmented_rbd(), _factorial_ss(), _iterate_missing(), _ls_fit() (+16 more)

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

### Community 35 - "column_stats"
Cohesion: 0.29
Nodes (7): _anderson_darling(), _clean_groups(), column_stats(), A² for normality with estimated mean/SD and its p-value (D'Agostino & Stephens 1, test_column_stats_and_normality(), A² and the D'Agostino & Stephens (1986) p (as in R nortest::ad.test) vs statsmod, test_anderson_darling_matches_statsmodels_on_every_branch()

### Community 36 - "analyze"
Cohesion: 0.13
Nodes (21): check_text_size(), Raise a user-facing ValueError when pasted text is larger than SK Stat handles., analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet() (+13 more)

### Community 37 - "_rows"
Cohesion: 0.31
Nodes (14): one_way_anova(), _pg(), Unrounded table rows (the browser gets values rounded for display)., Independent reference: nested scipy.integrate.quad over chi(df) and the shared c, _ref_dunnett_cdf(), _rows(), test_dunnett_plantgrowth_exact_critical_value_and_pvalues(), test_dunnett_unequal_n_matches_reference_and_is_deterministic() (+6 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "fileio.py"
Cohesion: 0.18
Nodes (15): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+7 more)

### Community 41 - "bind"
Cohesion: 0.10
Nodes (31): afterPrint(), applyTheme(), beforePrint(), bind(), bindNavResizer(), chartWidth(), choosePick(), closePicks() (+23 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.37
Nodes (12): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_latin_square_se_cd(), test_rbd_se_cd_and_relative_efficiency() (+4 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "analyze"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "seo_pages.py"
Cohesion: 0.15
Nodes (12): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), ld_script(), Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60, _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the (+4 more)

### Community 47 - "factorial"
Cohesion: 0.15
Nodes (14): factorial(), latin_square(), natural_key(), matrix rows = treatment combinations with the FIRST factor varying slowest, Sort 'T2' before 'T10'., F, SE and C.D. need a positive error mean square., Split-split plot with main plots in RBD (Gomez & Gomez 1984, ch. 3).     Rows =, Simple-effect comparisons for the split-split plot; m = cell means (a x b x c). (+6 more)

### Community 48 - "compare.py"
Cohesion: 0.12
Nodes (22): _absorb(), dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+14 more)

### Community 49 - "toast"
Cohesion: 0.16
Nodes (19): blobToB64(), download(), downloadChart(), downloadCSV(), downloadSheet(), downloadXLSX(), exportToast(), fileStem() (+11 more)

### Community 50 - "test_engine.py"
Cohesion: 0.10
Nodes (28): compare_means(), critical_values(), letter_groups(), Return a function crit(p) giving the critical difference for two means that, Contiguous-range letter assignment on means sorted in descending order.     Ret, Return rows [name, mean, group] in descending order of mean, plus crit info., Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*, Weighted t over any number of (weight, error MS, error df) terms. (+20 more)

### Community 51 - "rbd"
Cohesion: 0.28
Nodes (16): matrix: rows = treatments, columns = replications (blocks)., rbd(), assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_crd_checks_match_statsmodels_and_scipy() (+8 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.16
Nodes (21): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+13 more)

### Community 54 - "add_assumption_checks"
Cohesion: 0.21
Nodes (11): add_assumption_checks(), compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, Insert the 'Assumption checks' table (and its note) right after the ANOVA table (+3 more)

### Community 55 - "export_xlsx"
Cohesion: 0.27
Nodes (12): _as_number(), export_xlsx(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports() (+4 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "prism.py"
Cohesion: 0.16
Nodes (17): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _bars_chart(), _effect_coding(), _err(), _pairwise(), ndarray, Advanced analyses with publication graphs: column statistics and normality, outl (+9 more)

### Community 60 - "test_advanced.py"
Cohesion: 0.18
Nodes (17): multi_character(), fisher_exact(), _check_against_statsmodels(), _oats_subset(), parametrize, Advanced analyses and the quick-paste multi-character module, checked against pu, re_fullmatch(), test_fisher_exact_tea_tasting_matches_r() (+9 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.17
Nodes (22): check_scale(), _noise(), open_and_run(), v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a val, A long-format sheet: factor columns, Rep, then one column per character (Yield ~, The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heig, run_sheet(), se_cell() (+14 more)

### Community 63 - "test_reference_basic.py"
Cohesion: 0.10
Nodes (22): chi_goodness(), transform(), friedman(), matrix: rows = treatments, columns = blocks (replications)., grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_friedman_rounding_times_matches_r(), parametrize (+14 more)

### Community 64 - "parametrize"
Cohesion: 0.20
Nodes (10): parametrize, Ahrefs: 'article page missing Article schema' and 'missing machine-readable date, test_analysis_page_links_to_example_and_wizard(), test_article_pages_have_article_schema_and_dates(), test_bing_verification_file_answers_on_every_host(), test_content_pages_have_their_own_share_image(), test_every_page_has_the_grouped_footer(), test_fonts_preloaded_to_avoid_layout_shift() (+2 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 68 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 70 - "test_new_modules.py"
Cohesion: 0.22
Nodes (13): anova(), _probit_reference(), parametrize, Validation of the non-parametric, multivariate, probit, stability, generation-me, _rbd_long(), test_augmented_design_kling_matches_ols(), test_eberhart_russell_omer_sorghum(), test_mahalanobis_d2_matches_scipy_with_error_covariance() (+5 more)

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "test_reference_genetics.py"
Cohesion: 0.24
Nodes (12): _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij +, (MS genotypes, MS error, r) of a genotype x replication matrix, via statsmodels, _rbd_ms(), test_diallel_standard_errors_and_model2_components() (+4 more)

### Community 73 - "breeding.py"
Cohesion: 0.20
Nodes (11): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+3 more)

### Community 75 - "Result"
Cohesion: 0.17
Nodes (5): A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use., Result

### Community 76 - "common.py"
Cohesion: 0.14
Nodes (19): fmt(), fmt_p(), is_p_column(), _is_sig_column(), Any, Shared helpers: result builder, parsing, significance formatting., p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col (+11 more)

### Community 77 - "home_page.py"
Cohesion: 0.57
Nodes (6): esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.35
Nodes (10): _fields(), _grid(), parametrize, Several characters in the grid layout (one row per treatment combination, one co, _tables(), test_a_wrong_block_is_named_in_the_error(), test_api_and_export_of_several_characters(), test_blocks_without_names_are_numbered_and_heading_rows_still_skipped() (+2 more)

### Community 80 - "agent_discovery.py"
Cohesion: 0.23
Nodes (9): _add_vary(), _describe(), install(), McpServer, Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, _rpc_error(), _text(), FastAPI (+1 more)

### Community 81 - "crd"
Cohesion: 0.22
Nodes (9): _add_comparison(), crd(), pooled_rbd(), Combined analysis of the same RBD repeated over environments (years / locations), groups: one list of observations per treatment (unequal replication allowed)., test_constant_data_does_not_crash(), test_crd_unequal_vs_scipy(), test_pooled_rbd_runs() (+1 more)

### Community 82 - "_ld_blocks"
Cohesion: 0.38
Nodes (7): _ld_blocks(), test_comparison_pages_state_independence_and_limits(), test_every_seo_page_has_organization_website_and_breadcrumbs(), test_glossary_has_defined_terms_and_anchors(), test_guide_page_structure(), test_guides_have_dated_structured_data_and_visible_faq(), _text()

### Community 83 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 84 - "_description"
Cohesion: 0.53
Nodes (6): _description(), test_analysis_page_title_and_description_lengths(), test_home_head(), test_index_faq_and_section_titles(), test_sitemap_lists_new_pages_and_every_url_is_a_good_page(), _title()

### Community 85 - "_sitemap_paths"
Cohesion: 0.20
Nodes (10): The site never links the owner's GitHub (third-party attributions on /licenses p, Every sitemap page is linked from at least one other page (the footer, the home, Ahrefs 'page has links to redirect': link to the final address, not one that ans, Ahrefs: 'page has only one dofollow incoming internal link' (footer links aside,, _sitemap_paths(), test_every_page_has_at_least_two_internal_links_in(), test_internal_links_resolve(), test_no_links_to_known_redirects() (+2 more)

### Community 86 - "prefers_markdown"
Cohesion: 0.40
Nodes (5): prefers_markdown(), _q_values(), True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown()

### Community 87 - ".llms_lines"
Cohesion: 0.40
Nodes (4): Markdown lines for llms.txt: the site pages that are not analyses., llms_full_txt(), llms_txt(), Short guide to the site for AI assistants (llmstxt.org convention).

### Community 88 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 91 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 92 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 93 - "survival"
Cohesion: 0.40
Nodes (5): _km(), records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox), survival(), test_kaplan_meier_and_logrank_aml_match_r(), test_survival_hazard_ratio_ci_uses_exact_normal_quantile()

### Community 94 - "data_sheet_xlsx"
Cohesion: 0.50
Nodes (4): data_sheet_xlsx(), The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, The standard data sheet with a worked example (or headings only) and the filling, template()

### Community 95 - "og_image_png"
Cohesion: 0.50
Nodes (4): og_image_png(), The share-preview image of one content page (/og/analyses/rbd.png for /analyses/, Render a content page once so that its title is known (Pages._page records it)., _render_for_og()

## Knowledge Gaps
- **48 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+43 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `multichar.py`, `test_realdata.py`, `genetics.py`, `test_planning.py`, `nonparametric.py`, `_per_env`, `build`, `sig_mark`, `designs.py`, `column_stats`, `_rows`, `factorial`, `test_engine.py`, `rbd`, `test_inputs.py`, `add_assumption_checks`, `export_xlsx`, `prism.py`, `test_advanced.py`, `test_reference_basic.py`, `probit.py`, `breeding.py`, `common.py`, `crd`, `dose_response`, `survival`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Why does `catalog()` connect `test_agent_ready.py` to `Pages`, `analyze`, `test_seo.py`, `server.py`, `modules.py`, `home_page.py`, `seo_pages.py`, `test_inputs.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Why does `Plots` connect `multichar.py` to `_per_env`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _48 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07102040816326531 - nodes in this community are weakly interconnected._
- **Should `Pages` be split into smaller, more focused modules?**
  _Cohesion score 0.13768115942028986 - nodes in this community are weakly interconnected._