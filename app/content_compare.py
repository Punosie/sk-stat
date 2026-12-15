"""Comparison pages (/compare/<slug>) and use-case pages (/use-cases/<slug>).

Comparisons are deliberately even-handed: what SK Stat does, what the other tool does that SK Stat does not, and when the
other tool is the better choice. SK Stat is independent of, and not affiliated with, any tool named here. The facts
about SK Stat are checked against the app; for other products only well-established, general facts are stated."""
from __future__ import annotations

NOT_AFFILIATED = ("SK Stat is an independent project. It is not affiliated with, endorsed by or sponsored by {who}; "
                  "product names are used only to describe compatibility and to help you compare tools. Features of other "
                  "products change, so check their own sites for their current features.")

COMPARE: list[dict] = [
    dict(slug="opstat-alternative", title="OPSTAT Alternative: SK Stat, Free Online Statistics",
         desc="SK Stat as a free OPSTAT alternative: which agricultural analyses it covers, what is different, how to bring OPSTAT data and when to stay with OPSTAT.",
         h1="SK Stat as an OPSTAT alternative",
         other="OPSTAT", who="OPSTAT or CCS Haryana Agricultural University",
         intro="SK Stat is a free web app for the analyses agricultural students commonly run in OPSTAT: CRD and RBD, factorial, split, strip and "
               "split-split plot designs, genetic parameters, path analysis, line x tester and diallel. It reads the OPSTAT treatments x "
               "replications layout, needs no login and stores nothing. It is independent of OPSTAT.",
         about_other="OPSTAT is a free online statistics package for agricultural data from CCS Haryana Agricultural University, Hisar, "
                     "widely used by agricultural students in India. It is an established tool with an institutional origin; SK Stat is a "
                     "newer, personal project.",
         rows=[["Cost", "Free, no account", "Free (check its site for access terms)"],
               ["Where it runs", "In your browser; nothing to install", "Web-based"],
               ["Data input", "Paste from Excel; upload CSV, TSV, TXT or XLSX; OPSTAT treatments × replications grids; one-row-per-plot sheet", "Check its site for current input options"],
               ["Experimental designs", "CRD, RBD, Latin square, factorial (2 and 3 factors), split, strip, split-split, pooled over environments, augmented, missing plots",
                "Check its site for its current list"],
               ["Output for theses", "ANOVA, SE(m), SE(d), C.D. at 5% and 1%, C.V., letter groups; copy into Word; export Excel, CSV, PDF, SVG, PNG", "Check its site"],
               ["Plant breeding", "GCV, PCV, heritability, genetic advance, correlations, path analysis, line x tester, diallel, Eberhart-Russell stability, D², generation means", "Check its site"],
               ["Also in SK Stat", "Non-parametric tests, one- and two-way ANOVA with Tukey/Dunnett, dose-response, Kaplan-Meier, probit, power and field layouts", "Not a point of comparison here"],
               ["Backing", "Personal project of two developers; no institution or service level", "University-developed; long track record"]],
         other_does=["An institutional origin and long history: some departments and examiners know its output format and may expect it.",
                     "Any analysis in OPSTAT that SK Stat does not have. SK Stat covers the common ones listed above, but we have not mapped OPSTAT's whole menu; check that your analysis is available before relying on SK Stat.",
                     "Support from the people who maintain it, and a long record of use by students."],
         choose=["Choose SK Stat when you want a fast, login-free tool, need several analyses (designs, breeding, graphs and tests) in one place, or want to paste a one-row-per-plot sheet.",
                 "Stay with OPSTAT when your supervisor or university requires it, or when you need an analysis that SK Stat does not offer.",
                 "Cross-check: running the same data through both is a good way to build confidence; differences beyond rounding are worth reporting to us."],
         move="Paste your OPSTAT treatments × replications grid (rows = treatments, columns = replications) into the matching SK Stat analysis. The "
              "Convert data to template tool turns OPSTAT grids into the standard one-row-per-plot sheet and back.",
         open="convert", analyses=["rbd", "crd", "factorial", "split", "genparam", "lxt"],
         qa=[("Is SK Stat the same as OPSTAT?", "No. SK Stat is a separate, independent project. It covers many of the analyses students use in OPSTAT and accepts data in the OPSTAT layout, but it is not affiliated with OPSTAT or CCS Haryana Agricultural University."),
             ("Will SK Stat give the same C.D. as OPSTAT?", "For standard designs SK Stat uses the textbook formulas (Gomez and Gomez, 1984), so the ANOVA and critical difference are expected to agree with any program that uses the same formulas, apart from rounding. We have not compared every OPSTAT analysis ourselves. If you find a difference, please tell us through Feedback."),
             ("Can I cite SK Stat in my thesis?", "Yes; see the citation page for APA and BibTeX. Also cite the original references of the statistical methods, and check results independently before publishing.")]),

    dict(slug="graphpad-prism-alternative", title="Free GraphPad Prism Alternative for ANOVA and Curves",
         desc="SK Stat as a free GraphPad Prism alternative for ANOVA, post-hoc tests, dose-response and survival curves: what it covers, what Prism does that it does not.",
         h1="SK Stat as a free GraphPad Prism alternative",
         other="GraphPad Prism", who="GraphPad Software or Dotmatics",
         intro="SK Stat covers a slice of what GraphPad Prism users run: t-tests, one- and two-way ANOVA with Tukey, Dunnett and other post-hoc tests, "
               "normality tests, outliers, four-parameter dose-response with EC50, Kaplan-Meier with log-rank and non-parametric tests. It is "
               "free and browser-based. Prism is far broader: this is an alternative for specific tasks, not a replacement.",
         about_other="GraphPad Prism is commercial desktop software for scientific graphing and statistics, widely used in biology and medicine.",
         rows=[["Cost", "Free, no account", "Commercial licence"],
               ["Where it runs", "In your browser", "Desktop application"],
               ["One-way ANOVA with post-hoc", "Tukey, Dunnett, Šidák, Bonferroni, Holm-Šidák, Fisher's LSD; Welch and Brown-Forsythe checks; 95% CIs", "Yes, with a wider set of options"],
               ["Two-way ANOVA", "Type III sums of squares, unbalanced data, simple-effect comparisons, grouped graph", "Yes, including repeated-measures and mixed-effects models"],
               ["Dose-response", "Four-parameter logistic fit with EC50, CI, R²", "Many nonlinear models and global fitting"],
               ["Survival", "Kaplan-Meier, log-rank, hazard ratio (O/E method)", "Yes, with more options"],
               ["Graphs", "Bars with data points, grouped bars, box plots, curves, survival steps; SVG or PNG export", "Extensive, highly customisable publication graphs linked to data tables"],
               ["Importing Prism data", "Converter for Prism grouped tables to a one-row-per-plot sheet", "Native"],
               ["Support and documentation", "FAQ and guides on this site; feedback by e-mail", "Official support and manuals"]],
         other_does=["Repeated-measures and mixed-effects analyses, a large library of nonlinear regression models and many more graph types.",
                     "Fine control over graph appearance, graphs that update with the data, and project files.",
                     "Official support, documentation and an offline desktop application with no reliance on a website."],
         choose=["Choose SK Stat for a quick, free ANOVA with post-hoc tests, a dose-response EC50, a survival curve or a normality check, and when you do not have a licence.",
                 "Choose Prism when you need repeated-measures or mixed models, other nonlinear models, or polished figure customisation, or when your lab already standardises on it.",
                 "Never mix methods silently: state which software and options produced each result."],
         move="Use Convert data to template to turn a Prism grouped table into the standard sheet. The two-way ANOVA analysis also reads a grouped layout (row-factor rows, replicates side by side for each column level).",
         open="oneway", analyses=["oneway", "twoway", "doseresp", "survival", "colstats"],
         qa=[("Can SK Stat make the same graphs as Prism?", "It draws the common ones (bars with individual points, grouped bars, box plots, dose-response and survival curves) and exports SVG or PNG. It does not offer Prism's level of graph customisation."),
             ("Does SK Stat do repeated-measures ANOVA?", "No. Its ANOVA analyses cover independent groups (one-way and two-way) and agricultural designs. Use software that supports repeated measures for such data."),
             ("Is the dose-response fit the same as Prism's?", "SK Stat fits the four-parameter logistic (log agonist vs response, variable slope), checked against the R package drc. Prism offers many more models.")]),

    dict(slug="free-spss-alternative", title="Free SPSS Alternative for Agricultural Statistics",
         desc="Looking for a free SPSS alternative? SK Stat covers ANOVA, designs, breeding statistics and tests for agri and life-science, but not SPSS's full range. Compare.",
         h1="SK Stat as a free SPSS alternative for agricultural statistics",
         other="IBM SPSS Statistics", who="IBM or SPSS",
         intro="SK Stat is a free alternative to SPSS only for a defined slice: ANOVA and agricultural field designs with SE(m), C.D. and C.V., "
               "plant breeding statistics, common tests and basic regression, in a browser with no login. SPSS covers far more, such as mixed models, "
               "logistic regression and factor analysis. For a general free package, R, jamovi and JASP are also worth considering.",
         about_other="IBM SPSS Statistics is commercial, general-purpose statistics software with a menu-driven interface and a syntax language.",
         rows=[["Cost", "Free, no account", "Commercial licence"],
               ["Where it runs", "In your browser", "Desktop application"],
               ["Agricultural designs (CRD, RBD, split plot…)", "Built in, with SE(m), SE(d), C.D., C.V. and letter groups", "Possible through its general linear models; output is organised differently"],
               ["Plant breeding (GCV, line x tester, diallel…)", "Built in", "No dedicated procedures that we know of; can be derived from its ANOVA output"],
               ["Tests and basic models", "t-tests, chi-square, correlation, linear and multiple regression, non-parametric tests, one- and two-way ANOVA", "Yes, and a much larger range"],
               ["Advanced methods", "No mixed models, logistic regression, factor analysis, cluster analysis or Cox regression", "Yes"],
               ["Scripting and large data", "No scripting; paste or upload sheets", "Syntax, scripting, large data files"],
               ["Support", "FAQ and guides on this site", "Official support and documentation"]],
         other_does=["Mixed models, repeated measures, logistic and other generalised linear models, factor analysis, cluster analysis and Cox regression.",
                     "Scripting and reproducible syntax, large data management and official support."],
         choose=["Choose SK Stat if your work is mostly ANOVA of experiments, breeding statistics and standard tests, and you want a free tool that outputs thesis-style tables.",
                 "Choose SPSS (or R, jamovi, JASP) when you need methods outside that slice or scripted, reproducible analyses.",
                 "If your institution provides SPSS, check whether it is required for your thesis."],
         move="Export your data from SPSS or Excel as CSV or XLSX and upload it, or paste it. Use the standard data sheet: one row per plot, with factor columns, Replication and one column per character.",
         open="rbd", analyses=["rbd", "factorial", "oneway", "regression", "mannwhitney"],
         qa=[("Is SK Stat a full replacement for SPSS?", "No. It does a defined set of analyses well and for free, but it is not a general-purpose statistics package."),
             ("What other free alternatives exist?", "R is the most complete free option; jamovi and JASP are free, menu-driven programs. They are independent projects and are not affiliated with SK Stat."),
             ("Are the results compatible with SPSS output?", "Where both run the same standard method (for example one-way ANOVA or a t-test) the numbers agree up to rounding. SK Stat's results are checked against R, statsmodels and SciPy.")]),
]

USE_CASES: list[dict] = [
    dict(slug="students-thesis", title="Statistics for Your Thesis: Free ANOVA and Tables",
         desc="Free thesis statistics for agriculture and life-science students: ANOVA with SE(m), C.D. and C.V., tables to paste into Word, graphs, and how to cite SK Stat.",
         h1="SK Stat for a thesis or dissertation",
         intro="For an agriculture or life-science thesis, SK Stat gives the tables examiners expect: ANOVA with SE(m), SE(d), C.D. at 5% and 1%, C.V. "
               "and letter groups. Paste from Excel, copy tables into Word and download graphs. It is free, needs no login and stores nothing. Check "
               "important results independently, and cite SK Stat with the original method references.",
         sections=[("A workflow that works", ["Lay out the data as one row per plot (factor columns, Replication, one column per character) with the <a href=\"/#template\">template</a>, or paste treatments × replications grids.",
                                            "Choose the analysis that matches your design (<a href=\"/guides/choosing-an-experimental-design\">how to choose</a>) and run it; use the Method field to pick LSD / C.D., DMRT or Tukey HSD.",
                                            "Copy the tables into Word or export Excel, CSV or PDF; download graphs as SVG or PNG.",
                                            "Write the methods: design, software (<a href=\"/cite\">how to cite SK Stat</a>), the mean comparison test and the significance level."]),
                   ("Common thesis analyses", ["<a href=\"/analyses/rbd\">RBD</a> and <a href=\"/analyses/crd\">CRD</a> for one factor; <a href=\"/analyses/multichar\">many characters at once</a> from one sheet.",
                                               "<a href=\"/analyses/factorial\">Factorial</a>, <a href=\"/analyses/split\">split plot</a>, <a href=\"/analyses/strip\">strip plot</a> and <a href=\"/analyses/pooled\">pooled analysis over years</a>.",
                                               "<a href=\"/analyses/corr\">Correlation</a>, <a href=\"/analyses/regression\">regression</a> and <a href=\"/analyses/transform\">transformations</a>.",
                                               "Non-parametric alternatives: <a href=\"/analyses/mannwhitney\">Mann-Whitney</a>, <a href=\"/analyses/kruskal\">Kruskal-Wallis</a>."]),
                   ("Be careful", ["SK Stat is a personal project and its results are provided as is; verify important results, and ask your supervisor which methods your department expects.",
                                   "Report the design, error terms and test used, not only the p values.",
                                   "Read <a href=\"/validation\">how results are checked</a> and the <a href=\"/disclaimer\">Disclaimer</a>."])],
         open="rbd", analyses=["rbd", "factorial", "split", "multichar"],
         qa=[("Can I use SK Stat for my thesis?", "Yes, it is free to use. Because it is a personal project provided as is, verify important results, cite it properly and follow the methods your institution expects."),
             ("Is my data private?", "Data is processed in memory to compute your results and is not stored on the server; unfinished inputs stay in your own browser. See the Privacy page.")]),

    dict(slug="agronomy-field-trials", title="Field Trial Statistics: CRD, RBD, Split Plot, Pooled",
         desc="Analyse agronomy field trials free online: RBD, factorial, split and strip plots, pooled analysis over years, missing plots, layouts and replications needed.",
         h1="SK Stat for agronomy field trials",
         intro="Agronomy trials usually need an RBD or factorial ANOVA, often split or strip plots for irrigation or tillage, pooled analysis over seasons "
               "and locations, and a plan for replications before sowing. SK Stat covers these with SE(m), SE(d), C.D. and C.V., and generates randomized "
               "field layouts. Free, in the browser, no login.",
         sections=[("Before sowing", ["<a href=\"/analyses/power\">Replications and power</a>: how many replications your C.V. and target difference need (<a href=\"/guides/replications-for-field-trials\">guide</a>).",
                                      "<a href=\"/analyses/layout\">Field layout and randomization</a>: RBD, CRD, Latin square, split plot and factorial plans with a field map and field book.",
                                      "<a href=\"/guides/choosing-an-experimental-design\">Choosing a design</a>."]),
                   ("After harvest", ["One factor: <a href=\"/analyses/rbd\">RBD</a>, <a href=\"/analyses/crd\">CRD</a>, <a href=\"/analyses/lsd\">Latin square</a>; several characters at once with <a href=\"/analyses/multichar\">quick paste</a>.",
                                      "Several factors: <a href=\"/analyses/factorial\">factorial</a>, <a href=\"/analyses/split\">split plot</a>, <a href=\"/analyses/strip\">strip plot</a>, <a href=\"/analyses/splitsplit\">split-split plot</a>.",
                                      "Over seasons or sites: <a href=\"/analyses/pooled\">pooled RBD</a> with Bartlett's test of error homogeneity; <a href=\"/analyses/stability\">stability analysis</a>.",
                                      "Lost plots: <a href=\"/analyses/missrbd\">RBD with missing plots</a> and <a href=\"/analyses/misslsd\">Latin square with missing plots</a>.",
                                      "Dose and rate experiments: <a href=\"/analyses/rsm\">response surface and optimum dose</a>."])],
         open="rbd", analyses=["rbd", "split", "pooled", "power", "layout"],
         qa=[("Can I analyse a trial repeated over years?", "Yes. The pooled RBD analysis takes one treatments × replications block per year or location, tests homogeneity of the error variances with Bartlett's test and gives the combined ANOVA."),
             ("Does it handle missing plots?", "Yes for an RBD and a Latin square: the missing value is estimated by least squares and the error degrees of freedom are reduced accordingly.")]),

    dict(slug="plant-breeding", title="Plant Breeding Statistics: GCV, Path, Line x Tester",
         desc="Free plant breeding statistics online: GCV, PCV, heritability, genetic advance, correlation, path analysis, line x tester, diallel, stability and D-square.",
         h1="SK Stat for plant breeding",
         intro="Plant breeders can run variability parameters (GCV, PCV, heritability, genetic advance), genotypic and phenotypic correlation, path analysis, "
               "line x tester, diallel, Eberhart-Russell stability, Mahalanobis D² and generation means in one free web app. Paste replicated data from Excel; "
               "no login, nothing stored.",
         sections=[("Variability and association", ["<a href=\"/analyses/genparam\">GCV, PCV, heritability and genetic advance</a> (<a href=\"/guides/heritability-gcv-pcv\">guide</a>).",
                                                   "<a href=\"/analyses/gcorr\">Genotypic and phenotypic correlation</a> (<a href=\"/guides/genotypic-phenotypic-correlation\">guide</a>) and <a href=\"/analyses/path\">path analysis</a>."]),
                   ("Combining ability and gene action", ["<a href=\"/analyses/lxt\">Line x tester</a> (<a href=\"/guides/line-x-tester-analysis\">guide</a>) and <a href=\"/analyses/diallel\">diallel (Griffing methods 1 to 4)</a>.",
                                                         "<a href=\"/analyses/gma\">Generation mean analysis</a> with scaling tests and the six-parameter model."]),
                   ("Stability, divergence and selection trials", ["<a href=\"/analyses/stability\">Eberhart-Russell stability</a> over environments.",
                                                                   "<a href=\"/analyses/d2\">Mahalanobis D² and Tocher clustering</a>.",
                                                                   "<a href=\"/analyses/augmented\">Augmented block design</a> for many entries with few seeds."])],
         open="genparam", analyses=["genparam", "gcorr", "path", "lxt", "diallel"],
         qa=[("What data do I need for GCV and heritability?", "Replicated data (an RBD) of the genotypes for each character. The ANOVA of each character gives the genotype and error mean squares from which the variance components follow."),
             ("Are the combining-ability results checked?", "Yes: line x tester and diallel results are checked against independent least-squares fits and published datasets (see the validation page).")]),

    dict(slug="biology-lab", title="Lab Biology Statistics: ANOVA, Tukey, EC50, Survival",
         desc="Free online statistics for biology and life-science labs: t-tests, one- and two-way ANOVA with post-hoc tests, normality, outliers, EC50, probit LD50, survival.",
         h1="SK Stat for biology and life-science labs",
         intro="Lab biologists can compare groups with t-tests and one- or two-way ANOVA with Tukey or Dunnett tests, check normality and outliers, fit "
               "dose-response curves for EC50, estimate LD50 by probit analysis and plot Kaplan-Meier curves. It runs in the browser, is free, and needs no "
               "login. It does not cover repeated-measures or mixed models.",
         sections=[("Comparing groups", ["<a href=\"/analyses/t2\">Two-sample t-test</a>, <a href=\"/analyses/tpaired\">paired t-test</a>, <a href=\"/analyses/oneway\">one-way ANOVA with post-hoc tests</a>, <a href=\"/analyses/twoway\">two-way ANOVA</a>.",
                                         "Non-parametric: <a href=\"/analyses/mannwhitney\">Mann-Whitney</a>, <a href=\"/analyses/wilcoxon\">Wilcoxon</a>, <a href=\"/analyses/kruskal\">Kruskal-Wallis</a>, <a href=\"/analyses/friedman\">Friedman</a>.",
                                         "Counts: <a href=\"/analyses/chisq\">chi-square</a> and <a href=\"/analyses/fisher\">Fisher's exact test</a>."]),
                   ("Checking the data", ["<a href=\"/analyses/colstats\">Normality tests and column statistics</a> (<a href=\"/guides/normality-test-before-anova\">guide</a>) and the <a href=\"/analyses/grubbs\">Grubbs outlier test</a>."]),
                   ("Curves and responses", ["<a href=\"/analyses/doseresp\">Dose-response (4PL) and EC50</a>.", "<a href=\"/analyses/probit\">Probit LD50 / LC50</a> (<a href=\"/guides/probit-ld50\">guide</a>).",
                                             "<a href=\"/analyses/survival\">Kaplan-Meier survival and log-rank test</a> (<a href=\"/guides/kaplan-meier-survival-curve\">guide</a>)."])],
         open="oneway", analyses=["oneway", "twoway", "colstats", "doseresp", "survival"],
         qa=[("Can I use SK Stat for published work?", "It is provided as is as a personal project. Results are checked against R and published examples, but verify them independently before publishing."),
             ("Does it do repeated-measures ANOVA?", "No. Use other software for repeated-measures or mixed-model designs.")]),

    dict(slug="research-graphs", title="Free Research Graphs Online: Bars, Box Plots, Curves",
         desc="Make research graphs free: bar charts with data points, grouped bars, box plots, dose-response, Kaplan-Meier, power curves and 3D surfaces, exported as SVG or PNG.",
         h1="SK Stat for research graphs",
         intro="SK Stat draws the graphs that go with its analyses: bars with individual data points, grouped bars for two-way designs, box plots, dose-response "
               "and power curves, Kaplan-Meier step curves, field maps and 3D response surfaces and PCA plots. Download them as SVG or PNG, or copy tables into Word. "
               "It is not a general charting tool.",
         sections=[("Graphs by analysis", ["Bars with data points (mean ± SD, SEM or 95% CI): <a href=\"/analyses/oneway\">one-way ANOVA</a>, <a href=\"/analyses/colstats\">column statistics</a>, <a href=\"/analyses/multichar\">many characters</a>.",
                                           "Grouped bars: <a href=\"/analyses/twoway\">two-way ANOVA</a>. Box plots: <a href=\"/analyses/colstats\">column statistics</a>.",
                                           "Curves: <a href=\"/analyses/doseresp\">dose-response</a> and the <a href=\"/analyses/power\">power curve</a>; step curves: <a href=\"/analyses/survival\">Kaplan-Meier</a>.",
                                           "3D: <a href=\"/analyses/rsm\">response surface</a> and <a href=\"/analyses/pca\">PCA scores</a>; <a href=\"/analyses/layout\">field maps</a>."]),
                   ("Getting the graph out", ["Use the download buttons under each graph for SVG (vector, editable in Inkscape or Illustrator) or PNG.", "Export the whole result, tables and graphs, to Excel."])],
         open="oneway", analyses=["oneway", "twoway", "doseresp", "survival", "rsm"],
         qa=[("Can I change colours and fonts?", "Graph styling is limited. SVG export lets you restyle a graph in a vector editor if you need to match a journal's style."),
             ("Which graph formats are available?", "SVG and PNG for graphs; Excel, CSV and PDF for results.")]),
]
