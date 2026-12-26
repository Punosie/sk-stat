"""Glossary of the terms used in SK Stat results: (id, term, definition in HTML, related analysis ids)."""
from __future__ import annotations

GLOSSARY: list[tuple[str, str, str, list[str]]] = [
    ("anova", "ANOVA (analysis of variance)",
     "Splits the total variation of a data set into parts due to treatments, blocks and other sources, and error. Each source "
     "has a sum of squares (SS), degrees of freedom (df) and mean square MS = SS/df; a source is tested by F = MS<sub>source</sub> / "
     "MS<sub>error</sub> (or the error that matches it in split-plot designs).", ["crd", "rbd", "oneway"]),
    ("ems", "Error mean square (EMS)",
     "The residual variance of an experiment: EMS = SS<sub>error</sub> / df<sub>error</sub>. It is the basis of SE(m), SE(d), "
     "C.D. and C.V.", ["rbd", "crd"]),
    ("sem", "SE(m), standard error of the mean",
     "The standard error of one treatment mean: SE(m) = √(EMS / r), with r the number of replications of that treatment. "
     "Printed as “SE(m) ±” under tables of means.", ["rbd", "crd", "factorial"]),
    ("sed", "SE(d), standard error of the difference",
     "The standard error of the difference between two treatment means: SE(d) = √(2·EMS / r) for equal replication, "
     "or √(EMS·(1/r<sub>i</sub> + 1/r<sub>j</sub>)) when the two treatments have r<sub>i</sub> and r<sub>j</sub> replications. "
     "SE(d) = √2 × SE(m) for equal replication.", ["rbd", "crd"]),
    ("cd", "C.D., critical difference",
     "The smallest difference between two treatment means that is significant at a chosen level: C.D. = t<sub>α, error df</sub> × SE(d), "
     "with the two-tailed t. Printed at 5% and 1%. It is the same quantity as the LSD.", ["rbd", "crd", "split"]),
    ("cv", "C.V., coefficient of variation",
     "A measure of experimental precision: C.V. (%) = √EMS / grand mean × 100. Split-plot designs give one per error term, "
     "C.V.(a), C.V.(b), C.V.(c).", ["rbd", "split", "splitsplit"]),
    ("lsd", "LSD, least significant difference",
     "Pairwise comparison of means with the critical difference C.D. = t × SE(d). It does not adjust for the number of "
     "comparisons, so it is usually used when the overall F test is significant (Fisher's protected LSD).",
     ["rbd", "crd", "oneway"]),
    ("dmrt", "DMRT, Duncan's multiple range test",
     "Compares ordered means using critical ranges that grow with the number p of steps between the two means: "
     "R<sub>p</sub> = q<sub>p</sub> × SE(m), where q<sub>p</sub> is the studentized range at protection level (1 − α)<sup>p − 1</sup> "
     "with p means and the error df (Duncan, 1955). It is less conservative than Tukey's test. With unequal replication SK Stat uses "
     "Kramer's (1956) extension.", ["rbd", "crd"]),
    ("tukey", "Tukey HSD (honestly significant difference)",
     "Compares all pairs of means with one critical difference that controls the error rate over the whole family: "
     "HSD = q<sub>α; k, error df</sub> × √(EMS / r), q being the studentized range. For unequal replication the Tukey-Kramer form "
     "uses √(EMS/2 · (1/r<sub>i</sub> + 1/r<sub>j</sub>)).", ["oneway", "crd", "rbd"]),
    ("dunnett", "Dunnett's test",
     "Compares every treatment with one control only, with an adjustment for the number of comparisons. More powerful than "
     "Tukey when only comparisons with the control matter.", ["dunnett", "oneway"]),
    ("contrast", "Contrast (planned comparison)",
     "A comparison of treatment means Σc<sub>i</sub>·mean<sub>i</sub> whose coefficients add up to 0, such as 3, −1, −1, −1 for a control "
     "against three treatments. It has 1 df and SS = (Σc<sub>i</sub>·mean<sub>i</sub>)² / Σ(c<sub>i</sub>²/r<sub>i</sub>). Two contrasts are orthogonal "
     "when Σc<sub>i</sub>d<sub>i</sub>/r<sub>i</sub> = 0; the SS of t − 1 orthogonal contrasts add up to the treatment SS.", ["contrasts"]),
    ("orthogonal-polynomial", "Orthogonal polynomials (trend)",
     "Contrasts that split the sum of squares of quantitative levels, such as fertiliser doses, into linear, quadratic and cubic "
     "trends that are independent of each other. What is left over is the lack of fit.", ["trend"]),
    ("ancova", "ANCOVA (analysis of covariance)",
     "ANOVA combined with regression on a covariate X measured on every plot. Treatment means are compared after adjustment to the same X: "
     "adjusted mean = mean Y − b(mean X − overall mean X), assuming that all treatments share the slope b.", ["ancova"]),
    ("sphericity", "Sphericity (Mauchly's test)",
     "The assumption in repeated measures ANOVA that the differences between every pair of times have the same variance. Mauchly's W tests "
     "it. When it fails, the df are multiplied by the Greenhouse-Geisser or Huynh-Feldt epsilon, which makes the p values larger.", ["repeated"]),
    ("weighted-t", "Weighted t (Cochran and Cox)",
     "In split-plot designs the difference of two means that involves two error terms has no single t value. The C.D. then uses "
     "a weighted t: t<sub>w</sub> = (w<sub>a</sub>E<sub>a</sub>t<sub>a</sub> + w<sub>b</sub>E<sub>b</sub>t<sub>b</sub>) / "
     "(w<sub>a</sub>E<sub>a</sub> + w<sub>b</sub>E<sub>b</sub>), with t<sub>a</sub>, t<sub>b</sub> taken at the df of each error "
     "term. SK Stat marks these rows “weighted t”.", ["split", "strip", "splitsplit"]),
    ("satterthwaite", "Satterthwaite degrees of freedom",
     "An approximation for the df of a combination of mean squares, df ≈ (Σ a<sub>i</sub>MS<sub>i</sub>)² / Σ[(a<sub>i</sub>MS<sub>i</sub>)² / df<sub>i</sub>]. "
     "Mixed-model software uses it for comparisons whose standard error combines several error terms. In SK Stat, Tukey's HSD "
     "simple effects of the split-split plot (sub plot within each main × sub-sub plot) use Satterthwaite df, for example "
     "ν = [(c − 1)E<sub>c</sub> + E<sub>b</sub>]² / {[(c − 1)E<sub>c</sub>]²/f<sub>c</sub> + E<sub>b</sub>²/f<sub>b</sub>}; the LSD (C.D.) "
     "rows of split, strip and split-split plots use the Cochran-Cox weighted t instead.", ["splitsplit", "split"]),
    ("replication", "Replication",
     "Repeating each treatment on more than one experimental unit. It gives an estimate of error and increases the precision "
     "of treatment means (SE(m) falls as 1/√r).", ["power"]),
    ("block", "Block (replication in RBD)",
     "A group of experimental units that are alike, each receiving every treatment once, so that differences among blocks "
     "(such as soil fertility gradients) are removed from the error.", ["rbd"]),
    ("main-plot", "Main plot, sub plot and sub-sub plot",
     "In split-plot designs the levels of one factor are applied to large main plots and the levels of other factors to sub plots "
     "inside them (and sub-sub plots inside those). Each level of the hierarchy has its own error: E<sub>a</sub>, E<sub>b</sub>, E<sub>c</sub>.",
     ["split", "splitsplit", "strip"]),
    ("interaction", "Interaction",
     "The effect of one factor changes with the level of another factor. When an interaction is significant, compare the levels of one "
     "factor within each level of the other rather than the overall main-effect means.", ["factorial", "twoway", "split"]),
    ("type3", "Type III sum of squares",
     "Each effect is tested after adjusting for all other effects, including interactions. For balanced data it equals Type I and II; "
     "for unbalanced data it is the usual choice in two-way ANOVA.", ["twoway"]),
    ("p-value", "p value",
     "The probability, if there were no real effect, of a result at least as extreme as the one observed. A small p (below the chosen "
     "level, often 0.05) is evidence against “no effect”; it is not the probability that the hypothesis is true.", ["oneway"]),
    ("power", "Statistical power",
     "The probability that a test detects an effect of a given size when it really exists (1 − β). Planning aims for 80% or more. It "
     "increases with more replications, a larger difference and a smaller C.V.", ["power"]),
    ("heritability", "Heritability (broad sense and narrow sense)",
     "Broad-sense heritability h²(bs) = σ²<sub>g</sub> / σ²<sub>p</sub>, the share of phenotypic variance that is genotypic. "
     "Narrow-sense heritability h²(ns) = σ²<sub>A</sub> / σ²<sub>p</sub> uses only the additive genetic variance. SK Stat reports "
     "broad-sense heritability from replicated trials.", ["genparam"]),
    ("gcv-pcv", "GCV and PCV",
     "Genotypic and phenotypic coefficients of variation: GCV = √σ²<sub>g</sub> / mean × 100 and PCV = √σ²<sub>p</sub> / mean × 100, "
     "where σ²<sub>g</sub> = (M<sub>g</sub> − M<sub>e</sub>)/r and σ²<sub>p</sub> = σ²<sub>g</sub> + σ²<sub>e</sub>.", ["genparam"]),
    ("genetic-advance", "Genetic advance (GA, GAM)",
     "The expected improvement of the mean of the next generation by selecting the best plants: GA = k · √σ²<sub>p</sub> · h², with k = 2.06 "
     "for the best 5%. GAM = GA / mean × 100 expresses it as a percentage of the mean.", ["genparam"]),
    ("gca-sca", "GCA and SCA (combining ability)",
     "General combining ability is the average performance of a parent in all its crosses, as a deviation from the mean of crosses; "
     "specific combining ability is the deviation of a particular cross from what the GCA of its parents predicts.",
     ["lxt", "diallel"]),
    ("genotypic-correlation", "Genotypic and phenotypic correlation",
     "Phenotypic correlation r<sub>p</sub> uses the observed (genetic + environmental) covariance of two characters; genotypic correlation "
     "r<sub>g</sub> uses only the genotypic covariance, Cov<sub>g</sub> = (MP<sub>genotypes</sub> − MP<sub>error</sub>)/r.", ["gcorr", "path"]),
    ("path", "Path coefficient analysis",
     "Splits the correlation of a character with yield into a direct effect and indirect effects through other characters, using "
     "standardised partial regression coefficients (Wright; Dewey and Lu, 1959).", ["path"]),
    ("stability", "Stability parameters (Eberhart and Russell)",
     "For each genotype the regression coefficient b<sub>i</sub> of its mean on the environmental index and the deviation from regression "
     "S²d<sub>i</sub>. A desirable stable genotype has a high mean, b<sub>i</sub> near 1 and S²d<sub>i</sub> near 0 (Eberhart and Russell, 1966).", ["stability"]),
    ("alpha-lattice", "Alpha lattice (incomplete blocks)",
     "A design for many entries in which each replication holds every genotype once and is split into small blocks. Means are adjusted "
     "for the blocks a genotype fell in; the gain over an RBD is given as relative efficiency (Patterson and Williams, 1976).", ["lattice", "layout"]),
    ("ammi", "AMMI, IPCA and ASV",
     "AMMI splits the genotype × environment interaction into interaction principal components (IPCA). The AMMI stability value, ASV = "
     "√[(SS<sub>IPCA1</sub>/SS<sub>IPCA2</sub> × IPCA1)² + IPCA2²], is small for a stable genotype (Purchase, 1997).", ["ammi"]),
    ("gge", "GGE biplot (which won where)",
     "A plot of the genotype effect plus the genotype × environment interaction. The genotype at a corner of the polygon is the predicted "
     "winner in the environments that lie in its sector.", ["gge"]),
    ("d2", "Mahalanobis D²",
     "A measure of genetic divergence between genotypes that accounts for the correlation of characters; D² clusters (Tocher's method) "
     "group genotypes with small mutual distances.", ["d2"]),
    ("u-statistic", "U statistic and rank sum",
     "In the Mann-Whitney test, U<sub>1</sub> = R<sub>1</sub> − n<sub>1</sub>(n<sub>1</sub>+1)/2 counts how often a value of group 1 exceeds a value "
     "of group 2 (ties count one half); R<sub>1</sub> is the sum of the ranks of group 1 in the pooled data.", ["mannwhitney"]),
    ("arcsine", "Arcsine (angular) transformation",
     "Y = sin<sup>−1</sup>√(p/100), in degrees, applied to percentages from counts before ANOVA to stabilise their variance.", ["transform"]),
    ("ld50", "LD50 and LC50",
     "The dose (LD50) or concentration (LC50) expected to kill 50% of a test population, estimated by probit analysis. LD90 is the "
     "dose for 90%.", ["probit"]),
    ("fiducial", "Fiducial limits",
     "Finney's confidence limits for a lethal dose found by inverting the probit line with Fieller's theorem; they are usually "
     "not symmetric about the LD50.", ["probit"]),
    ("abbott", "Abbott's correction",
     "Adjusts observed mortality P′ for mortality C in untreated controls: P = (P′ − C) / (1 − C).", ["probit"]),
    ("censoring", "Censoring",
     "A subject is censored when follow-up ends or it is lost before the event happens: we know only that it survived at least until "
     "then. Kaplan-Meier estimates use censored subjects while they are at risk.", ["survival"]),
    ("hazard-ratio", "Hazard ratio",
     "The ratio of the hazards (instantaneous event rates) of two groups, assumed constant over time. Below 1 means a lower event rate in the first group. "
     "SK Stat estimates it from the log-rank observed and expected events, (O<sub>1</sub>/E<sub>1</sub>)/(O<sub>2</sub>/E<sub>2</sub>).",
     ["survival"]),
]
