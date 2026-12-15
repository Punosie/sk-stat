# Graph Report - sk-stat  (2026-12-16)

## Corpus Check
- 72 files · ~158,663 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1327 nodes · 3198 edges · 69 communities (65 shown, 4 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 39 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f35e36bb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- Result
- test_longform.py
- test_realdata.py
- test_ui.py
- test_new_modules.py
- Content
- server.py
- test_planning.py
- modules.py
- sig_mark
- test_advanced.py
- SK Stat
- build
- __init__.py
- common.py
- bind
- parse_matrix
- esc
- prism.py
- _split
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
- showHome
- startUpload
- check_text_size
- feedback
- test_seo.py
- test_share_nav.py
- _per_env
- downloadXLSX
- test_reference_designs.py
- catalog
- SK Stat — SEO keyword map (Dec 2026)
- tests/conftest.py
- fileio.py
- test_inputs.py
- test_reference_genetics.py
- compare.py
- designs.py
- tests/test_assumptions.py
- test_char_tabs.py
- cycleTheme
- test_exports.py
- probit.py
- e2e/test_writeup.py
- _load_env
- assumptions.py
- renderWizard
- breeding.py
- explain_error_action
- two_way_anova
- grubbs
- strip_headings
- dose_response
- e2e/test_assumptions.py
- .llms_lines
- sitemap

## God Nodes (most connected - your core abstractions)
1. `Result` - 84 edges
2. `bind()` - 59 edges
3. `Example` - 50 edges
4. `load()` - 48 edges
5. `tsv()` - 43 edges
6. `sig_mark()` - 39 edges
7. `esc()` - 36 edges
8. `labels()` - 32 edges
9. `open_module()` - 30 edges
10. `build()` - 29 edges

## Surprising Connections (you probably didn't know these)
- `AnalyzeRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `ExportRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `FeedbackRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `SheetRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py
- `UploadRequest` --uses--> `Content`  [INFERRED]
  app/server.py → app/content_pages.py

## Import Cycles
- None detected.

## Communities (69 total, 4 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.07
Nodes (49): afterPrint(), animateCharts(), b64urlDecode(), b64urlEncode(), beforePrint(), bindNavResizer(), cellClass(), chartItems() (+41 more)

### Community 1 - "Result"
Cohesion: 0.12
Nodes (19): f_test(), A report made of ordered sections (tables and notes), serialisable to JSON., Unrounded rows of the first table whose heading contains `heading`., A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers an, Result, genetic_correlations(), genetic_parameters(), line_tester() (+11 more)

### Community 2 - "test_longform.py"
Cohesion: 0.05
Nodes (61): _blocks(), _char_names(), convert(), _factor_names(), _ints(), _level_names(), _names(), _numeric_block() (+53 more)

### Community 3 - "test_realdata.py"
Cohesion: 0.12
Nodes (58): Split-split plot with main plots in RBD (Gomez & Gomez 1984, ch. 3).     Rows =, split_split_plot(), cell(), groups(), letters_consistent(), load(), Helpers shared by the API tests: bundled datasets and reading result tables., {name: set of letters} from a mean-comparison table. (+50 more)

### Community 4 - "test_ui.py"
Cohesion: 0.10
Nodes (39): assert_no_overflow(), Layout assertions shared by the Playwright tests., analyse(), _bg(), _first_polygon(), open_module(), parametrize, End-to-end UI tests with Playwright (Chromium). Run: python -m pytest tests/e2e (+31 more)

### Community 5 - "test_new_modules.py"
Cohesion: 0.08
Nodes (40): _clean(), _exact_two_sided(), friedman(), kruskal_wallis(), mann_whitney(), _mann_whitney_counts(), ndarray, Non-parametric (distribution-free) tests.  - Mann-Whitney U test (two independ (+32 more)

### Community 6 - "Content"
Cohesion: 0.06
Nodes (25): Glossary of the terms used in SK Stat results: (id, term, definition in HTML, re, clean_qa(), Content, _list(), plain(), Path, _qa_html(), Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog (+17 more)

### Community 7 - "server.py"
Cohesion: 0.12
Nodes (26): analyses_index(), analyses_section(), analysis_page(), compare_page(), _content_page(), faq_page(), favicon(), google_verification() (+18 more)

### Community 8 - "test_planning.py"
Cohesion: 0.12
Nodes (27): field_layout(), power_analysis(), Planning a field trial before it is sown: randomized field layouts with a field, Randomize a trial. For split plot / factorial, `treatments` is factor A and `sub, _rng(), _scenario(), _design(), _fit() (+19 more)

### Community 9 - "modules.py"
Cohesion: 0.08
Nodes (19): _control(), _counts(), _groups(), _long(), _num(), _path_run(), _plots(), Module registry: describes every analysis (for the UI) and maps form input to en (+11 more)

### Community 10 - "sig_mark"
Cohesion: 0.08
Nodes (44): chi_contingency(), chi_goodness(), correlation(), descriptive(), _r_crit(), Basic statistics: descriptive, t-tests, chi-square, correlation, regression, tra, columns: each inner list is one variable., Multiple linear regression Y = b0 + b1 X1 + ... (simple when one X). (+36 more)

### Community 11 - "test_advanced.py"
Cohesion: 0.14
Nodes (32): dunnett_cdf(), dunnett_pvalue(), P(max_i |T_i| < d) for treatment/control sample-size ratios r_i = n_i / n_0 and, Two-sided adjusted p-value for an observed |t| statistic., one_way_anova(), _check_against_statsmodels(), _oats_subset(), _pg() (+24 more)

### Community 12 - "SK Stat"
Cohesion: 0.09
Nodes (20): Code of conduct, Contributing, Pull requests, Reporting bugs and requesting features, Working on the code, 📚 Analyses, 📝 Changelog, ⚙️ Configuration (+12 more)

### Community 13 - "build"
Cohesion: 0.08
Nodes (53): build(), _cd_for(), _cvs(), _design(), _effect_sentences(), _effects(), _grid_means(), _group_tables() (+45 more)

### Community 14 - "__init__.py"
Cohesion: 0.11
Nodes (21): SK Stat statistical engine., identify(), multi_character(), _natural(), _num(), Quick-paste analysis of several characters at once. The user states the design a, Return (Y with shape k x t x r, character names, treatment names, description)., _role() (+13 more)

### Community 15 - "common.py"
Cohesion: 0.27
Nodes (8): fmt(), is_p_column(), _is_sig_column(), Any, Shared helpers: result builder, parsing, significance formatting., Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark col, Attach raw (unformatted) numbers for tests / downstream use., _show_p_values()

### Community 16 - "bind"
Cohesion: 0.15
Nodes (19): bind(), choosePick(), closePicks(), copyText(), copyWriteup(), hashId(), hideTip(), liveTips() (+11 more)

### Community 17 - "parse_matrix"
Cohesion: 0.18
Nodes (12): _cols(), _diallel_entries(), _ragged_cols(), Matrix pasted with variables in columns -> list of columns., Columns that may have different lengths (blank cells at the bottom)., Rows: female, male, replication values ... -> [(f, m, [values])]., cell_ref(), parse_matrix() (+4 more)

### Community 18 - "esc"
Cohesion: 0.22
Nodes (18): angle(), contourMap(), esc(), fieldHTML(), fieldMap(), fmtTick(), frame(), graphSVG() (+10 more)

### Community 19 - "prism.py"
Cohesion: 0.13
Nodes (20): A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the re, Sig, _anderson_darling(), _bars_chart(), _clean_groups(), column_stats(), _err(), fisher_exact() (+12 more)

### Community 20 - "_split"
Cohesion: 0.29
Nodes (7): _missing_matrix(), Augmented design: one plot per row as block, entry, value. A heading row is skip, Rows: time, event (1 = event, 0 = censored), optional group. A heading row is sk, Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/c, _records(), _split(), _survival_records()

### Community 21 - "run"
Cohesion: 0.33
Nodes (7): announce(), errorBox(), errorButtons(), run(), saveLast(), touchRecent(), verb()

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
Nodes (28): alignColumns(), assumptionFix(), backupDraft(), backupKey(), carryTo(), clearAll(), colLetter(), defaults() (+20 more)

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

### Community 34 - "showHome"
Cohesion: 0.24
Nodes (17): buildNav(), enter(), groupSlug(), hasExample(), hashParam(), hashShare(), heroArt(), moduleCard() (+9 more)

### Community 35 - "startUpload"
Cohesion: 0.29
Nodes (7): httpErrorMessage(), isLabelField(), readAsBase64(), renderUpload(), startUpload(), toggleWriteup(), uploadRows()

### Community 36 - "check_text_size"
Cohesion: 0.15
Nodes (17): check_text_size(), Raise a user-facing ValueError when pasted text is larger than SK Stat handles., analyze(), AnalyzeRequest, export(), ExportRequest, FeedbackRequest, filled_sheet() (+9 more)

### Community 37 - "feedback"
Cohesion: 0.15
Nodes (17): canonical_host(), cdn_cache(), client_ip(), email_configured(), feedback(), feedback_inbox(), Let Vercel's CDN keep pages, sitemap, robots and llms files; never API calls, er, The visitor's IP behind Vercel's proxy: first x-forwarded-for entry, else x-real (+9 more)

### Community 38 - "test_seo.py"
Cohesion: 0.09
Nodes (22): Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).  Co, _description(), _ld_blocks(), parametrize, Search-engine pages: titles and descriptions fit search results, META ids exist,, The site never links the owner's GitHub (third-party attributions on /licenses p, _sitemap_paths(), test_analysis_page_links_to_example_and_wizard() (+14 more)

### Community 39 - "test_share_nav.py"
Cohesion: 0.31
Nodes (7): analyse(), first_table(), open_module(), Share links, Back/Forward between analyses and result persistence across a reloa, test_example_link_keeps_the_previous_inputs_and_offers_to_restore_them(), test_result_survives_reload_and_forget_clears_it(), test_share_link_reruns_the_same_analysis()

### Community 40 - "_per_env"
Cohesion: 0.25
Nodes (8): _char_names(), _factor_names(), _names(), _per_env(), Sheet with Genotype and Environment columns: the analysis of each character from, Exactly n factor names; missing ones default to A, B, C ..., combine(), One report from per-character results: headings are prefixed with the character.

### Community 41 - "downloadXLSX"
Cohesion: 0.32
Nodes (8): blobToB64(), download(), downloadChart(), downloadCSV(), downloadSheet(), downloadXLSX(), fileStem(), svgToPng()

### Community 42 - "test_reference_designs.py"
Cohesion: 0.33
Nodes (13): _expect(), _plain(), Independent checks of SE(m), SE(d), C.D. (5% and 1%), Cochran-Cox weighted t and, terms: (weight, E, df); SE(d) = sqrt(2 sum(w E) / n); t' = sum(w E t_df) / sum(w, _se_rows(), test_crd_equal_replication(), test_crd_unequal_replication_pairwise_cd(), test_latin_square_se_cd() (+5 more)

### Community 43 - "catalog"
Cohesion: 0.25
Nodes (8): info_for(), options_for(), Text behind the ⓘ button of every input field: what the field means and what to, {value: {"desc": ..., "example": ...}} for a drop-down., catalog(), Built once per process. Callers must treat the result as read-only., test_every_field_has_an_explanation(), test_section_meta_covers_every_group()

### Community 44 - "SK Stat — SEO keyword map (Dec 2026)"
Cohesion: 0.29
Nodes (6): AI search, Findings, Guides (/guides/…), Keyword map, Recommended titles (≤60) and descriptions (≤155), SK Stat — SEO keyword map (Dec 2026)

### Community 45 - "tests/conftest.py"
Cohesion: 0.40
Nodes (5): analyze(), client(), fixture, Shared fixtures: an in-process API client and helpers to read result tables., POST a module request and return the JSON result (asserting HTTP 200).

### Community 46 - "fileio.py"
Cohesion: 0.14
Nodes (19): _as_number(), _cell_text(), _check_xlsx_zip(), data_sheet_xlsx(), _decode(), _is_number(), parse_upload(), File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results. (+11 more)

### Community 47 - "test_inputs.py"
Cohesion: 0.25
Nodes (13): parametrize, Input handling shared by every analysis: headings and labels in the data, explan, run(), table(), test_errors_name_the_field_or_cell(), test_heading_row_names_columns(), test_label_column_names_rows(), test_marks_become_p_values() (+5 more)

### Community 48 - "test_reference_genetics.py"
Cohesion: 0.13
Nodes (21): diallel(), _diallel_cells(), _griffing(), _mean_products(), ndarray, RBD analysis of covariance between traits X and Y (both t x r). Returns     (MP, Ordered (i, j) cells (0-based) that the method requires., Combining-ability analysis on the p x p table of entry means (cells outside the (+13 more)

### Community 49 - "compare.py"
Cohesion: 0.09
Nodes (34): _absorb(), compare_means(), critical_values(), _dunnett_crit(), letter_groups(), _letters_for(), letters_from_significance(), _pairwise_significance() (+26 more)

### Community 50 - "designs.py"
Cohesion: 0.10
Nodes (49): add_assumption_checks(), Insert the 'Assumption checks' table (and its note) right after the ANOVA table, clean_ss(), A sum of squares obtained by subtraction comes out as ±1e-13 when the true value, t_crit(), _add_comparison(), _anova_rows(), augmented_rbd() (+41 more)

### Community 51 - "tests/test_assumptions.py"
Cohesion: 0.31
Nodes (14): assert_rows(), checks(), expected(), long_frame(), Assumption checks (Shapiro-Wilk, Levene, Bartlett, Tukey non-additivity) against, test_constant_data_does_not_crash(), test_crd_checks_match_statsmodels_and_scipy(), test_factorial_checks_match_statsmodels_and_scipy() (+6 more)

### Community 53 - "cycleTheme"
Cohesion: 0.60
Nodes (5): applyTheme(), cycleTheme(), init(), savedTheme(), THEMES

### Community 54 - "test_exports.py"
Cohesion: 0.35
Nodes (10): export_xlsx(), _number_format(), Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs a, Excel export: numbers stay numbers with sensible formats, styled headers, embedd, _run(), test_every_module_exports(), test_exported_cells_use_four_decimal_formats_at_every_magnitude(), test_number_formats_keep_significant_digits() (+2 more)

### Community 55 - "probit.py"
Cohesion: 0.31
Nodes (8): _fieller(), _fit(), probit(), ndarray, Probit analysis of quantal dose-response data (Finney 1971, "Probit Analysis")., ML probit fit of r/n on x. Returns (a, b) on the normal-equivalent-deviate scale, Fiducial limits of x where a + b·x = z: roots of (a + b·x − z)² = t²·Var(a + b·x, rows: dose, number exposed, number responding. control: (exposed, responding) at

### Community 56 - "e2e/test_writeup.py"
Cohesion: 0.50
Nodes (3): _open(), The Write-up button: draft thesis text appears under the results header and copi, test_writeup_after_crd_rbd_and_back_uses_the_crd_numbers()

### Community 57 - "_load_env"
Cohesion: 0.67
Nodes (3): _load_env(), Path, Read KEY=value lines from a local .env file (never committed) into the environme

### Community 58 - "assumptions.py"
Cohesion: 0.24
Nodes (9): compute_checks(), ndarray, Assumption checks for the main design analyses: normality of the residuals (Shap, (statistic, p) or (nan, nan) when the test cannot be computed (too few or consta, Tukey's one-degree-of-freedom test for non-additivity of a treatments x blocks t, Rows [test, statistic, p, verdict] for residuals (any shape) and observations gr, _safe(), tukey_nonadditivity() (+1 more)

### Community 59 - "renderWizard"
Cohesion: 1.00
Nodes (3): renderWizard(), wizClick(), wizStep()

### Community 60 - "breeding.py"
Cohesion: 0.20
Nodes (11): eberhart_russell(), generation_mean(), More plant-breeding analyses.  - Stability analysis: Eberhart & Russell (1966), rows: six generations P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2), each: mean,, envs: either one t x r block per environment (replicated data), or a single geno, _z_row(), p_text(), A p value inside running text: four decimals, or "< 0.0001" below that (same rul (+3 more)

### Community 61 - "explain_error_action"
Cohesion: 0.28
Nodes (9): _explain(), explain_error(), explain_error_action(), The message shown to the user for a failed analysis., The message for a failed analysis plus an optional follow-up action, e.g. open t, test_missing_plot_action_only_for_matching_modules(), test_missing_plot_error_carries_open_action(), test_python_jargon_is_translated() (+1 more)

### Community 62 - "two_way_anova"
Cohesion: 0.28
Nodes (9): _effect_coding(), ndarray, Grouped table: rows = levels of factor A; columns = levels of factor B, each wit, _sse(), two_way_anova(), test_two_way_anova_toothgrowth_matches_r(), test_two_way_unbalanced_type3_matches_statsmodels(), test_two_way_without_replicates_equals_rbd() (+1 more)

### Community 63 - "grubbs"
Cohesion: 0.25
Nodes (8): grubbs(), Iterative two-sided Grubbs' test (extreme studentized deviate)., test_grubbs_finds_the_planted_outlier(), NIST handbook 1.3.5.17 example: G = 2.4687 and critical value 2.0317 (alpha 0.05, test_grubbs_critical_value_and_p(), test_grubbs_p_matches_nist_and_outliers_formula(), parametrize, test_grubbs_at_maximum_g_is_an_outlier_with_p_zero()

### Community 64 - "strip_headings"
Cohesion: 0.40
Nodes (5): _accept_headings(), _numeric_cell(), Remove a heading row and a label column from pasted data, block by block (blocks, strip_headings(), test_strip_headings_per_block()

### Community 65 - "dose_response"
Cohesion: 0.40
Nodes (5): _4pl(), dose_response(), x = log10(concentration); -inf (zero dose) takes the model's limit: Bottom if Hi, Four-parameter logistic: Y = Bottom + (Top − Bottom)/(1 + 10^((LogEC50 − X)·Hill, test_four_parameter_logistic_matches_drc()

### Community 66 - "e2e/test_assumptions.py"
Cohesion: 0.60
Nodes (5): analyse(), open_module(), Assumption checks table and its one-click fixes in the browser., test_failed_check_offers_fixes_that_carry_the_data(), test_rbd_example_shows_assumption_checks()

### Community 67 - ".llms_lines"
Cohesion: 0.50
Nodes (3): Markdown lines for llms.txt: the site pages that are not analyses., llms_txt(), Short guide to the site for AI assistants (llmstxt.org convention).

### Community 68 - "sitemap"
Cohesion: 0.50
Nodes (4): _lastmod(), Guides, comparisons and the glossary carry their own "last updated" date; every, The pages a search engine should index. Analyses live behind #fragments on the h, sitemap()

## Knowledge Gaps
- **44 isolated node(s):** `store`, `ICON`, `state`, `FB_PROMPT`, `GROUP_ICON` (+39 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Result` connect `Result` to `test_longform.py`, `test_realdata.py`, `test_new_modules.py`, `test_planning.py`, `sig_mark`, `test_advanced.py`, `build`, `__init__.py`, `common.py`, `prism.py`, `_per_env`, `test_inputs.py`, `test_reference_genetics.py`, `compare.py`, `designs.py`, `test_exports.py`, `probit.py`, `assumptions.py`, `breeding.py`, `two_way_anova`, `grubbs`, `dose_response`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Why does `Pages` connect `Content` to `check_text_size`, `server.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Why does `Example` connect `Example` to `test_seo.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `bind()` (e.g. with `afterPrint()` and `beforePrint()`) actually correct?**
  _`bind()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `store`, `ICON`, `state` to the rest of the system?**
  _44 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07102040816326531 - nodes in this community are weakly interconnected._
- **Should `Result` be split into smaller, more focused modules?**
  _Cohesion score 0.12 - nodes in this community are weakly interconnected._