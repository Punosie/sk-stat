"""Words people (and AI assistants) search with: other names for each analysis, and the questions the FAQ answers.
Used by the analysis pages, /faq and /llms.txt."""
from __future__ import annotations

# other names, abbreviations and typical searches for each analysis
ALSO_CALLED = {
    "multichar": ["CRD and RBD for many characters at once", "OPSTAT one-factor analysis", "ANOVA for multiple traits",
                  "SE(m), SE(d), C.D. and C.V. for every character"],
    "crd": ["completely randomized design", "completely randomised design", "one-way ANOVA with unequal replication",
            "CRD ANOVA", "critical difference CRD"],
    "rbd": ["randomized complete block design", "randomised block design", "RCBD", "RBD ANOVA",
            "critical difference (C.D.) in RBD", "LSD test RBD"],
    "lsd": ["Latin square design ANOVA", "LSD design", "row and column blocking"],
    "factorial": ["factorial RBD", "factorial CRD", "two-factor ANOVA", "three-factor ANOVA", "interaction effects",
                  "2 x 3 factorial experiment"],
    "split": ["split plot design ANOVA", "split-plot analysis", "main plot and sub plot", "Ea and Eb errors"],
    "strip": ["strip plot design", "split block design", "horizontal and vertical factors"],
    "splitsplit": ["split-split plot design", "three-factor split plot", "sub-sub plot", "Tukey HSD simple effects",
                   "split-split plot interaction comparisons"],
    "pooled": ["pooled analysis over years", "pooled ANOVA over locations", "combined analysis of RBD",
               "Bartlett's test for homogeneity of error variances"],
    "augmented": ["augmented block design", "Federer augmented design", "checks and test entries", "adjusted means"],
    "missrbd": ["missing plot technique", "Yates missing value formula", "RBD with missing data"],
    "misslsd": ["missing plot in Latin square", "Latin square missing value"],
    "genparam": ["GCV and PCV", "heritability in broad sense", "h2 (bs)", "genetic advance", "genetic advance as % of mean",
                 "variability parameters"],
    "gcorr": ["genotypic correlation", "phenotypic correlation", "environmental correlation", "rg and rp"],
    "path": ["path coefficient analysis", "direct and indirect effects", "Dewey and Lu path analysis"],
    "lxt": ["line x tester analysis", "Kempthorne line by tester", "GCA and SCA effects", "combining ability"],
    "diallel": ["diallel analysis", "Griffing method 1 2 3 4", "general and specific combining ability", "GCA SCA"],
    "stability": ["stability analysis", "Eberhart and Russell", "regression coefficient bi and S2di",
                  "genotype x environment interaction", "G x E"],
    "d2": ["Mahalanobis D2", "D square analysis", "Tocher's clustering", "genetic divergence", "cluster distances"],
    "gma": ["generation mean analysis", "Hayman's six-parameter model", "scaling tests A B C D", "gene action"],
    "descriptive": ["descriptive statistics", "mean, SD, SE, C.V.", "skewness and kurtosis"],
    "t1": ["one-sample t-test", "single sample t test"],
    "t2": ["two-sample t-test", "independent t test", "Welch t-test", "F-test for equality of variances"],
    "tpaired": ["paired t-test", "before and after comparison"],
    "chisq": ["chi-square test of independence", "contingency table", "Yates correction"],
    "chigof": ["chi-square goodness of fit", "Mendelian ratio test", "9:3:3:1 ratio", "3:1 segregation"],
    "corr": ["Pearson correlation matrix", "correlation coefficient with p value"],
    "regression": ["simple linear regression", "multiple linear regression", "R squared"],
    "transform": ["square root transformation", "log transformation", "arcsine (angular) transformation",
                  "data transformation for ANOVA"],
    "mannwhitney": ["Mann-Whitney U test", "Wilcoxon rank-sum test"],
    "wilcoxon": ["Wilcoxon signed-rank test", "non-parametric paired test"],
    "kruskal": ["Kruskal-Wallis H test", "non-parametric one-way ANOVA"],
    "friedman": ["Friedman test", "non-parametric RBD"],
    "pcorr": ["partial correlation", "partial correlation coefficients"],
    "pca": ["principal component analysis", "PCA biplot", "eigenvalues and loadings"],
    "probit": ["probit analysis", "LD50", "LC50", "Finney probit", "Abbott's correction", "fiducial limits"],
    "oneway": ["one-way ANOVA", "Tukey HSD", "Dunnett test", "Bonferroni", "post-hoc tests", "GraphPad Prism style ANOVA"],
    "twoway": ["two-way ANOVA", "grouped table", "interaction plot", "simple effects"],
    "colstats": ["normality test", "Shapiro-Wilk test", "D'Agostino-Pearson", "Anderson-Darling", "column statistics"],
    "grubbs": ["Grubbs outlier test", "outlier detection"],
    "fisher": ["Fisher's exact test", "2 x 2 table test"],
    "doseresp": ["dose-response curve", "four-parameter logistic", "4PL", "EC50", "IC50"],
    "survival": ["Kaplan-Meier survival curve", "log-rank test", "survival analysis"],
    "rsm": ["response surface methodology", "RSM", "optimum dose", "second-order model", "economic optimum"],
    "layout": ["field layout randomization", "randomization of treatments", "field map and field book",
               "RBD layout", "Latin square layout"],
    "power": ["number of replications needed", "power analysis", "sample size for field trials"],
    "convert": ["convert OPSTAT data", "long format to wide", "data layout conversion", "Excel template for ANOVA"],
}

FAQ = [
    ("What is SK Stat?",
     "SK Stat is a free web application for statistical analysis of agricultural research data. It runs CRD, RBD, "
     "Latin square, factorial, split plot, strip plot and pooled ANOVA with SE(m), SE(d), critical difference (C.D.) "
     "and C.V., plant breeding and genetics analyses, non-parametric tests, multivariate methods and publication "
     "graphs. It needs no login and does not store your data."),
    ("Is SK Stat free?",
     "Yes. Every analysis is free to use, with no account, no limits and no advertising. It is a personal, "
     "non-commercial project; please check important results independently (see the Disclaimer)."),
    ("Is SK Stat a free alternative to OPSTAT?",
     "SK Stat covers the analyses agricultural students commonly run in OPSTAT — one-factor CRD and RBD for many "
     "characters, factorial, split and strip plot designs, genetic parameters, path analysis, line × tester and "
     "diallel — and accepts data in the OPSTAT treatments × replications layout. It is an independent project and is "
     "not affiliated with OPSTAT or CCS Haryana Agricultural University."),
    ("How do I calculate the critical difference (C.D.) for an RBD?",
     "Open the RBD analysis, paste one row per treatment and one column per replication (headings are fine) and "
     "press Analyse. SK Stat gives the ANOVA, SE(m) = √(EMS/r), SE(d) = √(2·EMS/r) and C.D. = t × SE(d) at the 5% and "
     "1% levels, with the t value at the error degrees of freedom, plus letter groupings of the treatment means."),
    ("How do I analyse a split plot experiment online?",
     "Use the Split Plot Design analysis: paste one row per main-plot × sub-plot combination and one column per "
     "replication, or paste the sheet with one row per plot (factor columns and a Replication column). You get the "
     "ANOVA with main-plot (Ea) and sub-plot (Eb) errors, SE(d) and C.D. for every comparison, including the "
     "weighted-t C.D. for levels of one factor within the other."),
    ("Can I analyse several characters (traits) at once?",
     "Yes. 'CRD / RBD — many characters (quick paste)' takes a whole Excel sheet with treatment and replication "
     "columns and one column per character, and gives the ANOVA, means, SE(m), SE(d), C.D. and C.V. for every "
     "character in one go. The design analyses also run every character column of a one-row-per-plot sheet."),
    ("Which mean comparison tests are available?",
     "LSD (critical difference), Duncan's multiple range test (DMRT) and Tukey's HSD with letter groupings for the "
     "designs, and Tukey, Dunnett, Šidák, Bonferroni, Holm-Šidák and Fisher's LSD for one- and two-way ANOVA."),
    ("Can I get Tukey HSD for simple effects in a split-split plot?",
     "Yes. Choose Tukey's HSD in the Split-Split Plot Design analysis. Besides the main effects and the sub-sub plot "
     "factor within each main × sub plot combination, SK Stat compares the sub plot factor within each main × sub-sub "
     "plot combination using the correct split-split error structure: SE(d) = √(2[(c−1)Ec + Eb]/(rc)), with "
     "Satterthwaite degrees of freedom for the combined error. You get grouping letters and every Tukey-adjusted pair "
     "with its q and p value. 'All simple effects' adds the other slices, such as the main plot factor within each sub "
     "plot level."),
    ("What data formats can I use?",
     "Paste straight from Excel, or upload CSV, TSV, TXT or Excel (.xlsx) files. A heading row and a label column are "
     "always allowed. The standard data sheet — one row per plot with factor columns, a Replication column and one "
     "column per character — works with every design, and the converter turns OPSTAT grids and GraphPad Prism grouped "
     "tables into it."),
    ("Which plant breeding analyses does SK Stat do?",
     "GCV, PCV, heritability and genetic advance; genotypic and phenotypic correlations; path coefficient analysis; "
     "line × tester and diallel (Griffing methods 1–4) for combining ability; Eberhart and Russell stability; "
     "Mahalanobis D² with Tocher clustering; and generation mean analysis."),
    ("Can I export the results for my thesis?",
     "Yes. Results export to Excel, CSV and PDF, graphs download as SVG or PNG, and any table can be copied straight "
     "into Word. Tables follow thesis conventions: SE(m) ±, SE(d), C.D. at 5% and 1%, C.V. and p values."),
    ("Are the results accurate?",
     "Every analysis is cross-checked against R, Python's statsmodels and SciPy, and published textbook examples "
     "(for example Yates' oats split plot). As with any software, check important results independently."),
    ("Is my data stored?",
     "No. Data is processed in memory to compute your results and is not stored on the server. Unfinished inputs are "
     "kept only in your own browser so you can come back to them. There are no cookies and no analytics."),
]


# Search-result title (<= 60 characters in all) and description (<= 155) per analysis, written from Search Console
# queries and the keyword research in docs/seo-keywords.md. Only things the page really shows are claimed.
# A title that leaves room for the " | SK Stat" suffix gets it (see Pages._full_title).
META = {
    "mannwhitney": ("Mann-Whitney U Test Calculator Online (Free, Step-by-Step)",
                    "Free Mann-Whitney U test online: paste two groups, get rank sums, U, Z and the p value (exact for small samples) with formulas. Also Wilcoxon rank-sum."),
    "transform": ("Arcsine, Log & Square Root Transformation Calculator",
                  "Free transformation calculator: arcsine (angular, degrees) for percentages, square root sqrt(x+0.5) and log10(x+1) for counts. Paste from Excel."),
    "gcorr": ("Genotypic & Phenotypic Correlation Calculator Online",
              "Free genotypic (rg), phenotypic (rp) and environmental correlation from replicated RBD data, with p values and matrices. For plant breeding; no login."),
    "lxt": ("Line x Tester Analysis Online: GCA, SCA (Free)",
            "Line x tester analysis for plant breeding, free online: ANOVA, GCA and SCA effects with standard errors, variance components. Paste from Excel."),
    "power": ("Number of Replications & Power Calculator (Free)",
              "How many replications does your field trial need? Exact ANOVA F-test power from C.V. and the difference to detect, checked by simulation. Free."),
    "rbd": ("RBD ANOVA Online: SE(m), C.D. & C.V. Calculator (Free)",
            "Free RBD (RCBD) ANOVA online: SE(m), SE(d), critical difference (C.D.) at 5% and 1%, C.V. and LSD, DMRT or "
            "Tukey letter groups. Paste from Excel, no login."),
    "crd": ("CRD ANOVA Online: SE(m), C.D. & C.V. Calculator (Free)",
            "Free CRD ANOVA online, equal or unequal replication: SE(m), SE(d), critical difference (C.D.), C.V. and LSD, DMRT or Tukey groups. No login."),
    "split": ("Split Plot Design ANOVA Online with C.D. (Free)",
              "Free split plot ANOVA online with main-plot and sub-plot errors, SE(m), SE(d), C.D. and C.V. for every comparison, plus interaction means."),
    "strip": ("Strip Plot Design ANOVA Online with C.D. (Free)",
              "Free strip plot (split block) ANOVA online with three error terms, SE(m), SE(d), C.D. and C.V. for each comparison and interaction means."),
    "splitsplit": ("Split-Split Plot ANOVA Online: C.D. & Tukey (Free)",
                   "Free split-split plot ANOVA: errors (a), (b), (c), SE(m), SE(d), C.D., C.V., letter groups and Tukey "
                   "simple effects of sub plots within main × sub-sub."),
    "factorial": ("Factorial ANOVA Online (2- and 3-Factor) with C.D.",
                  "Free 2- or 3-factor factorial ANOVA in RBD or CRD: main effects and interactions, SE(m), SE(d), C.D., "
                  "C.V. and letter groups. Paste from Excel, no login."),
    "genparam": ("GCV, PCV, Heritability & Genetic Advance Calculator",
                 "Free GCV, PCV, broad-sense heritability and genetic advance (% of mean) from replicated RBD data, many "
                 "characters at once, with the ANOVA. No login."),
    "path": ("Path Coefficient Analysis Online for Plant Breeding",
             "Free path coefficient analysis online: direct and indirect effects of characters on yield from genotypic or phenotypic correlations. No login."),
    "diallel": ("Diallel Analysis Online: GCA & SCA (Griffing)",
                "Free diallel analysis by Griffing's methods 1 to 4: ANOVA, GCA and SCA effects, reciprocal effects and "
                "standard errors. Paste your plot data, no login."),
    "stability": ("Eberhart-Russell Stability Analysis Online (Free)",
                  "Free Eberhart and Russell stability analysis: regression coefficient bi, deviation S2di and mean performance of genotypes over environments."),
    "oneway": ("One-Way ANOVA Calculator with Tukey & Dunnett (Free)",
               "Free one-way ANOVA with Tukey, Dunnett, Bonferroni, Sidak or Holm tests, adjusted p values and 95% CIs, plus Welch's ANOVA and a bar graph."),
    "twoway": ("Two-Way ANOVA Calculator with Post-Hoc Tests (Free)",
               "Free two-way ANOVA with replicates: interaction and main effects (Type III), % of variation, cell means, Tukey or Sidak simple-effect tests."),
    "survival": ("Kaplan-Meier Survival Curve & Log-Rank Test Online",
                 "Free Kaplan-Meier survival curves online with Greenwood SE, median survival, the log-rank (Mantel-Cox) test "
                 "and hazard ratio. Paste time, event and group."),
    "probit": ("Probit Analysis LD50 / LC50 Calculator Online (Free)",
               "Free Finney probit analysis online: LD50 and LC50 (and LD90) with 95% fiducial limits, slope, heterogeneity "
               "chi-square and Abbott's correction. No login."),
    "doseresp": ("Dose-Response Curve & EC50 Calculator Online (Free)",
                 "Free four-parameter (4PL) dose-response curve fit online: EC50 or IC50 with 95% CI, hill slope, top and "
                 "bottom, R-squared and a fitted-curve graph."),
    "kruskal": ("Kruskal-Wallis Test Calculator Online (Free)",
                "Free Kruskal-Wallis H test online for 3 or more groups, equal or unequal sizes: rank sums, tie-corrected H, "
                "df and p value. Paste from Excel, no login."),
    "multichar": ("CRD / RBD ANOVA for Many Characters at Once (Free)",
                  "Paste a whole Excel sheet and get CRD or RBD ANOVA, means, SE(m), SE(d), C.D. and C.V. for every "
                  "character in one go. Free, no login."),
    "lsd": ("Latin Square Design ANOVA Online with C.D. (Free)",
            "Free Latin square ANOVA online: rows, columns and treatments, SE(m), SE(d), C.D. at 5% and 1%, C.V. and "
            "letter groups. Paste from Excel."),
    "pooled": ("Pooled ANOVA of RBD over Years or Locations (Free)",
               "Free pooled RBD analysis over years or locations: combined ANOVA with Bartlett's test of error "
               "homogeneity, interaction with environment and C.D."),
    "augmented": ("Augmented Block Design Analysis Online (Federer)",
                  "Free augmented block design (Federer) analysis: ANOVA, block effects from the checks, adjusted means, SE(d) "
                  "and C.D. Paste block, entry and value."),
    "d2": ("Mahalanobis D2 & Tocher Clustering Online (Free)",
           "Free Mahalanobis D-square genetic divergence and Tocher clustering of genotypes from replicated data, "
           "with cluster means and inter-cluster distances."),
    "gma": ("Generation Mean Analysis Online: Scaling Tests, Gene Action",
            "Free generation mean analysis from P1, P2, F1, F2, BC1 and BC2: scaling tests, joint scaling and the "
            "six-parameter model for gene action."),
    "descriptive": ("Descriptive Statistics Calculator Online (Free)",
                    "Free descriptive statistics online: mean, median, SD, SE, C.V., skewness and kurtosis for every column "
                    "you paste from Excel. No login."),
    "t2": ("Two-Sample t-Test Calculator Online (Free)",
           "Free independent two-sample t-test online with Welch's correction and an F test for equal variances. Paste "
           "two columns from Excel, no login."),
    "tpaired": ("Paired t-Test Calculator Online (Free)",
                "Free paired t-test online for before-and-after or matched data: mean difference, SE, t, df and p value. "
                "Paste two columns from Excel."),
    "chisq": ("Chi-Square Test of Independence Calculator (Free)",
              "Free chi-square test for a contingency table, with expected counts and optional Yates correction. Paste "
              "your counts from Excel, no login."),
    "chigof": ("Chi-Square Goodness of Fit: Mendelian Ratio Test (Free)",
               "Free chi-square goodness-of-fit calculator for Mendelian ratios such as 3:1 and 9:3:3:1 or any expected "
               "ratio. Observed vs expected, chi-square, df and p."),
    "corr": ("Correlation Matrix Calculator with p Values (Free)",
             "Free Pearson correlation matrix online with p values for every pair of columns pasted from Excel. "
             "No login, nothing stored."),
    "regression": ("Linear & Multiple Regression Calculator Online (Free)",
                   "Free simple and multiple linear regression online: coefficients, standard errors, t, p values, "
                   "R-squared and ANOVA. Paste from Excel."),
    "pca": ("Principal Component Analysis (PCA) Online (Free)",
            "Free principal component analysis online: eigenvalues, variance explained, eigenvectors and loadings with "
            "a graph. Paste a data table from Excel."),
    "wilcoxon": ("Wilcoxon Signed-Rank Test Calculator Online (Free)",
                 "Free Wilcoxon signed-rank test for paired data: W+, W-, Z and the p value (exact for small samples). Paste "
                 "two columns from Excel."),
    "friedman": ("Friedman Test Calculator Online (Free)",
                 "Free Friedman test online, the non-parametric analysis of a randomized block design: rank sums, "
                 "chi-square, df, p value and Kendall's W."),
    "colstats": ("Normality Test Online: Shapiro-Wilk & Column Statistics",
                 "Free normality tests (Shapiro-Wilk, D'Agostino-Pearson, Anderson-Darling) with descriptive statistics, "
                 "SD, SEM and 95% CI for each column."),
    "grubbs": ("Grubbs Outlier Test Calculator Online (Free)",
               "Free two-sided Grubbs outlier test, repeated step by step: G statistic, critical value and approximate p "
               "value at each step. Paste your values from Excel."),
    "fisher": ("Fisher's Exact Test Calculator for 2 x 2 Tables (Free)",
               "Free Fisher's exact test for a 2 x 2 table: exact p values, odds ratio and relative risk with 95% "
               "confidence intervals. No login."),
    "rsm": ("Response Surface Methodology Online: 3D Surface & Optimum",
            "Free response surface analysis for two factors, e.g. nitrogen and phosphorus: second-order model, 3D surface, "
            "optimum dose and economic optimum."),
    "layout": ("Field Layout & Randomization Generator (RBD, Latin Square)",
               "Free random field layouts for CRD, RBD, Latin square, split plot and factorial trials, with a field map "
               "and a field book. Reproducible with a seed."),
    "convert": ("Convert OPSTAT or Prism Data to One Row per Plot",
                "Free converter from OPSTAT grids and GraphPad Prism grouped tables to the standard SK Stat sheet "
                "(one row per plot). Download as Excel."),
}

# titles and descriptions of the index, FAQ and section pages
INDEX_META = ("All Analyses: Free Agricultural & Life-Science Statistics",
              "Every SK Stat analysis, free: experimental designs (CRD, RBD, split plot), plant breeding, "
              "non-parametric tests, probit, survival and trial planning.")
FAQ_META = ("SK Stat FAQ: Free OPSTAT Alternative, C.D. in RBD, ANOVA",
            "Answers about SK Stat: free ANOVA, critical difference (C.D.) in RBD, split plot, many characters at once, "
            "breeding analyses and thesis export.")
SECTION_META = {
    "Data Sheet & Template": ("Data Sheet & Template: One Row per Plot for ANOVA",
                              "The standard SK Stat data sheet, one row per plot, with an Excel template and a converter "
                              "from OPSTAT grids and GraphPad Prism tables."),
    "Basic Statistics": ("Basic Statistics Online: t-Tests, Chi-Square, Regression",
                         "Free online t-tests, chi-square tests, correlation, regression, descriptive statistics and data "
                         "transformations. Paste from Excel, no login."),
    "Experimental Designs": ("Experimental Design ANOVA Online: CRD, RBD, Split Plot",
                             "Free ANOVA for CRD, RBD, Latin square, factorial, split, strip and split-split plot designs "
                             "with SE(m), SE(d), C.D. and C.V."),
    "Plant Breeding & Genetics": ("Plant Breeding Statistics Online: GCV, Line x Tester",
                                  "Free plant breeding analyses: GCV, PCV, heritability, path analysis, line x tester, "
                                  "diallel, stability, D-square and generation means."),
    "Non-parametric Tests": ("Non-Parametric Tests Online: Mann-Whitney, Kruskal-Wallis",
                             "Free Mann-Whitney, Wilcoxon signed-rank, Kruskal-Wallis and Friedman tests online. Paste "
                             "your data from Excel; no login."),
    "Multivariate & Other": ("PCA, Partial Correlation & Probit LD50 Online",
                             "Free principal component analysis, partial correlation and Finney probit analysis for "
                             "LD50 and LC50 with fiducial limits."),
    "Advanced Analysis & Graphs": ("One-Way & Two-Way ANOVA, Dose-Response, Survival",
                                   "Free one- and two-way ANOVA with post-hoc tests, normality tests, outliers, "
                                   "dose-response EC50 and Kaplan-Meier survival curves."),
    "Planning, Simulation & 3D": ("Trial Planning Online: Replications, Layout, 3D Surface",
                                  "Plan a trial before sowing: number of replications and power, random field layouts "
                                  "and 3D response surfaces. Free."),
}

SITE_NAME = "SK Stat"
HOME_TITLE = "SK Stat: Free Agricultural Statistics Online | ANOVA, C.D."
HOME_DESC = ("Free, no-login statistics for agri and life-science research: CRD, RBD, split plot ANOVA with SE(m), C.D., "
             "C.V., breeding and tests. Excel upload.")
KEYWORDS = ("agricultural statistics, OPSTAT alternative, free statistics software, ANOVA online, RBD, CRD, split plot, "
            "critical difference, C.D., SE(m), C.V., heritability, GCV PCV, line x tester, path analysis, "
            "Mann-Whitney U test, arcsine transformation, Kaplan-Meier, probit LD50, statistics for thesis")

# long-form guides for the main analysis pages live in seo_guides.py (worked examples are computed by the engine)
from seo_guides import CONTENT_UPDATED, CONTENT_UPDATED_TEXT, GUIDE  # noqa: E402,F401
