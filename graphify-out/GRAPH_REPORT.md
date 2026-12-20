# Graph Report - sk-stat  (2026-12-20)

## Corpus Check
- 121 files · ~207,929 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1820 nodes · 4147 edges · 109 communities (99 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 52 edges (avg confidence: 0.58)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6b6b89c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- Pages
- convert.py
- test_realdata.py
- test_ui.py
- export_xlsx
- Content
- server.py
- test_planning.py
- modules.py
- test_reference_basic.py
- Director
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- parse_matrix
- esc
- feedback
- crd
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
- manifest.json
- pull_request_template.md
- route
- designs.py
- analyze
- ui.jsx
- test_seo.py
- test_share_nav.py
- package.json
- bind
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- seo_pages.py
- Result
- test_engine.py
- toast
- prism.py
- rbd
- test_char_tabs.py
- test_inputs.py
- multichar.py
- SK Stat capture library
- e2e/test_writeup.py
- _Markdown
- AgentDocs
- test_advanced.py
- cursor.js
- test_celebrations.py
- test_tables_charts.py
- _augmented
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- seo_content.py
- fileio.py
- HeadAsGet
- _per_character
- lighthouse_summary.py
- add_assumption_checks
- SK Stat: what to build next (pick the numbers you want)
- sig_mark
- labels
- home_page.py
- webmcp.js
- test_multichar_grid.py
- agent_discovery.py
- test_reference_genetics.py
- _ld_blocks
- sitemap
- _description
- _sitemap_paths
- prefers_markdown
- compare.py
- test_new_modules.py
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- factorial
- __init__.py
- multi-character/README.md
- render.mjs
- audio_prep.py
- prepare.mjs
- SK Stat launch film (Remotion)
- voiceover.py
- not_found_handler
- _load_env
- strip_headings
- Findings from recording the capture library (20 Dec 2026)
- common.py
- column_stats
- grubbs
- field_info.py
- dose_response
- survival

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 62 edges
3. `load()` - 51 edges
4. `Example` - 50 edges
5. `tsv()` - 46 edges
6. `sig_mark()` - 39 edges
7. `esc()` - 37 edges
8. `labels()` - 32 edges
9. `open_module()` - 30 edges
10. `analyze()` - 30 edges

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

## Communities (109 total, 10 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (49): alignNum(), animateCharts(), attachNesting(), attachSE(), b64urlDecode(), b64urlEncode(), cellClass(), chartItems() (+41 more)

### Community 1 - "Pages"
Cohesion: 0.14
Nodes (10): group_slug(), Pages, Path, Organization and WebSite structured data, on every page., Closing sticker card with the mascot: opens the analysis when there is one, othe, Markdown guide for AI assistants (the llms.txt convention): what the site is and, The worked example, computed by the engine on first use and kept., Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section (+2 more)

### Community 2 - "convert.py"
Cohesion: 0.07
Nodes (36): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+28 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.07
Nodes (91): convert(), parse(), Return the plots if `text` is a long-format sheet with label columns, else None, cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables. (+83 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "export_xlsx"
Cohesion: 0.27
Nodes (12): _as_number(), export_xlsx(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports() (+4 more)

### Community 6 - "Content"
Cohesion: 0.21
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.07
Nodes (47): Markdown lines for llms.txt: the site pages that are not analyses., data_sheet_xlsx(), TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = trea, The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, table_layout_example(), analyses_index(), analyses_section(), analysis_page() (+39 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.09
Nodes (21): _char_names(), _control(), _counts(), _factor_names(), _groups(), _names(), _num(), _path_run() (+13 more)

### Community 10 - "test_reference_basic.py"
Cohesion: 0.09
Nodes (35): chi_goodness(), _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray (+27 more)

### Community 11 - "Director"
Cohesion: 0.09
Nodes (15): Director, _ease(), export_brand(), load_manifest(), main(), Path, Record the SK Stat capture library: one short, clean clip per shot from the live, Smoothly scroll so the element sits at `where` of the viewport height (only if i (+7 more)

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
Cohesion: 0.13
Nodes (11): catalog(), Built once per process. Callers must treat the result as read-only., _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api() (+3 more)

### Community 16 - "Audit"
Cohesion: 0.10
Nodes (16): _long(), run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the, run() that takes the long-format route when the sheet has label columns; a sheet, _sheet(), Audit, Finding, HttpFetcher, LocalFetcher (+8 more)

### Community 17 - "parse_matrix"
Cohesion: 0.13
Nodes (16): _cols(), _diallel_entries(), _missing_matrix(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c (+8 more)

### Community 18 - "esc"
Cohesion: 0.18
Nodes (23): angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML(), fieldMap() (+15 more)

### Community 19 - "feedback"
Cohesion: 0.15
Nodes (17): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), no_trailing_slash(), /analyses/' and the like move permanently (308) to the address without the slash, Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er (+9 more)

### Community 20 - "crd"
Cohesion: 0.15
Nodes (14): _add_comparison(), crd(), latin_square(), natural_key(), pooled_rbd(), Sort 'T2' before 'T10'., F, SE and C.D. need a positive error mean square., Combined analysis of the same RBD repeated over environments (years / locations) (+6 more)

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

### Community 32 - "manifest.json"
Cohesion: 0.25
Nodes (6): main(), Tell IndexNow search engines (Bing — and through it ChatGPT search, Copilot, Duc, clips, fps, generator, site

### Community 34 - "route"
Cohesion: 0.21
Nodes (18): buildNav(), enter(), groupSlug(), hasExample(), hashId(), hashParam(), hashShare(), moduleCard() (+10 more)

### Community 35 - "designs.py"
Cohesion: 0.16
Nodes (25): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, t_crit(), _anova_rows(), augmented_rbd(), _factorial_ss(), _iterate_missing(), _ls_fit() (+17 more)

### Community 36 - "analyze"
Cohesion: 0.17
Nodes (16): analyze(), AnalyzeRequest, ExportRequest, FeedbackRequest, filled_sheet(), Parse an uploaded CSV/TSV/TXT/XLSX file into a grid the UI can paste into a fiel, A converted standard sheet (tab-separated, heading first) as a workbook ready to, Draft thesis text (results, methods, references) for a design analysis, from the (+8 more)

### Community 37 - "ui.jsx"
Cohesion: 0.11
Nodes (43): BrowserShot(), PhoneShot(), Captions(), Chip(), clamp, ease, KineticTitle(), Logo() (+35 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "package.json"
Cohesion: 0.09
Nodes (21): dependencies, react, react-dom, remotion, @remotion/cli, @remotion/media-utils, @remotion/renderer, description (+13 more)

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

### Community 46 - "seo_pages.py"
Cohesion: 0.15
Nodes (12): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), ld_script(), Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60, _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the (+4 more)

### Community 47 - "Result"
Cohesion: 0.10
Nodes (25): transform(), f_test(), A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Result, genetic_correlations(), genetic_parameters() (+17 more)

### Community 48 - "test_engine.py"
Cohesion: 0.10
Nodes (28): compare_means(), critical_values(), letter_groups(), Return a function crit(p) giving the critical difference for two means that, Contiguous-range letter assignment on means sorted in descending order.     Ret, Return rows [name, mean, group] in descending order of mean, plus crit info., Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*, Weighted t over any number of (weight, error MS, error df) terms. (+20 more)

### Community 49 - "toast"
Cohesion: 0.16
Nodes (19): blobToB64(), download(), downloadChart(), downloadCSV(), downloadSheet(), downloadXLSX(), exportToast(), fileStem() (+11 more)

### Community 50 - "prism.py"
Cohesion: 0.12
Nodes (24): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, Quantile of the studentized range distribution (cached across requests)., srange_cdf(), srange_ppf(), _bars_chart(), _effect_coding(), _err() (+16 more)

### Community 51 - "rbd"
Cohesion: 0.28
Nodes (16): matrix: rows = treatments, columns = replications (blocks)., rbd(), assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_crd_checks_match_statsmodels_and_scipy() (+8 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.14
Nodes (23): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+15 more)

### Community 54 - "multichar.py"
Cohesion: 0.31
Nodes (9): identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role(), _split() (+1 more)

### Community 55 - "SK Stat capture library"
Cohesion: 0.33
Nodes (5): Adding a shot, Brand assets (`marketing/brand/`), How it works, Output (`marketing/captures/`, media not committed), SK Stat capture library

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "test_advanced.py"
Cohesion: 0.18
Nodes (26): fisher_exact(), one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg(), parametrize, Advanced analyses and the quick-paste multi-character module, checked against pu, Unrounded table rows (the browser gets values rounded for display). (+18 more)

### Community 60 - "cursor.js"
Cohesion: 0.60
Nodes (3): mount(), promote(), touch()

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.17
Nodes (22): check_scale(), _noise(), open_and_run(), v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a val, A long-format sheet: factor columns, Rep, then one column per character (Yield ~, The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heig, run_sheet(), se_cell() (+14 more)

### Community 63 - "_augmented"
Cohesion: 0.33
Nodes (6): _augmented(), Augmented design: one plot per row as block, entry, then one value per character, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, _records_multi(), _split(), _survival_records()

### Community 64 - "parametrize"
Cohesion: 0.20
Nodes (10): parametrize, Ahrefs: 'article page missing Article schema' and 'missing machine-readable date, test_analysis_page_links_to_example_and_wizard(), test_article_pages_have_article_schema_and_dates(), test_bing_verification_file_answers_on_every_host(), test_content_pages_have_their_own_share_image(), test_every_page_has_the_grouped_footer(), test_fonts_preloaded_to_avoid_layout_shift() (+2 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 68 - "fileio.py"
Cohesion: 0.21
Nodes (13): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+5 more)

### Community 70 - "_per_character"
Cohesion: 0.33
Nodes (6): _character_name(), _per_character(), Pasted text split at blank lines: a list of blocks, each a list of its lines., A block's own name: a first line holding one word or phrase and no numbers (e.g., Grid layout with one block per character (blank line between): each block is ana, _text_blocks()

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "add_assumption_checks"
Cohesion: 0.21
Nodes (11): add_assumption_checks(), compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, Insert the 'Assumption checks' table (and its note) right after the ANOVA table (+3 more)

### Community 73 - "SK Stat: what to build next (pick the numbers you want)"
Cohesion: 0.17
Nodes (11): A. New analyses theses still need, B. Make the results more useful, C. Field and workflow tools, Careers and learning, D. Platform and quality (from roadmap 34–45), E. Outside the code (reach and trust), F. Companion tools beyond the analysis app (under the SK Stat name, linking back to it), Lab and field (+3 more)

### Community 75 - "sig_mark"
Cohesion: 0.21
Nodes (13): chi_contingency(), Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X)., regression(), t_one_sample(), t_paired(), t_two_sample(), sig_mark(), test_basic_statistics_match_published_r_outputs() (+5 more)

### Community 76 - "labels"
Cohesion: 0.11
Nodes (27): correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., fmt_p(), labels(), p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals. (+19 more)

### Community 77 - "home_page.py"
Cohesion: 0.57
Nodes (6): esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.14
Nodes (26): _default(), _diallel_shift(), _fields(), _grid(), parametrize, Several characters in the grid layout (one row per treatment combination, one co, Diallel rows: female, male, then replications; only the replication values chang, The same table with every number moved by `by` (a second, different character); (+18 more)

### Community 80 - "agent_discovery.py"
Cohesion: 0.22
Nodes (10): _add_vary(), _describe(), install(), McpServer, Machine-readable doors into SK Stat for AI agents.  - Link headers on the home p, _rpc_error(), _text(), FastAPI (+2 more)

### Community 81 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (16): diallel(), _diallel_cells(), Ordered (i, j) cells (0-based) that the method requires., Griffing's (1956) diallel analysis, Model I (fixed), with entries in an RBD., _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co (+8 more)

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

### Community 87 - "compare.py"
Cohesion: 0.14
Nodes (17): _absorb(), dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+9 more)

### Community 88 - "test_new_modules.py"
Cohesion: 0.12
Nodes (23): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+15 more)

### Community 91 - "factorial"
Cohesion: 0.25
Nodes (8): factorial(), matrix rows = treatment combinations with the FIRST factor varying slowest, Split-split plot with main plots in RBD (Gomez & Gomez 1984, ch. 3).     Rows =, Simple-effect comparisons for the split-split plot; m = cell means (a x b x c)., _se_cd_row(), split_split_plot(), _split_split_simple(), test_factorial_three_factor_vs_statsmodels()

### Community 92 - "__init__.py"
Cohesion: 0.24
Nodes (9): SK Stat statistical engine., _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x (+1 more)

### Community 94 - "render.mjs"
Cohesion: 0.20
Nodes (8): browser, chrome, fps, here, only, outDir, stills, take

### Community 95 - "audio_prep.py"
Cohesion: 0.29
Nodes (9): beat_map(), beats(), decode(), ff(), ndarray, Path, Hand-made sound effects (ffmpeg synthesis, nothing downloaded) and a beat map fo, Tempo and beat grid from the onset-strength envelope (spectral flux + autocorrel (+1 more)

### Community 96 - "prepare.mjs"
Cohesion: 0.29
Nodes (5): brand, caps, here, marketing, pub

### Community 97 - "SK Stat launch film (Remotion)"
Cohesion: 0.33
Nodes (5): Assets and licences, Build, Outputs (`out/`, not committed), SK Stat launch film (Remotion), Story

### Community 98 - "voiceover.py"
Cohesion: 0.47
Nodes (5): duration(), line(), main(), Path, Voiceover takes for the SK Stat film (Microsoft neural voice via edge-tts).

### Community 99 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

### Community 100 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 101 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 102 - "Findings from recording the capture library (20 Dec 2026)"
Cohesion: 0.40
Nodes (4): Design gaps, Findings from recording the capture library (20 Dec 2026), Functional bugs, UI / UX issues

### Community 103 - "common.py"
Cohesion: 0.24
Nodes (9): fmt(), is_p_column(), _is_sig_column(), Any, Shared helpers: result builder, parsing, significance formatting., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col, Attach raw (unformatted) numbers for tests / downstream use., _show_p_values() (+1 more)

### Community 104 - "column_stats"
Cohesion: 0.25
Nodes (8): _anderson_darling(), _clean_groups(), column_stats(), A² for normality with estimated mean/SD and its p-value (D'Agostino & Stephens 1, test_column_stats_and_normality(), A² and the D'Agostino & Stephens (1986) p (as in R nortest::ad.test) vs statsmod, test_anderson_darling_matches_statsmodels_on_every_branch(), test_normality_tests_match_scipy()

### Community 105 - "grubbs"
Cohesion: 0.33
Nodes (6): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_grubbs_finds_the_planted_outlier(), NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula()

### Community 106 - "field_info.py"
Cohesion: 0.40
Nodes (4): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down.

### Community 107 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 108 - "survival"
Cohesion: 0.40
Nodes (5): _km(), records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox), survival(), test_kaplan_meier_and_logrank_aml_match_r(), test_survival_hazard_ratio_ci_uses_exact_normal_quantile()

## Knowledge Gaps
- **103 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+98 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `convert.py`, `test_realdata.py`, `export_xlsx`, `test_planning.py`, `test_reference_basic.py`, `build`, `crd`, `designs.py`, `test_engine.py`, `prism.py`, `rbd`, `test_inputs.py`, `multichar.py`, `test_advanced.py`, `add_assumption_checks`, `sig_mark`, `labels`, `test_reference_genetics.py`, `test_new_modules.py`, `factorial`, `__init__.py`, `common.py`, `column_stats`, `grubbs`, `dose_response`, `survival`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Why does `Page` connect `Audit` to `Director`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Why does `_sheet()` connect `Audit` to `modules.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _103 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07102040816326531 - nodes in this community are weakly interconnected._
- **Should `Pages` be split into smaller, more focused modules?**
  _Cohesion score 0.13768115942028986 - nodes in this community are weakly interconnected._