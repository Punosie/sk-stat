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
