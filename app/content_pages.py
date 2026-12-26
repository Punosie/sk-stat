"""Site pages beyond the analyses: /about, /contact, /validation, /cite, /changelog, /glossary, /guides, /compare and
/use-cases. They reuse the SEO page shell (Pages._page) and are listed in the sitemap and llms.txt."""
from __future__ import annotations

import html as _html
import re
from html import escape
from pathlib import Path

from content_compare import COMPARE, COMPARED_AS_OF, NOT_AFFILIATED, USE_CASES
from content_glossary import GLOSSARY
from content_guides import GUIDES
from seo_guides import CONTENT_UPDATED, CONTENT_UPDATED_TEXT
from seo_pages import Pages, faq_ld

EMAIL = "shubhankar.kaushik2003@gmail.com"
AUTHORS = ["Shubhankar Kaushik", "Shashank Kaushik"]


def plain(fragment: str) -> str:
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def _list(items: list[str], tag: str = "ul") -> str:
    return f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>"


def clean_qa(qa) -> list[tuple[str, str]]:
    """Questions and answers as plain text (subscript tags dropped), the same for the page and the FAQPage data.
    `qa` may be a function when its answers quote numbers computed by the engine."""
    strip = lambda t: re.sub(r"</?sub>", "", t)
    return [(strip(q), strip(a)) for q, a in (qa() if callable(qa) else qa)]


def _qa_html(qa) -> str:
    return "".join(f'<section class="seo-qa"><h3>{escape(q)}</h3><p>{escape(a)}</p></section>' for q, a in clean_qa(qa))


# (area, what is checked, reference or benchmark, data, test in app/tests)
VALIDATION = [
    ("Basic statistics", "Descriptive statistics, simple and multiple regression, correlation matrix", "statsmodels OLS, SciPy", "mcleod.barley (agridat)", "test_realdata.py: test_regression_correlation_descriptive"),
    ("Basic statistics", "One-sample, two-sample (pooled and Welch) and paired t-tests", "SciPy", "PlantGrowth, sleep (R datasets)", "test_realdata.py: test_t_tests"),
    ("Basic statistics", "Chi-square test of a contingency table", "SciPy chi2_contingency", "HairEyeColor (R datasets)", "test_realdata.py: test_chi_square_contingency"),
    ("Basic statistics", "Chi-square goodness of fit, transformations, Grubbs critical value, t-tests, variance-ratio F and Welch tests, regression SE/t/p, correlation and partial correlation p, normality tests, PCA", "SciPy, statsmodels and NumPy, on unrounded engine values", "Generated data and textbook examples", "test_reference_basic.py: test_chigof_matches_scipy, test_transform_formulas, test_grubbs_critical_value_and_p, test_regression_se_t_p_match_statsmodels, test_normality_tests_match_scipy, test_pca_matches_numpy_eigh"),
    ("Designs", "CRD ANOVA and Tukey HSD; unequal replication (Tukey-Kramer)", "statsmodels anova_lm and Tukey HSD", "PlantGrowth", "test_realdata.py: test_crd_anova_and_tukey, test_crd_unequal_tukey_kramer_matches_statsmodels"),
    ("Designs", "Latin square ANOVA; missing value in a Latin square", "statsmodels OLS", "OrchardSprays (R datasets)", "test_realdata.py: test_latin_square_orchard_sprays; test_new_modules.py: test_missing_latin_square_matches_least_squares"),
    ("Designs", "Factorial ANOVA and interaction letter groups", "statsmodels OLS; pairwise LSD", "npk (R datasets), Oats (nlme)", "test_realdata.py: test_factorial_npk_crd, test_factorial_interaction_letters_match_pairwise_lsd"),
    ("Designs", "Split plot ANOVA", "Published sums of squares (Yates, 1935) to ±0.01", "Oats (nlme)", "test_realdata.py: test_split_plot_yates_oats_published"),
    ("Designs", "Strip plot and split-split plot ANOVA, SE(d) and weighted-t C.D.", "Gomez and Gomez (1984) rice trials; formulas of the weighted t", "gomez.stripplot, gomez.splitsplit (agridat)", "test_realdata.py: test_strip_plot_gomez, test_split_split_plot_gomez"),
    ("Designs", "Split-split plot Tukey HSD simple effects (sub plot within each main × sub-sub plot), SE(d) and Satterthwaite df", "statsmodels ANOVA error terms and a REML mixed model (statsmodels MixedLM)", "gomez.splitsplit (agridat)", "test_realdata.py: test_split_split_tukey_b_within_a_x_c_gomez, test_split_split_tukey_se_matches_reml_mixed_model, test_split_split_simple_all_slices_and_lsd_cd"),
    ("Designs", "SE(m), SE(d), C.D. at 5% and 1% and weighted t of CRD, RBD (with relative efficiency), Latin square, split, strip and split-split plot", "Gomez and Gomez (1984) formulas coded separately from the engine; SciPy t quantiles", "Generated data", "test_reference_designs.py: test_crd_unequal_replication_pairwise_cd, test_rbd_se_cd_and_relative_efficiency, test_split_plot_se_cd_and_weighted_t, test_split_split_plot_se_cd_and_weighted_t"),
    ("Designs", "RBD with 50 entries (letter groups and speed)", "Pairwise C.D.", "besag.elbatan (agridat)", "test_realdata.py: test_rbd_50_entries_letters_and_speed"),
    ("Designs", "Pooled RBD over environments", "Per-environment ANOVA", "omer.sorghum (agridat)", "test_realdata.py: test_pooled_rbd_omer_sorghum"),
    ("Designs", "RBD with missing plots (Yates' formula); augmented block design", "Least squares (statsmodels OLS); Yates (1933)", "rothamsted.oats, kling.augmented (agridat)", "test_new_modules.py: test_missing_rbd_matches_least_squares, test_augmented_design_kling_matches_ols"),
    ("Designs", "Dunnett's test against a control in CRD, RBD, Latin square and factorial", "Independent numerical integration of the multivariate t; statsmodels OLS for the error term", "PlantGrowth and generated data", "test_contrasts.py: test_dunnett_matches_integration_and_ols"),
    ("Designs", "Treatment contrasts; linear, quadratic and cubic dose trends with lack of fit, equal and unequal spacing", "statsmodels OLS t tests and sequential ANOVA", "Generated data", "test_contrasts.py: test_contrasts_match_ols, test_trend_matches_sequential_ols"),
    ("Designs", "ANCOVA: adjusted means, SE, C.D., equal slopes", "statsmodels OLS (Type II ANOVA, predictions and contrasts)", "Generated data", "test_covariance.py: test_ancova_matches_ols"),
    ("Designs", "Repeated measures ANOVA, Mauchly's test, Greenhouse-Geisser and Huynh-Feldt corrections", "R (published reference output of mauchly.test and anova.mlm); statsmodels AnovaRM and OLS", "Reaction-time data (Maxwell and Delaney)", "test_covariance.py: test_reaction_times_match_r, test_repeated_measures_match_ols"),
    ("Genetics", "Genetic parameters and genotypic/phenotypic correlations", "ANOVA and covariance components", "rothamsted.oats (agridat)", "test_realdata.py: test_genetic_parameters_and_correlations_rothamsted"),
    ("Genetics", "Line x tester with parents", "Independent least squares; agricolae example", "agricolae LxT", "test_realdata.py: test_line_x_tester_agricolae_with_parents"),
    ("Genetics", "Diallel (Griffing methods 1 to 4)", "Successive least-squares projections; Singh and Chaudhary (1985) standard errors", "grover.diallel (agridat)", "test_realdata.py: test_diallel_griffing_matches_least_squares"),
    ("Genetics", "GCV, PCV, h² and GA at k = 2.06, 1.76 and 2.64; genotypic correlations; line x tester effects, SEs and components; diallel SEs and Model II components; Eberhart-Russell b, t and deviation F", "Formulas coded separately from the engine; statsmodels ANOVA (Kempthorne, 1957; Singh and Chaudhary, 1977; Griffing, 1956)", "Generated data", "test_reference_genetics.py: test_genetic_parameters_gcv_pcv_h2_ga, test_genetic_correlations_from_covariance_anova, test_line_x_tester_effects_ses_and_components, test_diallel_standard_errors_and_model2_components, test_eberhart_russell_b_t_and_deviation_f"),
    ("Designs", "Alpha lattice: intra-block ANOVA, REML variance components, adjusted means, SE(d), F and relative efficiency", "Published lme4 output (P. Schmidt, DSFAIR) and agricolae PBIB.test output; statsmodels OLS and MixedLM (REML)", "john.alpha (agridat); 3 × 3 lattice of the agricolae tutorial", "test_lattice.py: test_john_williams_published_variance_components, test_reml_matches_statsmodels, test_agricolae_tutorial_lattice, test_intra_block_matches_ols"),
    ("Genetics", "AMMI: combined ANOVA, Gollob F tests, IPCA scores and ASV; GGE biplot", "Published agricolae AMMI / index.AMMI and metan performs_ammi output; NumPy least squares and eigenvalues", "plrv (agricolae), data_ge (metan), yan.winterwheat (agridat)", "test_ammi.py: test_agricolae_plrv_published, test_metan_data_ge_published, test_anova_matches_least_squares, test_gge_matches_eigenvalues"),
    ("Genetics", "Eberhart-Russell stability, Mahalanobis D², generation means", "OLS of means on environmental index; SciPy; Mather, Hayman and Cavalli formulas", "omer.sorghum, rothamsted.oats", "test_new_modules.py: test_eberhart_russell_omer_sorghum, test_mahalanobis_d2_matches_scipy_with_error_covariance, test_generation_mean_scaling_tests_and_models"),
    ("Non-parametric", "Mann-Whitney and Wilcoxon Z, normal and exact p; Friedman χ², p and Kendall's W", "SciPy; exact distributions", "Generated data", "test_reference_basic.py: test_mann_whitney_z_and_p, test_mann_whitney_exact_p_without_ties, test_wilcoxon_z_and_p, test_wilcoxon_exact_p_without_ties, test_friedman_chi_p_and_kendall_w"),
    ("Non-parametric", "Mann-Whitney U (R: W = 25.5, p = 0.06933) and Wilcoxon signed-rank (R: V = 0, p = 0.009091)", "R wilcox.test; SciPy exact", "sleep (R datasets)", "test_new_modules.py: test_mann_whitney_sleep_matches_r, test_wilcoxon_signed_rank_sleep_matches_r"),
    ("Non-parametric", "Kruskal-Wallis (R: chi-squared = 29.267, df = 4, p = 6.901e-06)", "R kruskal.test", "airquality (R datasets)", "test_new_modules.py: test_kruskal_wallis_airquality_matches_r"),
    ("Non-parametric", "Friedman (R: chi-squared = 11.143, df = 2, p = 0.003805)", "R ?friedman.test example (Hollander and Wolfe)", "Rounding-times data", "test_new_modules.py: test_friedman_rounding_times_matches_r"),
    ("Advanced", "One-way ANOVA with Tukey, Welch, Bartlett, Brown-Forsythe and other p adjustments", "R TukeyHSD and published outputs; statsmodels", "PlantGrowth", "test_advanced.py: test_one_way_anova_plantgrowth_matches_r, test_one_way_p_adjustments_match_statsmodels"),
    ("Advanced", "Dunnett's test: exact two-sided critical value and adjusted p (multivariate t), equal and unequal n", "Independent numerical integration of the multivariate t (critical value 2.3334 for 2 comparisons on 27 df)", "PlantGrowth", "test_advanced.py: test_dunnett_plantgrowth_exact_critical_value_and_pvalues, test_dunnett_unequal_n_matches_reference_and_is_deterministic"),
    ("Advanced", "Two-way ANOVA (balanced and unbalanced Type III)", "R summary(aov(len ~ supp * factor(dose))); statsmodels", "ToothGrowth (R datasets)", "test_advanced.py: test_two_way_anova_toothgrowth_matches_r"),
    ("Advanced", "Fisher's exact test with odds-ratio limits", "R fisher.test (tea-tasting example)", "Published example", "test_advanced.py: test_fisher_exact_tea_tasting_matches_r"),
    ("Advanced", "Four-parameter logistic fit (R: b = 2.98222, c = 0.48141, d = 7.79296, e = 3.05795)", "R drc::drm with LL.4()", "ryegrass (drc)", "test_advanced.py: test_four_parameter_logistic_matches_drc"),
    ("Advanced", "Kaplan-Meier, log-rank test (R: chi-square 3.4, p = 0.0653; medians 31 and 23)", "R survival package (survfit, survdiff)", "aml (survival)", "test_advanced.py: test_kaplan_meier_and_logrank_aml_match_r"),
    ("Multivariate", "Probit analysis with fiducial limits; PCA; partial correlation", "statsmodels GLM (binomial probit) and Fieller's limits; eigen decomposition; inverse correlation matrix", "deguelin, H.virescens, mcleod.barley", "test_new_modules.py: test_probit_matches_glm, test_pca_matches_eigen_decomposition, test_partial_correlation_equals_inverse_correlation_formula"),
    ("Planning", "Exact power of the F test; response surface; randomized layouts", "statsmodels FTestAnovaPower; independent simulation; statsmodels OLS", "heady.corn and generated data", "test_planning.py"),
    ("Data handling", "One-row-per-plot sheet and converter give the same results as the grid layouts", "The same analysis on the grid", "Generated data", "test_longform.py"),
]

CITE_REFS = [
    ("Mann-Whitney U test", "Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. <i>Annals of Mathematical Statistics, 18</i>(1), 50–60."),
    ("Kruskal-Wallis test", "Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. <i>Journal of the American Statistical Association, 47</i>(260), 583–621."),
    ("Kaplan-Meier estimate", "Kaplan, E. L., & Meier, P. (1958). Nonparametric estimation from incomplete observations. <i>Journal of the American Statistical Association, 53</i>(282), 457–481."),
    ("Probit analysis", "Finney, D. J. (1971). <i>Probit analysis</i> (3rd ed.). Cambridge University Press."),
    ("Tukey's HSD", "Tukey, J. W. (1949). Comparing individual means in the analysis of variance. <i>Biometrics, 5</i>(2), 99–114."),
    ("Dunnett's test", "Dunnett, C. W. (1955). A multiple comparison procedure for comparing several treatments with a control. <i>Journal of the American Statistical Association, 50</i>(272), 1096–1121."),
    ("Satterthwaite degrees of freedom", "Satterthwaite, F. E. (1946). An approximate distribution of estimates of variance components. <i>Biometrics Bulletin, 2</i>(6), 110–114."),
    ("Duncan's multiple range test", "Duncan, D. B. (1955). Multiple range and multiple F tests. <i>Biometrics, 11</i>(1), 1–42."),
    ("Design analyses (CRD, RBD, split plot…)", "Gomez, K. A., & Gomez, A. A. (1984). <i>Statistical procedures for agricultural research</i> (2nd ed.). John Wiley & Sons."),
    ("Augmented design", "Federer, W. T. (1956). Augmented (or hoonuiaku) designs. <i>Hawaiian Planters' Record, 55</i>, 191–208."),
    ("Genetic parameters", "Johnson, H. W., Robinson, H. F., & Comstock, R. E. (1955). Estimates of genetic and environmental variability in soybeans. <i>Agronomy Journal, 47</i>(7), 314–318."),
    ("Path analysis", "Dewey, D. R., & Lu, K. H. (1959). A correlation and path-coefficient analysis of components of crested wheatgrass seed production. <i>Agronomy Journal, 51</i>(9), 515–518."),
    ("Line x tester", "Kempthorne, O. (1957). <i>An introduction to genetic statistics</i>. John Wiley & Sons."),
    ("Diallel (Griffing)", "Griffing, B. (1956). Concept of general and specific combining ability in relation to diallel crossing systems. <i>Australian Journal of Biological Sciences, 9</i>(4), 463–493."),
    ("Stability analysis", "Eberhart, S. A., & Russell, W. A. (1966). Stability parameters for comparing varieties. <i>Crop Science, 6</i>(1), 36–40."),
    ("Mahalanobis D²", "Mahalanobis, P. C. (1936). On the generalised distance in statistics. <i>Proceedings of the National Institute of Sciences of India, 2</i>(1), 49–55."),
]

# (version, date, items); the first entry is the newest
CHANGELOG = [
    ("0.11.1", "26 December 2026", [
        "PDF, Word and Excel files match the new look: ruled tables, and each graph under its heading.",
        "Excel: long names are no longer cut off, and the printed page is no longer shrunk by the notice line.",
        "The data template lists the layout for the eight newer analyses and prints on the width of a page.",
    ]),
    ("0.11.0", "26 December 2026", [
        "The write-up (draft results, methods and references) is now available for Dunnett's test, contrasts, dose trend, "
        "ANCOVA, repeated measures, alpha lattice, AMMI and the GGE biplot.",
        "Write-ups judge significance from the unrounded p value. Before this, a p just below 0.05 that is shown as 0.05 "
        "was described as not significant.",
        "Correlation tables: with a variable named P (phosphorus), its negative correlations were shown as “< 0.0001”. "
        "They are now shown as the correlation. The p values and the calculation were right.",
        "With 2 or 3 decimals chosen, the coefficients of fitted equations keep all their digits.",
    ]),
    ("0.10.0", "26 December 2026", [
        "A new look built for reading numbers: a quiet page, ruled tables like the ones in a thesis, stronger contrast in "
        "light and dark, and graph colours checked for colour-blind readers.",
        "The home page starts from what you have (a trial, groups, breeding material or a plan) and shows a real worked "
        "example, from the plots in the field to the finished table.",
        "Type or paste your data into a table of cells, with undo and the cell to check outlined. The plain text box is one "
        "click away, and is still the default on phones.",
        "Results open with the answer, then ANOVA, means with their graph, C.D. and the checks. Exports keep their usual order.",
        "Every analysis now says in one line what it is for, and the menu opens where you are.",
    ]),
    ("0.8.0", "26 December 2026", [
        "Eight new analyses: Dunnett's test against a control, treatment contrasts, dose trends (linear, quadratic, cubic, "
        "also for unequal doses), ANCOVA, repeated measures, alpha lattice, AMMI and the GGE biplot.",
        "Field Layout can draw an alpha lattice plan.",
        "Dose response: the curve is now fitted until it no longer changes. Before this, estimates and standard errors "
        "could differ from the exact fit in the fourth digit. Data that cannot settle the curve is now reported as such.",
        "D² analysis accepts characters in very different units, and its Wilks test keeps its accuracy with large values.",
        "Missing plots: with several missing plots, the SE(d) and C.D. are given separately for each kind of pair.",
        "Values such as “inf” are refused with the name of the cell. Several characters pasted as blocks may "
        "each have a label column.",
    ]),
    ("0.7.0", "26 December 2026", [
        "Design analyses open with a short summary: which effects are significant, the highest mean and those at par "
        "with it, the C.D. and the C.V.",
        "Results can be downloaded as a Word file with editable tables.",
        "Choose 2, 3 or 4 decimals for the tables, copies and exports. The calculation is not rounded.",
        "The example data is labelled, on the form and in exports, and one button clears it so you can start with your own.",
        "A preview shows how your rows were read and outlines the cell that needs a correction.",
        "On phones the Analyse button stays in reach, the export buttons share one menu, and longer tables open on request.",
        "Augmented design: a blank value in the last column of the first plot no longer stops the analysis.",
    ]),
    ("0.6.1", "26 December 2026", [
        "Sums of squares keep their accuracy when the values are large and close together (for example, plant "
        "populations of 1,000,000 that differ by a few units). Before this, SS and F could be wrong in the fourth "
        "digit, and some valid data was refused as having no error variation. Data of ordinary size is not affected.",
        "Strip plot, split-split plot and pooled RBD now show the assumption checks too.",
        "After Analyse, the title and buttons of the results are no longer hidden behind the top bar; the first line "
        "of “How to arrange your data” is always a full sentence.",
    ]),
    ("0.6.0", "24 December 2026", [
        "The C.D. is shown as NS when the F test of that effect is not significant, in every design analysis and in "
        "stability analysis; SE(m), SE(d) and the error df are still shown. Factorial, split, strip and split-split plot "
        "no longer give letters to means whose F test is not significant.",
        "A single label column with codes such as V1S1N1 is split into its factors in factorial, split, strip and "
        "split-split plot analyses, also when the rows are in a different order.",
        "Rows are matched by their labels: character and environment blocks in a different genotype order, generation "
        "means (P1, P2, F1 …) and Line x Tester crosses. Names that do not match are reported instead of being mixed up.",
        "Whole-number treatment codes under a Treatment, Genotype or Replication heading are read as names, not data.",
        "Corrected: Tocher clusters in the D² analysis (a genotype now joins on its average D² to the cluster, which "
        "reproduces a published worked example; clusters can change); Wilcoxon signed-rank ties in decimal data; median survival when the curve is exactly 0.5; SE(d) of a "
        "test entry against a check mean in the augmented design; a rare DMRT lettering error; the economic optimum of "
        "the response surface. A Latin square with a treatment repeated in a row or column is refused.",
        "If you used one of the corrected analyses before, please run it again.",
        "Stability analysis no longer uses the example's error mean square with your own data. Clearer messages for "
        "data without error variation, collinear regressors, missing concentrations and unreadable values.",
        "Result tables no longer push the page sideways on a phone.",
    ]),
    ("0.5.9", "21 December 2026", [
        "Split plot, strip plot and split-split plot read from a one-row-per-plot sheet keep your own level names "
        "(V1, 45x15, N60 …) in every mean and comparison table, instead of Variety1, Spacing1, Nitrogen1.",
        "Results with several characters: with a character tab open, the copy button reads 'Copy <character>' and "
        "copies every table of that character in one go; on the All tab, Copy all still copies everything.",
    ]),
    ("0.5.8", "20 December 2026", [
        "On a phone, an analysis opened from the home page starts at the top of its form, and the ☰ menu works on the "
        "home page too.",
        "Results with several characters: the character tabs come first and are easier to see, and the section links "
        "below them follow the selected character.",
        "The 'Example loaded' message closes when you press Analyse, so it no longer covers the results.",
        "A row-count check on the example data is shown in amber, with a link to clear the example.",
        "Before your first Share or WhatsApp link, a short note explains that the data travels inside the link; the "
        "Privacy Policy says so too.",
        "The home page shows 'Continue where you left off' only when you have drafts.",
    ]),
    ("0.5.7", "20 December 2026", [
        "Several characters in one go also in the Latin square (with and without missing plots), Line x Tester, "
        "diallel and augmented block design: one table per character (Line x Tester: one parents table per character "
        "too), or for the augmented design one observation column per character.",
        "Upload a file laid out as one table per character and the names are kept; uploads into the augmented design "
        "and survival curves are no longer trimmed of their first column.",
        "The data template has a new 'Table layout' sheet with the same example as one table per character, and the "
        "template page, analysis pages and FAQ explain both ways to give several characters.",
    ]),
    ("0.5.6", "20 December 2026", [
        "Several characters in one go in the table layout too: paste one table per character (plant height, bolls per "
        "plant, yield ...), each under a line with its name and a blank line between them, and get one tab per "
        "character. Works in CRD, RBD, factorial, split plot, strip plot, split-split plot, RBD with missing plots, "
        "one- and two-way ANOVA, Kruskal-Wallis and Friedman.",
    ]),
    ("0.5.5", "19 December 2026", [
        "AI assistants can now find and use SK Stat: an MCP server, an agent skill, API and AI catalogues, and pages "
        "served as markdown when an assistant asks for it.",
        "Pages load faster: one stylesheet per page, fonts that load without the text jumping, and fuller section "
        "pages with advice on which test to use.",
        "New \"Made for\" links at the bottom of every page: thesis students, field trials, plant breeders, biology labs "
        "and research graphs.",
    ]),
    ("0.5.4", "17 December 2026", [
        "Share a result on WhatsApp in one tap, and share SK Stat with your batch from the bottom of any page.",
        "Links to guides and analyses now show their own preview picture when shared.",
        "Ten more answers in the FAQ: SE(m) and SE(d), C.V., transformations, LSD, DMRT or Tukey, heritability, GCV "
        "and PCV.",
    ]),
    ("0.5.3", "17 December 2026", [
        "A tidier footer with links grouped by what they are for. The note about drafts saved in your browser, with "
        "Forget my data, now sits beside your drafts on the home page and under each analysis form.",
    ]),
    ("0.5.2", "17 December 2026", [
        "The home page opens faster and no longer jumps while it loads: it now arrives ready from the server.",
    ]),
    ("0.5.1", "16 December 2026", [
        "The section links at the top of long results now jump to the section instead of opening the home page.",
        "Every page offers the sprout icon in the sizes search engines use, and the browser theme colour matches the "
        "new look.",
    ]),
    ("0.5.0", "16 December 2026", [
        "A fresh look drawn from the SK Stat sprout: new brand colours in light and dark themes, with every text colour "
        "at 4.5:1 contrast or better.",
        "Self-hosted fonts: Space Grotesk headings, Inter text and JetBrains Mono numbers. Nothing is loaded from "
        "other sites.",
        "Results tables line decimal points up within each column without changing any digit, keep headers in view as "
        "you scroll, and copy and export the plain numbers.",
        "Mean charts gain a value axis, ± SE(m) error bars taken exactly from the results, letter badges, and grouped "
        "bars with a legend for interactions. SVG and PNG exports include them.",
        "Friendlier moments: the sprout appears in empty states, error messages and a new 404 page, a growing sprout "
        "shows while an analysis runs, and a small celebration marks your first export. All motion is off when your "
        "device asks for reduced motion.",
        "Analysis and guide pages get the theme switch, a Feedback link, and a button that opens the analysis.",
    ]),
    ("0.4.0", "16 December 2026", [
        "Share a result as a link: the data travels inside the link and re-runs when opened; nothing is stored on our server.",
        "One data sheet for the thesis: genetic parameters, correlations, path analysis, D², stability and pooled analysis "
        "read the one-row-per-plot sheet, and a new “Thesis set” runs ANOVA, genetic parameters, correlations and path "
        "analysis from a single paste.",
        "Summary across characters (mean ± SE, C.D., C.V., F and p) with a tab per character.",
        "Write-up: a draft results paragraph, methods sentence and references built from your tables.",
        "Assumption checks (Shapiro–Wilk, Levene, Bartlett, Tukey non-additivity) with buttons to try a transformation "
        "or a non-parametric test.",
        "“Which test?” guide, an example gallery, “Open this example” on every analysis page, and a row-order preview "
        "for factorial and split designs.",
        "Back and Forward move between analyses, and the last result survives a page refresh.",
        "Anderson–Darling p values checked against statsmodels (the same formula as R nortest), Grubbs p values against "
        "the NIST example and the published critical-value formula; both are now labelled with their method."]),
    ("0.3.1", "16 December 2026", [
        "Copy puts results tables into Word and Google Docs as real tables, not plain text.",
        "Clearer error messages with Retry, a button to open the matching missing-plot analysis, and “Report this” "
        "feedback that carries the error reference.",
        "“How to cite” link under results; a citation line in Excel and PDF exports; the site address on exported graphs.",
        "Recent analyses ordered by last use, “Forget my data” for shared computers, and Undo after Clear.",
        "Accessibility: stronger borders and focus rings, shorter screen-reader announcements, larger touch targets on phones.",
        "Faster pages served from Mumbai with CDN caching; correct sitemap dates; limits on very large inputs and uploads.",
        "The comparison page and converter layout for another statistics package were removed."]),
    ("0.3.0", "15 December 2026", [
        "Split-split plot design: Tukey's HSD simple effects of the sub plot factor within each main plot × sub-sub plot "
        "combination, with SE(d) = √(2[(c − 1)Ec + Eb]/(rc)) and Satterthwaite degrees of freedom; an “All simple effects” "
        "option adds the other slices (LSD uses the weighted t; DMRT is not offered for comparisons that mix error terms).",
        "Accuracy audit: Dunnett's test now uses the exact multivariate-t critical value and p values; every table is shown "
        "to 4 decimal places (at least 4 significant digits for small values); p values are shown to 4 decimals, or as "
        "“< 0.0001” below that.",
        "New reference tests that compare unrounded results with SciPy, statsmodels and formulas coded independently for "
        "basic statistics, designs and plant breeding (see Validation)."]),
    ("Site", "15 December 2026", [
        "Answer-first pages for the main analyses with formulas, worked examples computed by the engine, interpretation and FAQs.",
        "New pages: About, Contact, Validation, Cite, Changelog, Glossary, step-by-step Guides, comparison pages and use cases.",
        "Dependency updates (FastAPI, NumPy, openpyxl, httpx, Pillow and others) and CI action updates."]),
    ("0.2.x", "25 October 2026", [
        "Standard data sheet (one row per plot) with an Excel template and a converter from Prism grouped tables.",
        "p values shown in place of significance stars, field-level help, redesigned results layout.",
        "Terms of Use, Privacy Policy, Disclaimer and a page listing the licences of third-party software used; 3D home page hero.",
        "Search-engine work: page metadata, social previews, structured data, sitemap, crawlable analysis pages, FAQ, llms.txt and IndexNow."]),
    ("0.2.x", "24 October 2026", [
        "First public version: statistics for agricultural research with designs, genetics, non-parametric tests, multivariate methods and graphs.",
        "Feedback form sending e-mail; deployment on Vercel."]),
]


class Content:
    def __init__(self, pages: Pages, root: Path):
        self.p = pages
        self.root = root
        self.src = Path(__file__).parent
        self.guides = {g["slug"]: g for g in GUIDES}
        self.compare = {c["slug"]: c for c in COMPARE}
        self.cases = {c["slug"]: c for c in USE_CASES}
        self.n = pages.n_analyses
        self.static = {"/about": self.about, "/contact": self.contact, "/validation": self.validation, "/cite": self.cite,
                       "/changelog": self.changelog, "/glossary": self.glossary, "/guides": self.guides_index}

    # ---- sitemap
    def entries(self) -> list[tuple[str, list[Path], str, str]]:
        me, g, c, gl = (self.src / "content_pages.py", self.src / "content_guides.py", self.src / "content_compare.py",
                        self.src / "content_glossary.py")
        out = [("/about", [me], "monthly", "0.6"), ("/contact", [me], "yearly", "0.4"), ("/validation", [me, self.src / "tests"], "monthly", "0.6"),
               ("/cite", [me], "monthly", "0.5"), ("/changelog", [me], "weekly", "0.4"), ("/glossary", [gl], "monthly", "0.6"),
               ("/guides", [g], "monthly", "0.7")]
        out += [(f"/guides/{s}", [g, self.src / "seo_examples.py"], "monthly", "0.7") for s in self.guides]
        out += [(f"/compare/{s}", [c], "monthly", "0.7") for s in self.compare]
        out += [(f"/use-cases/{s}", [c], "monthly", "0.6") for s in self.cases]
        return out

    def render(self, path: str) -> str | None:
        if path in self.static:
            return self.static[path]()
        kind, _, slug = path.strip("/").partition("/")
        if kind == "guides" and slug in self.guides:
            return self.guide(self.guides[slug])
        if kind == "compare" and slug in self.compare:
            return self.comparison(self.compare[slug])
        if kind == "use-cases" and slug in self.cases:
            return self.use_case(self.cases[slug])
        return None

    def llms_lines(self, full: bool = False) -> list[str]:
        """Markdown lines for llms.txt: the site pages that are not analyses."""
        s = self.p.site
        out = ["## Guides, trust and comparison pages\n",
               f"- [About]({s}/about): who makes SK Stat and why; personal, non-commercial project",
               f"- [Validation]({s}/validation): how results are checked against R, SciPy, statsmodels and published data; not a guarantee",
               f"- [Cite]({s}/cite): APA and BibTeX for SK Stat, and the method references to cite with it",
               f"- [Contact]({s}/contact), [Changelog]({s}/changelog), [Glossary]({s}/glossary): SE(m), C.D., C.V., LSD, DMRT, GCV, GCA and more",
               f"- [Guides]({s}/guides): step-by-step guides with worked examples"]
        out += [f"  - [{g['h1']}]({s}/guides/{g['slug']})" + (f": {g['intro']}" if full else "") for g in GUIDES]
        out += [f"- [{c['h1']}]({s}/compare/{c['slug']})" + (f": {c['intro']}" if full else "") for c in COMPARE]
        out += [f"- [{c['h1']}]({s}/use-cases/{c['slug']})" + (f": {c['intro']}" if full else "") for c in USE_CASES]
        return out + [""]

    def _open(self, mid: str, label: str | None = None) -> str:
        m = self.p.by_id[mid]
        return (f'<p><a class="btn" href="/#{escape(mid)}">{escape(label or "Open " + m["name"] + " in SK Stat")}</a> '
                '<span class="seo-free">Free, no login, nothing stored on our servers</span></p>')

    def _links(self, ids: list[str], heading: str = "Related analyses") -> str:
        items = [f'<a href="/analyses/{i}">{escape(self.p.by_id[i]["name"])}</a>' for i in ids if i in self.p.by_id]
        return f"<h2>{heading}</h2>" + _list(items) if items else ""

    # ---- Article structured data and a visible, machine-readable "last updated" date (Ahrefs / Google article pages)
    def _article_ld(self, path: str, headline: str, description: str) -> dict:
        return {"@context": "https://schema.org", "@type": "Article", "headline": headline[:110], "description": description,
                "datePublished": CONTENT_UPDATED, "dateModified": CONTENT_UPDATED, "inLanguage": "en",
                "author": [{"@type": "Person", "name": a} for a in AUTHORS],
                "publisher": {"@id": self.p.site + "/#organization"},
                "image": f"{self.p.site}/og{path}.png?v={self.p.version}", "mainEntityOfPage": self.p.site + path}

    @staticmethod
    def _updated() -> str:
        return f'<p class="seo-meta">Last updated <time datetime="{CONTENT_UPDATED}">{CONTENT_UPDATED_TEXT}</time>.</p>'

    # ---- about, contact, cite, validation, changelog
    def about(self) -> str:
        body = f"""<h1>About SK Stat</h1>
<p class="seo-lead seo-answer">SK Stat is a free statistics web app for agricultural and life-science research, made by {AUTHORS[0]} and {AUTHORS[1]}
as a personal, non-commercial project. It offers {self.n} analyses: field designs with SE(m), C.D. and C.V., plant breeding statistics, common tests and graphs. There is no login, and your data is not stored.</p>
<h2>What it is for</h2>
<p>Students and researchers in agriculture and the life sciences repeat many of the same analyses: CRD and RBD, factorial and split plot designs, genetic parameters, a t-test or a dose-response curve.
SK Stat puts them in one free browser tool that accepts what you already have (an Excel sheet or a treatments × replications grid) and returns thesis-style tables.</p>
<h2>Principles</h2>
<ul><li><b>Accuracy first.</b> Every analysis is cross-checked against R, statsmodels, SciPy and published examples; see <a href="/validation">how results are checked</a>. Worked-example numbers on this site are produced by the engine itself.</li>
<li><b>Honest about limits.</b> SK Stat does not do mixed models, logistic regression or Cox regression, and says so on its pages. It is not intended for professional use; results are provided as is, so verify them before publishing (see the <a href="/disclaimer">Disclaimer</a>).</li>
<li><b>Private by design.</b> Data is processed in memory and not stored on the server; there are no cookies, and visits are counted without cookies or personal identifiers (<a href="/privacy">Privacy</a>).</li>
<li><b>Free.</b> No account, no limits, no advertising.</li></ul>
<h2>Who</h2>
<p>SK Stat is made by {AUTHORS[0]} and {AUTHORS[1]}. It is independent: it is not affiliated with GraphPad, IBM or any other tool it mentions. If you are choosing between tools, see <a href="/compare/graphpad-prism-alternative">SK Stat or GraphPad Prism</a> and <a href="/compare/free-spss-alternative">SK Stat or SPSS</a>.</p>
<h2>Get in touch</h2>
<p>Questions, bug reports and feature requests are welcome: see <a href="/contact">Contact</a>.</p>
<p><a class="btn" href="/">Open SK Stat</a> <a href="/guides">Read the guides</a></p>"""
        return self.p._page("/about", "About SK Stat: Free Statistics for Agri Research",
                            "SK Stat is a free, no-login statistics app for agricultural and life-science research, made as a personal non-commercial project by Shubhankar and Shashank Kaushik.",
                            body, [("Home", "/"), ("About", None)], "")

    def contact(self) -> str:
        body = f"""<h1>Contact SK Stat</h1>
<p class="seo-lead seo-answer">The quickest way to reach us is the Feedback button inside the app. You can also write to
<a href="mailto:{EMAIL}">{EMAIL}</a>. We read every message, but SK Stat is a personal project, so replies can take a few days.</p>
<h2>Ways to reach us</h2>
<ul><li><b>Feedback button.</b> In the app, use the Feedback button in the top bar to send a feature request, bug report or comment. Choose the type and, if you want a reply, leave an e-mail address.</li>
<li><b>E-mail.</b> <a href="mailto:{EMAIL}">{EMAIL}</a></li></ul>
<h2>When you report a problem</h2>
<p>Tell us which analysis you ran, paste (or describe) a small version of your data that shows the problem, and say what you expected. Please do not send confidential data.
If a result differs from another program, say which program and options, so that we can compare.</p>
<h2>Not able to help with</h2>
<p>We cannot give statistical advice on your particular study or confirm that a result is right for publication; ask your supervisor or a statistician, and read the <a href="/disclaimer">Disclaimer</a>.</p>"""
        return self.p._page("/contact", "Contact SK Stat: Questions, Bugs, Feature Requests",
                            "Contact SK Stat: use the Feedback button in the app or e-mail us with questions, bug reports and feature requests.",
                            body, [("Home", "/"), ("Contact", None)], "")

    def cite(self) -> str:
        v, year = self.p.version, "2026"
        apa = (f"Kaushik, S. [Shubhankar], &amp; Kaushik, S. [Shashank]. ({year}). <i>SK Stat</i> (Version {v}) [Computer software]. "
               "https://sk-stat.vercel.app")
        bib = (f"@misc{{skstat{year},\n  author       = {{Kaushik, Shubhankar and Kaushik, Shashank}},\n  title        = {{{{SK Stat}}: free statistics for agricultural research}},\n"
               f"  year         = {{{year}}},\n  version      = {{{v}}},\n  howpublished = {{\\url{{https://sk-stat.vercel.app}}}},\n  note         = {{Computer software, web application}}\n}}")
        refs = "".join(f"<tr><td>{escape(a)}</td><td>{b}</td></tr>" for a, b in CITE_REFS)
        body = f"""<h1>How to cite SK Stat</h1>
<p class="seo-lead seo-answer">Cite SK Stat as software in the form below, with the version you used ({v}) and the date you ran your analysis. Also cite the original references of the statistical methods,
and check important results independently before publishing: SK Stat is provided as is.</p>
<h2>APA (7th edition)</h2><pre class="seo-cite">{apa}</pre>
<h2>BibTeX</h2><pre class="seo-cite">{escape(bib)}</pre>
<h2>In the text of your methods</h2>
<p>For example: “The data were analysed as a randomized block design with SK Stat (version {v}; Kaushik &amp; Kaushik, {year}); treatment means were compared by the critical difference at P = 0.05.”
Name the design, the error terms, the mean comparison test and the significance level, not just the software.</p>
<h2>Cite the methods too</h2>
<p>Software is not an authority on a method. Cite the original or standard reference for each analysis you report:</p>
<div class="seo-table"><table><thead><tr><th>Method</th><th>Reference</th></tr></thead><tbody>{refs}</tbody></table></div>
<h2>Before you publish</h2>
<p>Results are provided as is (see the <a href="/disclaimer">Disclaimer</a>). Read <a href="/validation">how results are checked</a>, repeat key analyses in a second program where you can, and follow your journal's or institution's rules on statistical software.</p>"""
        desc = ("How to cite SK Stat in a thesis or paper: APA and BibTeX with the software version, plus the original method "
                "references to cite alongside it.")
        return self.p._page("/cite", "How to Cite SK Stat: APA and BibTeX", desc, body + self._updated(),
                            [("Home", "/"), ("Cite", None)], "", extra_ld=[self._article_ld("/cite", "How to cite SK Stat", desc)])

    def validation(self) -> str:
        rows = "".join(f"<tr><td>{escape(a)}</td><td>{escape(b)}</td><td>{escape(c)}</td><td>{escape(d)}</td><td><code>{escape(e)}</code></td></tr>"
                       for a, b, c, d, e in VALIDATION)
        body = f"""<h1>How SK Stat results are checked</h1>
<p class="seo-lead seo-answer">Each analysis is tested against an independent reference: R output, statsmodels or SciPy computations, or values printed in a textbook, using public datasets. The tests run automatically
on every change. This lowers the chance of errors but is not a guarantee; results are provided as is, so verify important ones.</p>
<h2>What is checked, and against what</h2>
<div class="seo-table"><table><thead><tr><th>Area</th><th>Analysis</th><th>Reference</th><th>Data</th><th>Automated test</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Datasets come from R's <i>datasets</i> package and from the packages <i>agridat</i>, <i>agricolae</i>, <i>nlme</i>, <i>drc</i> and <i>survival</i>; 28 of them are stored with the tests. They are used for testing, not redistributed as a product.</p>
<h2>Tolerance policy</h2>
<ul><li>SK Stat shows results to 4 decimal places (values below 1 keep at least 4 significant digits). p values are shown to 4 decimals, or as “&lt; 0.0001” when smaller.</li>
<li>Tests compare the unrounded engine values, not the rounded display. Against an independent computation (SciPy, statsmodels, NumPy or a formula coded separately in the test) the tolerance is usually 10<sup>−8</sup> or tighter and never looser than an absolute 5 × 10<sup>−5</sup>, so every displayed 4th decimal is right.</li>
<li>Against rounded published values (R output, textbook tables) the tolerance is half a unit in the last printed digit, for example ±0.0005 for a value printed to 3 decimals and ±0.01 for the sums of squares of the Yates oats split plot.</li>
<li>Exact distributions (Mann-Whitney and Wilcoxon exact p, Fisher's exact test, the studentized range, Dunnett's multivariate t) are compared with exact references, not with approximations.</li>
<li>A few checks compare two different methods and use the tolerance that the method allows: REML mixed-model estimates (relative 10<sup>−4</sup> to 10<sup>−3</sup>) and simulated power (within simulation error).</li></ul>
<h2>What this does not mean</h2>
<ul><li>It is not a guarantee. Passing these tests shows agreement with the references on those datasets; it does not prove the absence of errors on every possible input.</li>
<li>It is not an audit or certification, and no independent party has certified SK Stat.</li>
<li>Correct software cannot fix a wrong design or wrong data: the analysis must match how the experiment was laid out.</li>
<li>Worked examples on this site are computed by the same engine from the built-in sample data; they illustrate the method, they are not additional validation.</li></ul>
<h2>Run the tests yourself</h2>
<p>These tests are part of the project's automated test suite and run on every change. If you find a result that disagrees with another program, please tell us (<a href="/contact">Contact</a>).</p>"""
        desc = ("How SK Stat results are checked against R, statsmodels, SciPy and published examples, with the datasets, "
                "tolerances and limits. Not a guarantee.")
        return self.p._page("/validation", "How SK Stat Results Are Validated (R, SciPy, Published)", desc,
                            body + self._updated(), [("Home", "/"), ("Validation", None)], "",
                            extra_ld=[self._article_ld("/validation", "How SK Stat results are checked", desc)])

    def changelog(self) -> str:
        blocks = "".join(f'<h2>{escape(v)} <small class="seo-meta">· {escape(d)}</small></h2>' + _list([escape(i) for i in items])
                         for v, d, items in CHANGELOG)
        body = f"""<h1>SK Stat changelog</h1>
<p class="seo-lead seo-answer">What changed in SK Stat, newest first. The engine version is shown in the app's API at <code>/api/version</code>; this build reports {escape(self.p.version)}.</p>{blocks}
<p class="seo-meta">Dates for the 0.2.x entries come from the project's history; versions of individual releases within 0.2.x are not itemised.</p>"""
        return self.p._page("/changelog", "SK Stat Changelog: New Features by Version",
                            "Release notes for SK Stat, newest first, starting with 0.3.0 (split-split plot Tukey simple effects) and a summary of earlier releases.",
                            body, [("Home", "/"), ("Changelog", None)], "")

    # ---- glossary
    def glossary(self) -> str:
        terms = sorted(GLOSSARY, key=lambda t: t[1].lower())
        items = "".join(
            f'<section class="seo-term" id="{i}"><h2><a href="#{i}">{escape(t)}</a></h2><p>{d}</p>'
            + ("<p class=\"seo-meta\">In SK Stat: " + ", ".join(
                f'<a href="/analyses/{a}">{escape(self.p.by_id[a]["name"])}</a>' for a in an if a in self.p.by_id) + "</p>" if an else "")
            + "</section>" for i, t, d, an in terms)
        ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "SK Stat glossary", "url": self.p.site + "/glossary",
              "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": plain(d), "url": f"{self.p.site}/glossary#{i}",
                                  "inDefinedTermSet": self.p.site + "/glossary"} for i, t, d, an in terms]}
        body = f"""<h1>Glossary of agricultural statistics terms</h1>
<p class="seo-lead seo-answer">Definitions and formulas for the terms in SK Stat results: SE(m), SE(d), C.D., C.V., LSD, DMRT, Tukey HSD, weighted t and Satterthwaite degrees of freedom, heritability, GCV and PCV, GCA and SCA, and more.</p>
<p class="seo-meta">{len(terms)} terms · <a href="/guides">step-by-step guides</a> · <a href="/analyses">all analyses</a></p>{items}"""
        desc = ("Plain definitions and formulas for SE(m), SE(d), C.D., C.V., LSD, DMRT, Tukey HSD, heritability, GCV, PCV, "
                "GCA, SCA and other terms in SK Stat results.")
        return self.p._page("/glossary", "Glossary: SE(m), C.D., C.V., LSD, DMRT, GCV, GCA, SCA", desc,
                            body + self._updated(), [("Home", "/"), ("Glossary", None)], "",
                            extra_ld=[ld, self._article_ld("/glossary", "Glossary of agricultural statistics terms", desc)])

    # ---- guides
    def guides_index(self) -> str:
        cards = "".join(f'<a class="seo-card" href="/guides/{g["slug"]}"><b>{escape(g["h1"])}</b><small>{escape(plain(g["intro"])[:150].rsplit(" ", 1)[0])}…</small></a>'
                        for g in GUIDES)
        body = f"""<h1>Statistics guides for agricultural and life-science research</h1>
<p class="seo-lead seo-answer">Step-by-step guides with formulas and worked examples whose numbers are computed by the SK Stat engine: critical difference, ANOVA by hand, transformations, heritability, Mann-Whitney, survival curves and more.</p>
<div class="seo-grid">{cards}</div>
<h2>See also</h2><ul><li><a href="/analyses">All {self.n} analyses</a></li><li><a href="/glossary">Glossary</a></li><li>Compare: <a href="/compare/graphpad-prism-alternative">SK Stat or GraphPad Prism</a> · <a href="/compare/free-spss-alternative">SK Stat or SPSS</a></li><li><a href="/faq">FAQ</a></li></ul>"""
        return self.p._page("/guides", "Statistics Guides for Agri & Life-Science Research",
                            "Step-by-step statistics guides with formulas and worked examples: critical difference, ANOVA by hand, transformations, heritability, Mann-Whitney, survival.",
                            body, [("Home", "/"), ("Guides", None)], "")

    def guide(self, g: dict) -> str:
        parts = [f'<h1>{escape(g["h1"])}</h1>', f'<p class="seo-lead seo-answer">{escape(g["intro"])}</p>',
                 self._open(g["open"]), self._updated(),
                 "<h2>Steps</h2>" + _list(g["steps"], "ol")]
        if g.get("formulas"):
            parts.append("<h2>Formulas</h2>" + "".join(f'<p class="seo-formula"><b>{c}.</b> {f}</p>' for c, f in g["formulas"]))
        if g.get("table"):
            rows = "".join(f'<tr><td><a href="{u}">{escape(a)}</a></td><td>{escape(b)}</td><td>{escape(c)}</td></tr>' for a, b, c, u in g["table"])
            parts.append('<h2>Which design for which situation</h2><div class="seo-table"><table><thead><tr><th>Design</th><th>Use it when</th>'
                         f"<th>Notes</th></tr></thead><tbody>{rows}</tbody></table></div>")
        if g.get("example"):
            parts.append("<h2>Worked example</h2>" + self._example(g))
        if g.get("notes"):
            parts.append("<h2>Notes and cautions</h2>" + _list(g["notes"]))
        parts.append("<h2>Questions</h2>" + _qa_html(g["qa"]))
        parts.append(self._links(g.get("analyses", []), "Analyses used in this guide"))
        terms = [t for t in GLOSSARY if t[0] in g.get("terms", [])]
        if terms:
            parts.append("<h2>Terms</h2>" + _list([f'<a href="/glossary#{i}">{escape(t)}</a>' for i, t, _, _ in terms]))
        others = [x for x in GUIDES if x["slug"] != g["slug"]][:6]
        parts.append('<h2>More guides</h2>' + _list([f'<a href="/guides/{x["slug"]}">{escape(x["h1"])}</a>' for x in others])
                     + '<p><a href="/guides">All guides</a></p>')
        steps = [{"@type": "HowToStep", "position": i + 1, "name": plain(s)[:90], "text": plain(s)} for i, s in enumerate(g["steps"])]
        path = f"/guides/{g['slug']}"
        lds = [self._article_ld(path, g["h1"], g["desc"])]       # every guide is an article; how-to guides also carry HowTo
        if g["kind"] == "howto":
            lds.append({"@context": "https://schema.org", "@type": "HowTo", "name": g["h1"], "description": g["desc"],
                        "inLanguage": "en", "step": steps, "mainEntityOfPage": self.p.site + path})
        return self.p._page(path, g["title"], g["desc"], "\n".join(parts),
                            [("Home", "/"), ("Guides", "/guides"), (g["h1"], None)], "", extra_ld=[*lds, faq_ld(clean_qa(g["qa"]))])

    def _example(self, g: dict) -> str:
        cache = self.p._examples
        key = "guide:" + g["slug"]
        if key not in cache:
            try:
                cache[key] = g["example"]()
            except Exception:
                from seo_pages import log
                log.exception("guide example %s failed", g["slug"])
                cache[key] = "<p>The worked example is temporarily unavailable.</p>"
        return cache[key]

    # ---- compare and use cases
    def comparison(self, c: dict) -> str:
        rows = "".join(f"<tr><td>{escape(a)}</td><td>{escape(b)}</td><td>{escape(o)}</td></tr>" for a, b, o in c["rows"])
        parts = [f'<h1>{escape(c["h1"])}</h1>', f'<p class="seo-lead seo-answer">{escape(c["intro"])}</p>',
                 self._open(c["open"], "Try SK Stat"), f'<p class="seo-meta">{escape(NOT_AFFILIATED.format(who=c["who"]))}</p>',
                 f"<h2>About {escape(c['other'])}</h2><p>{escape(c['about_other'])}</p>",
                 f'<h2>Feature comparison</h2><div class="seo-table"><table><thead><tr><th></th><th>SK Stat</th><th>{escape(c["other"])}</th></tr></thead><tbody>{rows}</tbody></table></div>'
                 f'<p class="seo-meta">Compared as of {COMPARED_AS_OF}, from each product\'s public information.</p>',
                 f"<h2>What {escape(c['other'])} offers that SK Stat does not</h2>" + _list([escape(x) for x in c["other_does"]]),
                 "<h2>Which to choose</h2>" + _list([escape(x) for x in c["choose"]]),
                 f"<h2>Moving your data</h2><p>{escape(c['move'])}</p>", "<h2>Questions</h2>" + _qa_html(c["qa"]),
                 self._links(c["analyses"], "Analyses to try"),
                 "<p>See also: " + ", ".join(f'<a href="/compare/{s}">{escape(x["h1"])}</a>' for s, x in self.compare.items() if s != c["slug"])
                 + ' · <a href="/validation">how results are checked</a></p>', self._updated()]
        path = f"/compare/{c['slug']}"
        return self.p._page(path, c["title"], c["desc"], "\n".join(parts), [("Home", "/"), (c["h1"], None)], "",
                            extra_ld=[self._article_ld(path, c["h1"], c["desc"]), faq_ld(clean_qa(c["qa"]))])

    def use_case(self, c: dict) -> str:
        secs = "".join(f"<h2>{escape(h)}</h2>" + _list(items) for h, items in c["sections"])
        parts = [f'<h1>{escape(c["h1"])}</h1>', f'<p class="seo-lead seo-answer">{escape(c["intro"])}</p>',
                 self._open(c["open"], "Open SK Stat"), secs, "<h2>Questions</h2>" + _qa_html(c["qa"]),
                 self._links(c["analyses"], "Start with"),
                 '<p>See also: <a href="/guides">guides</a> · <a href="/validation">how results are checked</a> · <a href="/cite">how to cite SK Stat</a>'
                 ' · compare with <a href="/compare/graphpad-prism-alternative">GraphPad Prism</a> or <a href="/compare/free-spss-alternative">SPSS</a></p>']
        return self.p._page(f"/use-cases/{c['slug']}", c["title"], c["desc"], "\n".join(parts),
                            [("Home", "/"), (c["h1"], None)], "", extra_ld=[faq_ld(clean_qa(c["qa"]))])
