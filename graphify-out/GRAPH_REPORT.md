# Graph Report - sk-stat  (2026-12-21)

## Corpus Check
- 89 files · ~714,278 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1721 nodes · 3970 edges · 90 communities (81 shown, 9 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 53 edges (avg confidence: 0.57)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `77822b0c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- longform.py
- thesis.py
- test_realdata.py
- test_ui.py
- common.py
- Content
- server.py
- test_planning.py
- modules.py
- Result
- Pages
- SK Stat
- build
- _fit_title
- test_agent_ready.py
- Audit
- test_new_modules.py
- esc
- feedback
- designs.py
- render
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
- test_advanced.py
- test_seo.py
- test_share_nav.py
- stars
- drawCharts
- test_reference_designs.py
- seo.js
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- _rows
- SK Stat: full site audit (live v0.5.8)
- two_way_anova
- downloadXLSX
- grubbs
- tests/test_assumptions.py
- test_char_tabs.py
- test_inputs.py
- assumptions.py
- strip_headings
- e2e/test_writeup.py
- _Markdown
- AgentDocs
- probit
- test_audit_fixes.py
- test_celebrations.py
- test_tables_charts.py
- test_reference_genetics.py
- parametrize
- SEO audit (SK Stat)
- e2e/test_assumptions.py
- seo_content.py
- home_page.py
- dunnett_cdf
- dose_response
- lighthouse_summary.py
- test_engine.py
- sitemap
- test_reference_basic.py
- field_info.py
- _load_env
- webmcp.js
- test_multichar_grid.py
- agent_discovery.py
- _ld_blocks
- _description
- _sitemap_paths
- prefers_markdown
- not_found_handler
- test_api_smoke.py
- test_every_page_type_declares_search_friendly_icons
- test_home_is_server_rendered
- parse_matrix

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 66 edges
3. `load()` - 51 edges
4. `Example` - 50 edges
5. `tsv()` - 46 edges
6. `sig_mark()` - 39 edges
7. `esc()` - 39 edges
8. `labels()` - 33 edges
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

## Communities (90 total, 9 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.06
Nodes (50): attachNesting(), attachSE(), AUTO_COUNTS, b64urlDecode(), b64urlEncode(), chartItems(), choosePick(), closePicks() (+42 more)

### Community 1 - "longform.py"
Cohesion: 0.06
Nodes (38): _blocks(), _char_names(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block(), Convert data in any of the usual layouts into the standard data sheet (one row p (+30 more)

### Community 2 - "thesis.py"
Cohesion: 0.16
Nodes (15): _augmented(), genetic_parameters(), path_analysis(), R: full correlation matrix of k variables; the LAST variable is the dependent (e, traits: list of t x r matrices (genotypes x replications), one per character., _append(), combine(), is_sheet() (+7 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.07
Nodes (91): convert(), parse(), Return the plots if `text` is a long-format sheet with label columns, else None, cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables. (+83 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "common.py"
Cohesion: 0.08
Nodes (38): correlation(), fmt(), fmt_p(), is_p_column(), _is_sig_column(), labels(), Any, Shared helpers: result builder, parsing, significance formatting. (+30 more)

### Community 6 - "Content"
Cohesion: 0.21
Nodes (8): clean_qa(), Content, _list(), plain(), _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, Questions and answers as plain text (subscript tags dropped), the same for the p, faq_ld()

### Community 7 - "server.py"
Cohesion: 0.07
Nodes (48): Markdown lines for llms.txt: the site pages that are not analyses., data_sheet_xlsx(), TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = trea, The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill, table_layout_example(), analyses_index(), analyses_section(), analysis_page() (+40 more)

### Community 8 - "test_planning.py"
Cohesion: 0.11
Nodes (28): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+20 more)

### Community 9 - "modules.py"
Cohesion: 0.06
Nodes (34): _char_names(), _character_name(), _control(), _counts(), _factor_names(), _groups(), _missing_matrix(), _names() (+26 more)

### Community 10 - "Result"
Cohesion: 0.10
Nodes (27): _check_counts(), chi_contingency(), chi_goodness(), descriptive(), _need(), _not_constant(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra (+19 more)

### Community 11 - "Pages"
Cohesion: 0.11
Nodes (12): group_slug(), Pages, Path, Organization and WebSite structured data, on every page., Closing sticker card with the mascot: opens the analysis when there is one, othe, Markdown guide for AI assistants (the llms.txt convention): what the site is and, The worked example, computed by the engine on first use and kept., Same rule as groupSlug() in app.js, so '/#section/<slug>' and '/analyses/section (+4 more)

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

### Community 17 - "test_new_modules.py"
Cohesion: 0.11
Nodes (25): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+17 more)

### Community 18 - "esc"
Cohesion: 0.12
Nodes (31): angle(), chartSVG(), contourMap(), css(), errorBox(), errorButtons(), esc(), fieldHTML() (+23 more)

### Community 19 - "feedback"
Cohesion: 0.15
Nodes (17): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), no_trailing_slash(), /analyses/' and the like move permanently (308) to the address without the slash, Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er (+9 more)

### Community 20 - "designs.py"
Cohesion: 0.08
Nodes (56): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the ANOVA table, clean_ss(), f_test(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, t_crit(), _add_comparison(), _anova_rows() (+48 more)

### Community 21 - "render"
Cohesion: 0.13
Nodes (18): alignNum(), animateCharts(), cellClass(), columnDecimals(), fitTables(), fixButtons(), inputSummary(), isPColumn() (+10 more)

### Community 22 - "make_icons.py"
Cohesion: 0.36
Nodes (9): font(), full_bleed(), main(), og_card(), Path, raster(), Regenerate the SK Stat raster icon set from the logo SVGs.  Setup (not an app, Opaque solid tile with the mascot scaled into the central `scale` zone. (+1 more)

### Community 23 - "test_tooltips.py"
Cohesion: 0.35
Nodes (10): hover(), open_and_run(), parametrize, Hover details on every graph type, and p values in place of significance marks., test_bar_and_point_tooltips(), test_every_graph_type_has_hover_details(), test_exported_svg_keeps_descriptions(), test_p_values_replace_significance_marks() (+2 more)

### Community 25 - "prism.py"
Cohesion: 0.17
Nodes (14): _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _err(), _pairwise(), Advanced analyses with publication graphs: column statistics and normality, outl, All-pairs multiple comparisons with pooled variance. Returns (rows, number of co (+6 more)

### Community 26 - "Example"
Cohesion: 0.08
Nodes (54): ex_arcsine(), ex_cd(), ex_gcorr(), ex_heritability(), ex_km(), ex_lxt(), ex_mann_whitney(), ex_normality() (+46 more)

### Community 27 - "bind"
Cohesion: 0.12
Nodes (44): alignColumns(), announce(), assumptionFix(), backupDraft(), backupKey(), bind(), carryTo(), clearAll() (+36 more)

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
Cohesion: 0.15
Nodes (12): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, full_title(), ld_script(), Crawlable pages for search engines: one page per analysis (/analyses/<id>), one, The <title>: the page's own title, plus ' | SK Stat' when that still fits in 60, _legal_page(), One footer for every page (the app, the /analyses, /faq and guide pages, and the (+4 more)

### Community 36 - "analyze"
Cohesion: 0.14
Nodes (19): check_text_size(), Raise a user-facing ValueError when pasted text is larger than SK Stat handles., analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet() (+11 more)

### Community 37 - "test_advanced.py"
Cohesion: 0.23
Nodes (12): fisher_exact(), _check_against_statsmodels(), _oats_subset(), parametrize, Advanced analyses and the quick-paste multi-character module, checked against pu, re_fullmatch(), test_fisher_exact_tea_tasting_matches_r(), test_fisher_relative_risk_ci_uses_exact_normal_quantile() (+4 more)

### Community 38 - "test_seo.py"
Cohesion: 0.08
Nodes (4): Search-engine pages: titles and descriptions fit search results, META ids exist,, _squash(), test_css_bundle_keeps_every_rule(), test_examples_match_independent_calculations()

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "stars"
Cohesion: 0.18
Nodes (10): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _km(), Significance summary: ns, *, **, ***, ****., records: (time, event 1/0, group). Kaplan-Meier per group; log-rank (Mantel-Cox), stars(), survival(), test_kaplan_meier_and_logrank_aml_match_r() (+2 more)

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

### Community 46 - "_rows"
Cohesion: 0.31
Nodes (14): one_way_anova(), _pg(), Unrounded table rows (the browser gets values rounded for display)., Independent reference: nested scipy.integrate.quad over chi(df) and the shared c, _ref_dunnett_cdf(), _rows(), test_dunnett_plantgrowth_exact_critical_value_and_pvalues(), test_dunnett_unequal_n_matches_reference_and_is_deterministic() (+6 more)

### Community 47 - "SK Stat: full site audit (live v0.5.8)"
Cohesion: 0.15
Nodes (12): 1. Security and availability, 2. Logic bugs, 3. Maths and statistical presentation, 4. UX journey, 5. UI bugs, 6. Edge cases not handled, 7. Legal, 8. General overview (UI/UX and theme) (+4 more)

### Community 48 - "two_way_anova"
Cohesion: 0.28
Nodes (9): _effect_coding(), ndarray, Grouped table: rows = levels of factor A; columns = levels of factor B, each wit, _sse(), two_way_anova(), test_two_way_anova_toothgrowth_matches_r(), test_two_way_unbalanced_type3_matches_statsmodels(), test_two_way_without_replicates_equals_rbd() (+1 more)

### Community 49 - "downloadXLSX"
Cohesion: 0.22
Nodes (13): blobToB64(), cellSafe(), download(), downloadChart(), downloadCSV(), downloadXLSX(), exportChart(), exportToast() (+5 more)

### Community 50 - "grubbs"
Cohesion: 0.25
Nodes (8): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_grubbs_finds_the_planted_outlier(), NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.31
Nodes (14): assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_constant_data_does_not_crash(), test_crd_checks_match_statsmodels_and_scipy(), test_factorial_checks_match_statsmodels_and_scipy() (+6 more)

### Community 53 - "test_inputs.py"
Cohesion: 0.16
Nodes (21): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run() (+13 more)

### Community 54 - "assumptions.py"
Cohesion: 0.24
Nodes (9): compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), tukey_nonadditivity() (+1 more)

### Community 55 - "strip_headings"
Cohesion: 0.29
Nodes (7): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), L3: after the heading row and label column are taken off, a bad cell is still na, test_cell_names_count_the_heading_row_and_label_column(), test_strip_headings_per_block()

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_Markdown"
Cohesion: 0.20
Nodes (5): html_to_markdown(), _Markdown, HTMLParser, A small HTML -> markdown pass for the site's own pages: headings, paragraphs, li, test_html_to_markdown_basics()

### Community 59 - "probit"
Cohesion: 0.33
Nodes (7): _fieller(), _fit(), probit(), ndarray, ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 60 - "test_audit_fixes.py"
Cohesion: 0.05
Nodes (43): normalise_grid(), Tidy a pasted table before any analysis reads it:     - European Excel: ';' bet, _formula_cells(), Fixes from the site audit of 20 Dec 2026 (docs/audit/2026-12-20-site-audit.md),, L2: four names for three treatments were silently replaced by T1, T2, T3., L6: the cards showed 47 analyses under 'Browse all 48 analyses'., M1: the Holm-adjusted p of every pairwise t-test equals statsmodels' multipletes, M1: ten unadjusted t-tests appeared by default, even after a non-significant F. (+35 more)

### Community 61 - "test_celebrations.py"
Cohesion: 0.33
Nodes (3): analyse(), v0.5 C2: the friendly 404 page and the one-time "Thesis-ready" toast., test_first_export_shows_thesis_ready_once()

### Community 62 - "test_tables_charts.py"
Cohesion: 0.12
Nodes (29): open_module(), v0.5.8: fixes from recording the capture library (docs/capture-findings-2026-12-, test_d1_share_note_shows_once(), test_d2_drafts_section_only_with_drafts(), test_u2_analyse_closes_the_example_toast(), test_u3_tabs_come_first_and_section_links_follow_the_tab(), test_u5_check_on_example_data_is_amber_with_clear_example(), check_scale() (+21 more)

### Community 63 - "test_reference_genetics.py"
Cohesion: 0.18
Nodes (14): line_tester(), Line x Tester analysis in RBD.     crosses: (l*t) x r matrix, rows ordered L1xT, test_line_tester_effects_sum_to_zero(), _ls_reference(), _lxt_reference(), parametrize, Independent references for the plant-breeding modules: genetic parameters and co, Griffing (1956) estimators are least squares for y_ij = mu + g_i + g_j + (s_ij + (+6 more)

### Community 64 - "parametrize"
Cohesion: 0.20
Nodes (10): parametrize, Ahrefs: 'article page missing Article schema' and 'missing machine-readable date, test_analysis_page_links_to_example_and_wizard(), test_article_pages_have_article_schema_and_dates(), test_bing_verification_file_answers_on_every_host(), test_content_pages_have_their_own_share_image(), test_every_page_has_the_grouped_footer(), test_fonts_preloaded_to_avoid_layout_shift() (+2 more)

### Community 65 - "SEO audit (SK Stat)"
Cohesion: 0.29
Nodes (6): 1. Crawl audit: local first, then live, 2. Lighthouse (lab performance, accessibility, best practices, SEO), 3. What only the owner can see, 4. Report, Known trade-offs on this site, SEO audit (SK Stat)

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 68 - "home_page.py"
Cohesion: 0.50
Nodes (7): _count(), esc(), group_slug(), home_html(), _icon(), module_card(), The landing page on '/', rendered on the server so the first paint is the final

### Community 69 - "dunnett_cdf"
Cohesion: 0.33
Nodes (6): dunnett_cdf(), _dunnett_crit(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., Two-sided Dunnett critical value d with P(max|T_i| < d) = conf.

### Community 70 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 71 - "lighthouse_summary.py"
Cohesion: 0.53
Nodes (5): main(), offenders(), Path, Summarise Lighthouse JSON reports (from `npx lighthouse ... --output=json`) as m, summarise()

### Community 72 - "test_engine.py"
Cohesion: 0.06
Nodes (53): holm(), Holm's step-down adjusted p values (family-wise error), in the input order; None, _absorb(), compare_means(), critical_values(), letter_groups(), _letters_for(), letters_from_significance() (+45 more)

### Community 73 - "sitemap"
Cohesion: 0.29
Nodes (5): Path, _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

### Community 75 - "test_reference_basic.py"
Cohesion: 0.09
Nodes (35): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+27 more)

### Community 76 - "field_info.py"
Cohesion: 0.40
Nodes (4): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down.

### Community 77 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 78 - "webmcp.js"
Cohesion: 0.70
Nodes (3): catalog(), execute(), find()

### Community 79 - "test_multichar_grid.py"
Cohesion: 0.06
Nodes (55): _as_number(), _cell_text(), _check_xlsx_zip(), _decode(), export_xlsx(), _is_number(), _neutralise_formulas(), _number_format() (+47 more)

### Community 80 - "agent_discovery.py"
Cohesion: 0.22
Nodes (10): _add_vary(), _describe(), install(), McpServer, Machine-readable doors into SK Stat for AI agents.  - Link headers on the home, _rpc_error(), _text(), FastAPI (+2 more)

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

### Community 87 - "not_found_handler"
Cohesion: 0.40
Nodes (5): not_found_handler(), _not_found_page(), A friendly 404 for people (HTML, with the mascot); API clients keep the JSON err, exception_handler, StarletteHTTPException

### Community 88 - "test_api_smoke.py"
Cohesion: 0.17
Nodes (7): _bad_values(), _defaults(), parametrize, Every module through the API: defaults, every select option, Windows line ending, test_bad_input_is_a_clean_400(), test_module_variants(), _variants()

### Community 93 - "parse_matrix"
Cohesion: 0.15
Nodes (14): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix() (+6 more)

## Knowledge Gaps
- **59 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `longform.py`, `thesis.py`, `test_realdata.py`, `common.py`, `test_planning.py`, `build`, `test_new_modules.py`, `designs.py`, `prism.py`, `test_advanced.py`, `stars`, `_rows`, `two_way_anova`, `grubbs`, `test_inputs.py`, `assumptions.py`, `probit`, `test_reference_genetics.py`, `dose_response`, `test_engine.py`, `test_reference_basic.py`, `test_multichar_grid.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Why does `AgentDocs` connect `AgentDocs` to `agent_discovery.py`, `_Markdown`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Why does `tsv()` connect `test_realdata.py` to `test_thesis_sheet.py`, `test_inputs.py`, `strip_headings`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.0611764705882353 - nodes in this community are weakly interconnected._
- **Should `longform.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06183574879227053 - nodes in this community are weakly interconnected._