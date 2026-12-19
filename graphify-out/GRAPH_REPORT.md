# Graph Report - sk-stat  (2026-12-19)

## Corpus Check
- 83 files · ~174,007 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1504 nodes · 3517 edges · 79 communities (72 shown, 7 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 45 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5e14498f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- test_longform.py
- add_assumption_checks
- test_realdata.py
- test_ui.py
- nonparametric.py
- Pages
- server.py
- test_planning.py
- modules.py
- Content
- test_advanced.py
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- breeding.py
- parse_matrix
- esc
- fileio.py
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
- common.py
- data_sheet_xlsx
- home_page.py
- test_seo.py
- test_share_nav.py
- labels
- drawCharts
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- Result
- test_inputs.py
- agent_discovery.py
- bind
- compare.py
- tests/test_assumptions.py
- test_char_tabs.py
- test_reference_genetics.py
- SK Stat: what to build next (pick the numbers you want)
- test_engine.py
- e2e/test_writeup.py
- sig_mark
- test_reference_basic.py
- _Markdown
- multichar.py
- test_celebrations.py
- test_tables_charts.py
- AgentDocs
- explain_error_action
- crd
- e2e/test_assumptions.py
- _per_env
- attachNesting
- HeadAsGet
- site_footer
- test_exports.py
- feedback
- probit.py
- prefers_markdown
- _load_env
- webmcp.js
- sitemap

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

## Communities (79 total, 7 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (46): alignNum(), animateCharts(), b64urlDecode(), b64urlEncode(), cellClass(), columnDecimals(), decodeShare(), encodeShare() (+38 more)

### Community 1 - "test_longform.py"
Cohesion: 0.05
Nodes (61): _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block() (+53 more)

### Community 2 - "add_assumption_checks"
Cohesion: 0.21
Nodes (11): add_assumption_checks(), compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, Insert the 'Assumption checks' table (and its note) right after the ANOVA table (+3 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.08
Nodes (74): cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table., Means share a letter exactly when the pair is not significantly different., table() (+66 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "nonparametric.py"
Cohesion: 0.19
Nodes (18): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+10 more)

### Community 6 - "Pages"
Cohesion: 0.10
Nodes (15): Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, Words people (and AI assistants) search with: other names for each analysis, and, full_title(), group_slug(), ld_script(), Pages, Path, Crawlable pages for search engines: one page per analysis (/analyses/<id>), one (+7 more)

### Community 7 - "server.py"
Cohesion: 0.09
Nodes (37): Markdown lines for llms.txt: the site pages that are not analyses., analyses_index(), analyses_section(), analysis_page(), bing_verification(), compare_page(), _content_page(), export() (+29 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.06
Nodes (30): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., _control(), _counts(), _groups(), _long() (+22 more)

### Community 10 - "Content"
Cohesion: 0.17
Nodes (9): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p (+1 more)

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
Cohesion: 0.14
Nodes (10): catalog(), Built once per process. Callers must treat the result as read-only., _call(), Doors for AI agents (isitagentready.com checks): Link headers, markdown pages, c, _rpc(), test_mcp_handshake_and_tools(), test_mcp_list_and_describe(), test_mcp_run_matches_http_api() (+2 more)

### Community 16 - "breeding.py"
Cohesion: 0.32
Nodes (7): generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul, test_fmt_p()

### Community 17 - "parse_matrix"
Cohesion: 0.18
Nodes (12): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix() (+4 more)

### Community 18 - "esc"
Cohesion: 0.18
Nodes (23): angle(), chartSVG(), contourMap(), css(), esc(), exportChart(), fieldHTML(), fieldMap() (+15 more)

### Community 19 - "fileio.py"
Cohesion: 0.21
Nodes (13): _cell_text(), _check_xlsx_zip(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results., Return the file as a grid of strings plus layout guesses for the UI., Drop trailing empty cells, leading/trailing empty rows and fully empty columns. (+5 more)

### Community 20 - "designs.py"
Cohesion: 0.19
Nodes (19): _factorial_ss(), _iterate_missing(), _ls_fit(), _missing_cells(), missing_latin(), missing_rbd(), natural_key(), _pairwise_sed() (+11 more)

### Community 21 - "run"
Cohesion: 0.13
Nodes (19): announce(), errorBox(), errorButtons(), getValues(), homeSearch(), httpErrorMessage(), insertUpload(), isLabelField() (+11 more)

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

### Community 35 - "common.py"
Cohesion: 0.12
Nodes (22): fmt(), fmt_p(), is_p_column(), _is_sig_column(), Any, Shared helpers: result builder, parsing, significance formatting., p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col (+14 more)

### Community 36 - "data_sheet_xlsx"
Cohesion: 0.11
Nodes (22): data_sheet_xlsx(), The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, check_text_size(), Raise a user-facing ValueError when pasted text is larger than SK Stat handles., analyze(), AnalyzeRequest, ExportRequest, FeedbackRequest (+14 more)

### Community 37 - "home_page.py"
Cohesion: 0.57
Nodes (6): esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final

### Community 38 - "test_seo.py"
Cohesion: 0.06
Nodes (28): _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, Google wants a stable icon URL at least 48 px; every page type declares the same, The landing page arrives as HTML, so it paints without layout shift and crawlers, _sitemap_paths() (+20 more)

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "labels"
Cohesion: 0.10
Nodes (36): eberhart_russell(), envs: either one t x r block per environment (replicated data), or a single geno, f_test(), labels(), _anova_rows(), augmented_rbd(), pooled_rbd(), matrix: rows = treatments, columns = replications (blocks). (+28 more)

### Community 41 - "drawCharts"
Cohesion: 0.19
Nodes (14): afterPrint(), applyTheme(), beforePrint(), bindNavResizer(), chartWidth(), cycleTheme(), drawCharts(), init() (+6 more)

### Community 42 - "test_reference_designs.py"
Cohesion: 0.37
Nodes (12): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_latin_square_se_cd(), test_rbd_se_cd_and_relative_efficiency() (+4 more)

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "Result"
Cohesion: 0.14
Nodes (8): A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Attach raw (unformatted) numbers for tests / downstream use., Result, _append(), Everything a thesis usually needs from one sheet: ANOVA of every character with, thesis_set()

### Community 47 - "test_inputs.py"
Cohesion: 0.15
Nodes (19): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table() (+11 more)

### Community 48 - "agent_discovery.py"
Cohesion: 0.22
Nodes (10): _add_vary(), _describe(), install(), McpServer, Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, _rpc_error(), _text(), FastAPI (+2 more)

### Community 49 - "bind"
Cohesion: 0.15
Nodes (25): bind(), blobToB64(), choosePick(), closePicks(), copyText(), copyWriteup(), download(), downloadChart() (+17 more)

### Community 50 - "compare.py"
Cohesion: 0.13
Nodes (26): _absorb(), compare_means(), critical_values(), letter_groups(), _letters_for(), letters_from_significance(), _pairwise_significance(), _range_cdf() (+18 more)

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.35
Nodes (13): assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_crd_checks_match_statsmodels_and_scipy(), test_factorial_checks_match_statsmodels_and_scipy(), test_latin_square_checks_match_statsmodels() (+5 more)

### Community 53 - "test_reference_genetics.py"
Cohesion: 0.24
Nodes (11): _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij +, (MS genotypes, MS error, r) of a genotype x replication matrix, via statsmodels, _rbd_ms(), test_genetic_correlations_from_covariance_anova() (+3 more)

### Community 54 - "SK Stat: what to build next (pick the numbers you want)"
Cohesion: 0.17
Nodes (11): A. New analyses theses still need, B. Make the results more useful, C. Field and workflow tools, Careers and learning, D. Platform and quality (from roadmap 34–45), E. Outside the code (reach and trust), F. Companion tools beyond the analysis app (under the SK Stat name, linking back to it), Lab and field (+3 more)

### Community 55 - "test_engine.py"
Cohesion: 0.12
Nodes (17): Cochran-Cox weighted t for comparisons involving two error terms:     t' = (w1*, Split plot in RBD. Rows = main x sub combinations, main factor (A) varying slowe, Strip plot (split block) in RBD. Same layout as split plot: rows A1B1..A1Bb, A2B, split_plot(), strip_plot(), _weighted_t(), long_rbd(), parametrize (+9 more)

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "sig_mark"
Cohesion: 0.16
Nodes (19): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+11 more)

### Community 58 - "test_reference_basic.py"
Cohesion: 0.15
Nodes (14): transform(), parametrize, Independent reference checks for the basic and non-parametric modules. Every com, Engine p values are shown to 4 dp, or as '< 0.0001' when below that., _same_p(), test_chigof_matches_scipy(), test_correlation_and_partial_correlation_p_values(), test_grubbs_critical_value_formula_for_various_n() (+6 more)

### Community 59 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics(), HTMLParser

### Community 60 - "multichar.py"
Cohesion: 0.21
Nodes (13): t_crit(), Weighted t over any number of (weight, error MS, error df) terms., _weighted_t_n(), identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a (+5 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.17
Nodes (22): check_scale(), _noise(), open_and_run(), v0.5 phase C3: decimal-aligned tables with sticky headers, and charts with a val, A long-format sheet: factor columns, Rep, then one column per character (Yield ~, The pixel length of every whisker is 2 x SE(m) on the same scale as the bar heig, run_sheet(), se_cell() (+14 more)

### Community 64 - "explain_error_action"
Cohesion: 0.28
Nodes (9): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, test_missing_plot_action_only_for_matching_modules(), test_missing_plot_error_carries_open_action(), test_python_jargon_is_translated() (+1 more)

### Community 65 - "crd"
Cohesion: 0.13
Nodes (20): clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, _add_comparison(), crd(), factorial(), latin_square(), matrix rows = treatment combinations with the FIRST factor varying slowest, F, SE and C.D. need a positive error mean square. (+12 more)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 67 - "_per_env"
Cohesion: 0.25
Nodes (8): _char_names(), _factor_names(), _names(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Exactly n factor names; missing ones default to A, B, C ..., combine(), One report from per-character results: headings are prefixed with the character.

### Community 68 - "attachNesting"
Cohesion: 0.43
Nodes (7): attachNesting(), attachSE(), chartItems(), natural(), reEsc(), sameChar(), splitChar()

### Community 70 - "site_footer"
Cohesion: 0.40
Nodes (5): _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the, Share with your batch': opens WhatsApp (the app on phones, WhatsApp Web on compu, share_link(), site_footer()

### Community 71 - "test_exports.py"
Cohesion: 0.27
Nodes (12): _as_number(), export_xlsx(), _number_format(), Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Exc, Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports() (+4 more)

### Community 72 - "feedback"
Cohesion: 0.12
Nodes (20): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err (+12 more)

### Community 73 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 75 - "prefers_markdown"
Cohesion: 0.40
Nodes (5): prefers_markdown(), _q_values(), True when the client names text/markdown and ranks it at least as high as text/h, parametrize, test_prefers_markdown()

### Community 76 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

## Knowledge Gaps
- **52 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+47 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_longform.py`, `add_assumption_checks`, `test_realdata.py`, `nonparametric.py`, `test_planning.py`, `test_advanced.py`, `build`, `breeding.py`, `designs.py`, `common.py`, `labels`, `test_inputs.py`, `compare.py`, `test_engine.py`, `sig_mark`, `test_reference_basic.py`, `multichar.py`, `crd`, `_per_env`, `test_exports.py`, `probit.py`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Why does `catalog()` connect `test_agent_ready.py` to `home_page.py`, `Pages`, `server.py`, `test_seo.py`, `modules.py`, `test_inputs.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _52 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07030527289546716 - nodes in this community are weakly interconnected._
- **Should `test_longform.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05311871227364185 - nodes in this community are weakly interconnected._