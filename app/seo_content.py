"""Words people (and AI assistants) search with: other names for each analysis, and the questions the FAQ answers.
Used by the analysis pages, /faq and /llms.txt."""
from __future__ import annotations

# other names, abbreviations and typical searches for each analysis
ALSO_CALLED = {
    "multichar": ["CRD and RBD for many characters at once", "ANOVA for multiple traits",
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
    "lattice": ["alpha lattice design analysis", "alpha design", "resolvable incomplete block design", "PBIB analysis",
                "square lattice", "adjusted means", "relative efficiency over RBD"],
    "missrbd": ["missing plot technique", "Yates missing value formula", "RBD with missing data"],
    "misslsd": ["missing plot in Latin square", "Latin square missing value"],
    "dunnett": ["Dunnett test", "comparison with control", "many-to-one comparison", "treatments vs check",
                "Dunnett test for RBD"],
    "contrasts": ["orthogonal contrasts", "single degree of freedom contrasts", "planned comparisons",
                  "group comparison of treatments", "linear contrasts in ANOVA"],
    "trend": ["orthogonal polynomials", "trend analysis", "linear and quadratic response", "lack of fit",
              "unequally spaced doses", "response to fertiliser levels"],
    "ancova": ["ANCOVA", "analysis of covariance", "adjusted treatment means", "covariate", "homogeneity of slopes"],
    "repeated": ["repeated measures ANOVA", "Mauchly's test of sphericity", "Greenhouse-Geisser correction",
                 "Huynh-Feldt correction", "observations at different days after sowing"],
    "genparam": ["GCV and PCV", "heritability in broad sense", "h2 (bs)", "genetic advance", "genetic advance as % of mean",
                 "variability parameters"],
    "gcorr": ["genotypic correlation", "phenotypic correlation", "environmental correlation", "rg and rp"],
    "path": ["path coefficient analysis", "direct and indirect effects", "Dewey and Lu path analysis"],
    "lxt": ["line x tester analysis", "Kempthorne line by tester", "GCA and SCA effects", "combining ability"],
    "diallel": ["diallel analysis", "Griffing method 1 2 3 4", "general and specific combining ability", "GCA SCA"],
    "stability": ["stability analysis", "Eberhart and Russell", "regression coefficient bi and S2di",
                  "genotype x environment interaction", "G x E"],
    "ammi": ["AMMI analysis", "additive main effects and multiplicative interaction", "AMMI biplot", "AMMI stability value (ASV)",
             "IPCA scores", "genotype x environment interaction"],
    "gge": ["GGE biplot", "which-won-where", "mega-environment analysis", "polygon view", "multi-environment trial"],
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
               "RBD layout", "Latin square layout", "alpha lattice layout"],
    "power": ["number of replications needed", "power analysis", "sample size for field trials"],
    "convert": ["convert Prism data", "long format to wide", "data layout conversion", "Excel template for ANOVA"],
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
     "character in one go, with a summary table across characters. Every design analysis (CRD, RBD, factorial, split "
     "plot, strip plot, split-split plot, Latin square, missing plots) and Line x Tester, diallel and augmented "
     "design also take several characters: either a one-row-per-plot sheet with one column per character, or the "
     "usual table pasted once per character, each under a line with its name and a blank line between them. Each "
     "character gets its own tab. 'Thesis set (one sheet)' runs ANOVA, genetic parameters, correlations and path "
     "analysis from one sheet."),
    ("Which mean comparison tests are available?",
     "LSD (critical difference), Duncan's multiple range test (DMRT) and Tukey's HSD with letter groupings for the "
     "designs, and Tukey, Dunnett, Šidák, Bonferroni, Holm-Šidák and Fisher's LSD for one- and two-way ANOVA. "
     "Dunnett's test against a control and planned contrasts are also available for CRD, RBD and Latin square trials."),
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
     "column per character — works with the designs (CRD, RBD, factorial, split, strip, split-split) and with "
     "genetic parameters, correlations, path analysis, D², stability, AMMI, GGE biplot and the pooled analysis over environments "
     "(add an Environment column for the last four); the converter turns GraphPad Prism grouped tables into it."),
    ("Which plant breeding analyses does SK Stat do?",
     "GCV, PCV, heritability and genetic advance; genotypic and phenotypic correlations; path coefficient analysis; "
     "line × tester and diallel (Griffing methods 1–4) for combining ability; Eberhart and Russell stability; "
     "AMMI analysis and GGE biplots for genotype × environment interaction; "
     "Mahalanobis D² with Tocher clustering; and generation mean analysis."),
    ("Can I export the results for my thesis?",
     "Yes. Results export to Excel, CSV and PDF, graphs download as SVG or PNG, and any table can be copied straight "
     "into Word. Tables follow thesis conventions: SE(m) ±, SE(d), C.D. at 5% and 1%, C.V. and p values."),
    ("Are the results accurate?",
     "Every analysis is cross-checked against R, Python's statsmodels and SciPy, and published textbook examples "
     "(for example Yates' oats split plot). As with any software, check important results independently."),
    ("Is my data stored?",
     "No. Data is processed in memory to compute your results and is not stored on the server. Unfinished inputs are "
     "kept only in your own browser so you can come back to them. There are no cookies; visits are counted anonymously, without the data you analyse."),
    # questions students search for; each answer opens with the direct answer, then the formula or rule
    ("What is the difference between SE(m) and SE(d)?",
     "SE(m) is the standard error of one treatment mean, SE(m) = √(EMS/r); SE(d) is the standard error of the "
     "difference between two treatment means, SE(d) = √(2·EMS/r) = √2 × SE(m), where EMS is the error mean square and "
     "r the number of replications. Tables report mean ± SE(m); the critical difference uses SE(d): C.D. = t × SE(d)."),
    ("How is the coefficient of variation (C.V.) calculated in a field experiment?",
     "C.V. (%) = √EMS ÷ grand mean × 100, where EMS is the error mean square from the ANOVA. It measures the "
     "experimental error relative to the mean, so a lower C.V. means a more precise trial. SK Stat reports it with "
     "every ANOVA."),
    ("When should I use CRD instead of RBD?",
     "Use a completely randomized design (CRD) when the experimental units are uniform, as in a laboratory, growth "
     "chamber or pot experiment. Use a randomized block design (RBD) when the units vary in one direction, as in most "
     "field trials: each block groups similar plots, and the block effect is removed from the error."),
    ("What does NS (non-significant) mean in an ANOVA table?",
     "NS means the calculated F value is smaller than the table F value at the 5% level (p > 0.05), so the data give "
     "no evidence that the treatments differ. The means are then not separated with the C.D.; it is usual to write "
     "NS in place of the C.D. value."),
    ("Which transformation should I use for percentage or count data?",
     "Use the arcsine (angular) transformation, sin⁻¹√p, for percentages, especially when many values fall below 30% "
     "or above 70%. Use the square root, √(x + 0.5), for small counts and data with zeros, and log₁₀(x + 1) when the "
     "standard deviation grows with the mean. Run the ANOVA on the transformed values and report the original means."),
    ("Should I use LSD (C.D.), DMRT or Tukey for comparing means?",
     "Use LSD (the C.D.) for a few planned comparisons, DMRT when your journal or department expects letter groups "
     "in the agricultural style, and Tukey HSD when you compare every pair of many treatments and want to keep the "
     "overall error rate at 5%. LSD finds the most differences and Tukey the fewest."),
    ("How are heritability and genetic advance calculated?",
     "Broad-sense heritability h² (%) = σ²g ÷ σ²p × 100, the share of phenotypic variance that is genetic. Genetic "
     "advance GA = k × σp × h², with k = 2.06 at 5% selection intensity, and GA as % of mean = GA ÷ mean × 100. High "
     "heritability with high genetic advance suggests additive gene action and that simple selection will work."),
    ("What is the difference between GCV and PCV?",
     "GCV = σg ÷ mean × 100 measures genetic variability and PCV = σp ÷ mean × 100 measures total variability, so PCV "
     "is always at least as large as GCV. A small gap between them means the environment has little effect on the "
     "trait, so selection on the phenotype is reliable."),
    ("Does SK Stat work on a mobile phone?",
     "Yes. SK Stat runs in any modern browser on a phone, tablet or computer, with nothing to install. You can paste "
     "data copied from Excel or Google Sheets, upload a CSV or Excel file, and download the results."),
    ("How do I cite SK Stat in my thesis?",
     "Use the citation on the Cite page (sk-stat.vercel.app/cite), which gives the reference in APA style and as "
     "BibTeX with the version number, and a sentence for your methods. Name the analysis you ran, for example: "
     "“Data were analysed as an RBD using SK Stat”, with the version from the Cite page."),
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
    "dunnett": ("Dunnett's Test Calculator for CRD & RBD (Free)",
                "Free Dunnett test against a control for CRD, RBD, Latin square and factorial trials: adjusted p values, SE(d) and "
                "critical difference. No login."),
    "contrasts": ("Orthogonal Contrasts Calculator for ANOVA (Free)",
                  "Free treatment contrasts online: estimate, SE, t, F, p and sum of squares of each planned comparison, with "
                  "a check that the set is orthogonal."),
    "trend": ("Orthogonal Polynomial Trend Analysis Online (Free)",
              "Free linear, quadratic and cubic trend analysis of doses, equally or unequally spaced, with lack of fit and "
              "fitted equations. Paste from Excel."),
    "ancova": ("ANCOVA Calculator: Adjusted Means & C.D. (Free)",
               "Free analysis of covariance for CRD and RBD: adjusted means with SE and C.D., regression coefficient and "
               "equal-slopes test. Paste from Excel."),
    "repeated": ("Repeated Measures ANOVA Calculator Online (Free)",
                 "Free repeated measures ANOVA for treatments measured over time: Mauchly's test, Greenhouse-Geisser and "
                 "Huynh-Feldt corrected p values, C.D."),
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
    "lattice": ("Alpha Lattice Design Analysis Online (Free)",
                "Free alpha lattice analysis: intra-block ANOVA, REML block variance, adjusted means, SE(d), C.D. and "
                "relative efficiency over RBD."),
    "ammi": ("AMMI Analysis Online: Biplot & Stability Value (Free)",
             "Free AMMI analysis of genotype x environment data: combined ANOVA, IPCA F tests, AMMI1 and AMMI2 biplots, "
             "AMMI stability value and ranking."),
    "gge": ("GGE Biplot Online: Which Won Where (Free)",
            "Free GGE biplot for multi-environment trials: which-won-where polygon, winning genotype of each environment "
            "and environment vectors."),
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
             "No login, nothing stored on our servers."),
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
               "Free two-sided Grubbs outlier test, repeated step by step: G statistic, critical value and p "
               "value at each step. Paste your values from Excel."),
    "fisher": ("Fisher's Exact Test Calculator for 2 x 2 Tables (Free)",
               "Free Fisher's exact test for a 2 x 2 table: exact p values, odds ratio and relative risk with 95% "
               "confidence intervals. No login."),
    "rsm": ("Response Surface Methodology Online: 3D Surface & Optimum",
            "Free response surface analysis for two factors, e.g. nitrogen and phosphorus: second-order model, 3D surface, "
            "optimum dose and economic optimum."),
    "layout": ("Field Layout & Randomization Generator (RBD, Latin Square)",
               "Free random field layouts for CRD, RBD, Latin square, split plot, factorial and alpha lattice "
               "trials, with a field map and field book."),
    "convert": ("Convert Prism Data to One Row per Plot",
                "Free converter from GraphPad Prism grouped tables to the standard SK Stat sheet "
                "(one row per plot). Download as Excel."),
}

# titles and descriptions of the index, FAQ and section pages
INDEX_META = ("All Analyses: Free Agricultural & Life-Science Statistics",
              "Every SK Stat analysis, free: experimental designs (CRD, RBD, split plot), plant breeding, "
              "non-parametric tests, probit, survival and trial planning.")
FAQ_META = ("FAQ: C.D., SE(m), C.V., Heritability & ANOVA | SK Stat",
            "Answers with formulas: critical difference (C.D.) in RBD, SE(m) vs SE(d), C.V., transformations, LSD vs "
            "DMRT vs Tukey, heritability, GCV and PCV.")
SECTION_META = {
    "Data Sheet & Template": ("Data Sheet & Template: One Row per Plot for ANOVA",
                              "The standard SK Stat data sheet, one row per plot, with an Excel template and a converter "
                              "from GraphPad Prism tables."),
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
KEYWORDS = ("agricultural statistics, free statistics software, ANOVA online, RBD, CRD, split plot, "
            "critical difference, C.D., SE(m), C.V., heritability, GCV PCV, line x tester, path analysis, "
            "Mann-Whitney U test, arcsine transformation, Kaplan-Meier, probit LD50, statistics for thesis")

# long-form guides for the main analysis pages live in seo_guides.py (worked examples are computed by the engine)
from seo_guides import CONTENT_UPDATED, CONTENT_UPDATED_TEXT, GUIDE  # noqa: E402,F401

# extra guidance on section pages that list only a few analyses (keeps them useful and above "thin page" size);
# trusted HTML, rendered under the section's cards
SECTION_BODY = {
    "Data Sheet & Template": """
<h2>Why one row per plot</h2>
<p>The standard SK Stat sheet holds one row per plot (experimental unit): first the factor columns (Treatment, or
Variety and Nitrogen in a factorial), then a Replication column, then one column for each character you measured
(yield, plant height, days to flowering and so on). Most field books and Excel sheets already look like this, and the
same sheet feeds every design analysis: CRD, RBD, Latin square, factorial, split plot, strip plot and the multi-character
run.</p>
<h2>Converting other layouts</h2>
<p>If your data are in a treatments × replications table, a GraphPad Prism grouped table or a wide sheet with one column
per replication, the converter reshapes them into the standard sheet and shows the Prism grouped-table view beside it.
Open the result in any analysis with one click, or download it as an Excel file.</p>
<h2>Tips for a clean sheet</h2>
<ul>
<li>Keep a single heading row and give treatments clear names (T1, T2 or variety names).</li>
<li>Never type 0 for a missing plot: 0 is read as a measured value. Use the
<a href="/analyses/missrbd">missing plot analysis for RBD</a> or <a href="/analyses/misslsd">Latin square</a>.</li>
<li>Keep one experiment per sheet; analyse seasons or locations together with the pooled analysis.</li>
</ul>
<p>Next: <a href="/guides/rbd-anova-step-by-step">RBD ANOVA, step by step</a> ·
<a href="/guides/critical-difference-cd">how the critical difference is calculated</a>.</p>""",
    "Basic Statistics": """
<h2>Which test for which question</h2>
<ul>
<li>Summarise each character first with <a href="/analyses/descriptive">descriptive statistics</a>: mean, SD, SE, C.V.,
skewness and kurtosis.</li>
<li>Compare one mean with a standard value: <a href="/analyses/t1">one-sample t-test</a>. Compare two independent groups:
<a href="/analyses/t2">two-sample t-test</a>, which checks the variances with an F test and gives both the pooled and the
Welch t. Before and after on the same plants or animals: <a href="/analyses/tpaired">paired t-test</a>.</li>
<li>Counts in categories: <a href="/analyses/chisq">chi-square test of independence</a> for an r × c table (with Yates'
correction for 2 × 2), or <a href="/analyses/chigof">goodness of fit</a> to test a ratio such as Mendel's 9:3:3:1.</li>
<li>Relationships between characters: <a href="/analyses/corr">correlation matrix</a> with p values, and
<a href="/analyses/regression">linear or multiple regression</a> of one character on others.</li>
</ul>
<h2>Before an ANOVA</h2>
<p>Percentages, counts and scores often break the normality and equal-variance assumptions of ANOVA.
<a href="/analyses/transform">Data transformation</a> applies the square-root, logarithmic or angular (arcsine)
transformation so the analysis is valid; report means on the original scale.</p>
<p>Read next: <a href="/guides/choosing-a-data-transformation">choosing a data transformation</a> ·
<a href="/guides/arcsine-transformation-excel">arcsine transformation in Excel</a> ·
<a href="/guides/normality-test-before-anova">normality test before ANOVA</a>.</p>""",
    "Non-parametric Tests": """
<h2>When to use a non-parametric test</h2>
<p>Use these tests when the data are ranks or scores (disease scores, sensory ratings, 0-9 scales), when a few extreme
values dominate, or when measurements stay clearly non-normal even after a transformation. They compare ranks rather than
means, so outliers matter less; the price is somewhat lower power than the t-test or ANOVA when the assumptions of those
tests do hold.</p>
<h2>Which test replaces which</h2>
<ul>
<li>Two independent groups: <a href="/analyses/mannwhitney">Mann-Whitney U</a> instead of the two-sample t-test.</li>
<li>Two paired measurements on the same units: <a href="/analyses/wilcoxon">Wilcoxon signed-rank</a> instead of the
paired t-test.</li>
<li>Three or more independent groups: <a href="/analyses/kruskal">Kruskal-Wallis H</a> instead of one-way ANOVA (CRD).</li>
<li>Treatments in blocks or replications: <a href="/analyses/friedman">Friedman</a> instead of the RBD ANOVA.</li>
</ul>
<p>Not sure your data need one? Check first with a <a href="/guides/normality-test-before-anova">normality test before
ANOVA</a> and see whether a <a href="/guides/choosing-a-data-transformation">transformation</a> fixes the problem. Worked
example: <a href="/guides/mann-whitney-u-test-step-by-step">Mann-Whitney U test, step by step</a>.</p>""",
    "Multivariate & Other": """
<h2>Partial correlation and principal components</h2>
<p>When many characters are measured on the same genotypes, simple correlations can mislead because characters move
together. <a href="/analyses/pcorr">Partial correlation</a> gives the association between two characters with all the
others held constant, each with its t-test. <a href="/analyses/pca">Principal component analysis</a> condenses many
correlated characters into a few components: eigenvalues show how much of the variation each component explains, and the
loadings show which characters drive it. SK Stat runs PCA on the correlation matrix, so characters measured on different
scales count equally.</p>
<h2>Probit analysis for LD50 and LC50</h2>
<p>For bioassays, where insects, pathogens or weeds are exposed to a range of doses and you count how many respond out of
how many tested, <a href="/analyses/probit">probit analysis</a> fits Finney's maximum-likelihood probit regression and
gives LD50 and LD90 with 95% fiducial limits and a heterogeneity chi-square. If the control also shows mortality, apply
Abbott's correction.</p>
<p>Step by step: <a href="/guides/probit-ld50">probit analysis for LD50 and LC50</a> ·
<a href="/guides/genotypic-phenotypic-correlation">genotypic and phenotypic correlation</a>.</p>""",
    "Planning, Simulation & 3D": """
<h2>Plan the trial before you sow</h2>
<ul>
<li><a href="/analyses/layout">Field layout and randomization</a> randomizes a CRD, RBD, Latin square, split plot or
factorial RBD and gives the field sketch, a coloured field map and a field book to record data in.</li>
<li><a href="/analyses/power">Replications and power</a> tells you how many replications you need to detect a difference
of a given size at the C.V. you expect, from the exact power of the ANOVA F test and the LSD (C.D.) test, confirmed by
simulation.</li>
<li><a href="/analyses/rsm">Response surface (3D)</a> fits a second-order surface for two factors, such as nitrogen and
phosphorus rates, tests lack of fit and finds the stationary point (a maximum, minimum or saddle): the best combination
between the tested levels, not only the best level you happened to test.</li>
</ul>
<h2>Why planning pays</h2>
<p>Too few replications is the commonest reason a real treatment difference comes out non-significant, and a layout
randomized and written down before sowing protects the trial against bias. A few minutes here can save a season.</p>
<p>Read next: <a href="/guides/replications-for-field-trials">how many replications a field trial needs</a> ·
<a href="/guides/choosing-an-experimental-design">choosing an experimental design</a>.</p>""",
}
