"""Text behind the ⓘ button of every input field: what the field means and what to type in it."""
from __future__ import annotations

HEADINGS_OK = ("A heading row and a label column (treatment names) may be pasted with the numbers; they are "
               "used as names.")

# by field name, for every analysis that uses the name
FIELD_INFO = {
    "method": "How treatment means are compared after the ANOVA. LSD / C.D. (critical difference) is the usual "
              "choice in thesis tables; DMRT (Duncan) and Tukey HSD are stricter. Means sharing a letter do not "
              "differ significantly. When the F test of an effect is not significant, its C.D. is shown as NS and its "
              "means are not separated.",
    "posthoc": "Test used to compare every pair of groups after the ANOVA. Tukey compares all pairs; Dunnett "
               "compares each group with one control; Šidák, Bonferroni and Holm adjust for many comparisons; "
               "Fisher's LSD does not adjust.",
    "err": "What the error bars on the graph show: SD (spread of the values), SEM (precision of the mean) or the "
           "95% confidence interval of the mean.",
    "design": "The layout of the experiment in the field. CRD: treatments allotted completely at random. RBD: "
              "the field is divided into blocks (replications) and every treatment appears once in each block.",
    "alpha": "The significance level of the test: 0.05 (5%) is usual; 0.01 (1%) is stricter.",
    "seed": "Any whole number. The same seed gives the same randomization again, so a layout can be reproduced; "
            "leave blank for a new one each time.",
    "layout": "How the data are arranged. 'Identify automatically' works for most sheets; choose a layout only if "
              "the automatic choice is wrong.",
    "chars": "Names of the characters (traits, e.g. Yield, Plant height), separated by commas. Leave blank to take "
             "them from the heading row.",
    "factors": "Names of the factors, separated by commas, e.g. Nitrogen, Variety. Leave blank to take them from "
               "the sheet's headings.",
    "level_names": "Optional names of the levels of each factor: commas between levels, a semicolon between "
                   "factors, e.g. N0, N60, N120; V1, V2.",
    "reps": "Number of replications (repeated plots) of each treatment.",
    "levels": "Number of levels of each factor, separated by commas, in the order the factors change in the "
              "data (first factor changing slowest), e.g. 3, 4.",
    "a": "Number of levels of the main-plot factor (factor A).",
    "b": "Number of levels of the sub-plot factor (factor B).",
    "c": "Number of levels of the sub-sub-plot factor (factor C).",
    "trt": "The treatment letter of every plot, in the same row-and-column positions as the values above, e.g. "
           "A B C D / B C D A …",
    "mu": "The value the sample mean is tested against (the hypothesised population mean).",
    "yates": "Yates' continuity correction makes the chi-square test of a 2 × 2 table more conservative. Usual "
             "for small counts.",
    "ratio": "The expected ratio of the classes, separated by colons, e.g. 9:3:3:1 or 3:1.",
    "kind": "Square root: for counts (insects, weeds). Log: for values spread over a wide range. Arcsine: for "
            "percentages (germination %, disease %).",
    "intensity": "Selection intensity (k) used for the expected genetic advance: 2.06 at 5%, 1.76 at 10% and "
                 "2.67 at 1% selection.",
    "dependent": "The character the path analysis explains (usually yield), written exactly as in the sheet's "
                 "heading row. Leave blank to use the last character column.",
    "level": "Genotypic uses genotypic correlations (heritable part); phenotypic uses the observed correlations.",
    "parents": "Optional: the parents' values (lines first, then testers), one row per parent and one column per "
               "replication, to estimate heterosis and the parents vs crosses contrast.",
    "l": "Number of lines (female parents).",
    "p": "Number of parents in the diallel.",
    "mse": "For a table of means only: the pooled error mean square from the individual ANOVAs, on a per-plot "
           "basis.",
    "genotypes": "Optional genotype names, separated by commas, in the order of the rows.",
    "spread": "What the second column holds: the variance of single plants, the variance of the mean, or the "
              "standard error of the mean.",
    "scores": "Also list each observation's score on the principal components.",
    "control": "Optional control (untreated) group: number exposed and number responding, e.g. 50, 2. Used for "
               "Abbott's correction of natural mortality.",
    "scale": "Log dose is usual for probit analysis (LD50 / LC50). Use linear when the doses are already on a "
             "log scale or are evenly spaced.",
    "rows": "Names of the levels of the row factor, separated by commas.",
    "cols": "Names of the levels of the column factor, separated by commas.",
    "compare": "Which simple effects to compare: the column-factor levels within each row, or the row-factor "
               "levels within each column.",
    "xlog": "Whether the X column holds concentrations (they are log-transformed) or values already on a log "
            "scale.",
    "response": "Name of the response (e.g. Yield), used on the graphs.",
    "price": "Optional price per unit of the response, to find the most profitable doses.",
    "costs": "Optional cost per unit of factor 1 and of factor 2, separated by a comma.",
    "sub": "Factor B (sub-plot) treatments, separated by commas — for split plot and factorial layouts.",
    "serp": "How the plots of a CRD are numbered on the map: serpentine (back and forth) or row by row.",
    "mean": "The mean you expect for the character (e.g. from earlier trials).",
    "cv": "The coefficient of variation (%) you expect for the character in this kind of trial.",
    "diff": "The smallest difference between treatments worth detecting, as a percentage of the mean.",
    "scenario": "Extremes: one treatment high and one low, the rest at the mean. One: a single treatment differs.",
    "rmax": "The largest number of replications to try.",
    "sims": "Number of simulated trials at each number of replications. More gives a steadier estimate but "
            "takes longer.",
}

# where a field means something particular in one analysis
MODULE_FIELD_INFO = {
    ("convert", "data"): "Paste or upload the data in any layout: one row per plot, a Prism grouped table or characters side by side. Headings are allowed.",
    ("convert", "layout"): "How your data are arranged. 'Identify automatically' recognises one row per plot; for "
                           "the other layouts choose them here and fill in the boxes they need.",
    ("convert", "reps"): "Prism grouped table: replicates per cell (side-by-side columns per column-factor level). "
                         "Characters side by side: replications per character (rows are one treatment factor; combine factors into one label first).",
    ("multichar", "t"): "Number of treatments (or treatment combinations). Leave blank to count them from a sheet "
                        "with one row per plot and a Replication column.",
    ("multichar", "r"): "Number of replications. Leave blank to count them from the sheet's Replication column.",
    ("multichar", "k"): "Number of characters (traits) analysed together. Leave blank to count the character "
                        "columns of the sheet.",
    ("multichar", "names"): "Optional treatment names, separated by commas. Leave blank to take them from the "
                            "treatment column.",
    ("multichar", "pairwise"): "Also show a t-test for every pair of treatments, using the pooled error, with Holm-adjusted "
                               "p values that allow for the number of comparisons.",
    ("factorial", "names"): "Names of the factors in the order they change in the data, e.g. Nitrogen, Variety. "
                            "Taken from the headings when one row per plot is pasted.",
    ("factorial", "design"): "CRD: combinations allotted at random. RBD: the replications are blocks, each "
                             "holding every combination once.",
    ("split", "names"): "Names of the main-plot and sub-plot factors, e.g. Irrigation, Nitrogen.",
    ("strip", "names"): "Names of the horizontal-strip and vertical-strip factors.",
    ("strip", "a"): "Number of levels of the horizontal-strip factor (A).",
    ("strip", "b"): "Number of levels of the vertical-strip factor (B).",
    ("splitsplit", "names"): "Names of the main, sub and sub-sub plot factors.",
    ("splitsplit", "simple"): "Compares the levels of one factor separately inside each level (or combination) of "
                              "the others, using the error terms of the split-split plot design. With Tukey's HSD "
                              "the degrees of freedom are Satterthwaite-approximated when two or more errors are "
                              "combined.",
    ("twoway", "reps"): "How many replicate columns sit side by side under each level of the column factor.",
    ("twoway", "factors"): "Names of the row factor and the column factor, e.g. Supplement, Dose.",
    ("dunnett", "control"): "The name of the control (check) treatment, exactly as in the data. In a factorial give the "
                            "combination, e.g. N0 V1; each factor is then also compared with the level it has there.",
    ("dunnett", "design"): "The design of the trial. It decides the error mean square and degrees of freedom of the test. In a "
                           "factorial the first factor changes slowest in the rows.",
    ("dunnett", "levels"): "Used only for a factorial: the number of levels of each factor, first factor changing slowest, e.g. "
                           "2, 3. Not needed for a sheet with one row per plot and a column for each factor.",
    ("dunnett", "trt"): "Used only for a Latin square: the treatment of every plot, in the same row and column positions as "
                        "the values.",
    ("contrasts", "contrasts"): "One contrast per line: a name, a colon and one coefficient per treatment in the order of the "
                                "rows. The coefficients must add up to 0; use 0 for a treatment left out. Fractions such as 1/3 "
                                "are allowed. For a Latin square the order is that of the first "
                                "row of the treatment grid. The result writes every contrast out with the treatment names.",
    ("contrasts", "design"): "The design of the trial: CRD, RBD or Latin square. For a factorial paste the combinations as rows "
                             "and choose RBD or CRD.",
    ("contrasts", "trt"): "Used only for a Latin square: the treatment of every plot, in the same row and column positions as "
                          "the values.",
    ("trend", "doses"): "The dose of each row, separated by commas, e.g. 0, 40, 80, 160. Leave blank when the first column of "
                        "the data holds the doses. The spacing may be unequal.",
    ("oneway", "control"): "For Dunnett's test: the column number of the control group (1 = first column).",
    ("lxt", "t"): "Number of testers (male parents).",
    ("power", "t"): "Number of treatments in the planned trial.",
    ("power", "design"): "The design of the planned trial: CRD or RBD.",
    ("layout", "design"): "The design to randomize: CRD, RBD, Latin square, split plot, factorial or alpha lattice.",
    ("layout", "names"): "Treatment names (or main-plot treatments for a split plot), separated by commas.",
    ("layout", "reps"): "Number of replications (blocks) in the field.",
    ("layout", "k"): "For an alpha lattice only: plots in each small block. It must divide the number of treatments, e.g. 4 "
                     "for 24 treatments.",
    ("ammi", "names"): "Genotype names, separated by commas, in the order of the rows.",
    ("gge", "names"): "Genotype names, separated by commas, in the order of the rows.",
    ("stability", "reps"): "For a table of means only: the number of replications in each environment.",
    ("stability", "names"): "Genotype names, separated by commas, in the order of the rows.",
    ("diallel", "method"): "Griffing's method: 1 = parents, F1s and reciprocals; 2 = parents and F1s; 3 = F1s and "
                           "reciprocals; 4 = F1s only.",
    ("diallel", "names"): "Optional parent names, separated by commas, in the order of the parent numbers.",
    ("rsm", "names"): "Names of the two factors, e.g. Nitrogen, Phosphorus.",
}

# per drop-down choice: (one-line explanation, optional small example of the data)
OPTION_INFO = {
    "layout": {
        "auto": ("SK Stat works out the layout from the headings and the numbers you entered. Best for most sheets.",
                 None),
        "long": ("Each row is one plot, with a treatment and a replication column. Rows may be in any order.",
                 "Treatment  Rep  Yield\nT1         R1   21\nT1         R2   23\nT2         R1   25"),
        "long_rep": ("Each row is one plot, but with no label columns: all treatments of replication 1, then of "
                     "replication 2 …", "21   (T1 R1)\n25   (T2 R1)\n23   (T1 R2)"),
        "wide": ("Each row is a treatment; each character's replications sit side by side, then the next "
                 "character's.", "Trt  Y-R1 Y-R2  H-R1 H-R2\nT1   21   23    85   88"),
        "wide_rep": ("Each row is a treatment; replication 1 of every character, then replication 2 …",
                     "Trt  R1-Y R1-H  R2-Y R2-H\nT1   21   85    23   88"),
        "stacked": ("One treatments × replications block per character, one under the other, blocks separated "
                    "by an empty row.", "Yield:  T1  21 23\n        T2  25 24\n(empty row)\nHeight: T1  85 88"),
        "plots": ("Each row is one plot: factor columns, a Replication column, then the characters. Labels "
                  "written only on the first row of a group are fine.",
                  "Variety  Rep  Yield\nV1       1    20\n         2    22"),
        "grouped": ("GraphPad Prism's grouped table: rows are levels of the first factor; each level of the second "
                    "factor has its replicates side by side. Give the replicates per cell.",
                    "      0.5 mg      1 mg\nOJ    15 21 17    20 25 26\nVC     4 11  7    16 17 15"),
        "side": ("One row per treatment; each character's replications side by side. Give the replications. Rows are "
                 "taken as one treatment factor: combine several factors into one label first (e.g. N0V1).",
                 "Trt  Y1 Y2 Y3  H1 H2 H3\nA    1  2  3   10 11 12"),
    },
    "method": {
        "lsd": ("Least significant difference (critical difference, C.D.) — the usual choice in thesis tables.", None),
        "dmrt": ("Duncan's multiple range test: compares ranked means step by step; gives letter groups.", None),
        "tukey": ("Tukey's honestly significant difference: stricter, controls errors over all pairs.", None),
        "none": ("Only the ANOVA and means; no comparison of means.", None),
        "1": ("Parents, F1s and reciprocal crosses (p² entries).", None),
        "2": ("Parents and F1s, no reciprocals (p(p+1)/2 entries). The most common choice.", None),
        "3": ("F1s and reciprocals, no parents (p(p−1) entries).", None),
        "4": ("F1s only, no parents or reciprocals (p(p−1)/2 entries).", None),
    },
    "posthoc": {
        "tukey": ("Compares every pair of groups; the standard choice.", None),
        "dunnett": ("Compares each group with one control group only (set the control column).", None),
        "sidak": ("Compares the chosen pairs, adjusting for the number of comparisons; a little more powerful "
                  "than Bonferroni.", None),
        "bonferroni": ("Simple, strict adjustment: each test at α ÷ number of comparisons.", None),
        "holm": ("Step-down Šidák adjustment: as safe as Bonferroni but finds more differences.", None),
        "fisher": ("Fisher's LSD: no adjustment for multiple comparisons; use only with few planned comparisons.",
                   None),
        "none": ("Only the ANOVA; no pairwise comparisons.", None),
    },
    "err": {
        "sd": ("Standard deviation: how spread out the individual values are.", None),
        "sem": ("Standard error of the mean: how precisely each mean is estimated.", None),
        "ci": ("95% confidence interval of the mean: the range likely to contain the true mean.", None),
    },
    "design": {
        "crd": ("Completely randomized: treatments allotted to plots at random, no blocks. For uniform lab, pot "
                "or greenhouse trials.", None),
        "rbd": ("Randomized block: the field is split into blocks (replications), each holding every treatment "
                "once. The usual field design.", None),
        "lsd": ("Latin square: rows and columns both form blocks; each treatment once in every row and column.",
                None),
        "split": ("Split plot: main-plot treatments on large plots, sub-plot treatments within them.", None),
        "factorial": ("Factorial in RBD: every combination of two factors in each block.", None),
        "factcrd": ("Factorial in CRD: every combination of the factors, plots allotted at random without blocks.", None),
        "alpha": ("Alpha lattice: each replication is split into small blocks, for trials with many entries. The number of "
                  "treatments must be a multiple of the block size.", None),
    },
    "compare": {
        "cols_in_rows": ("Within each row-factor level, compare the column-factor levels.", None),
        "rows_in_cols": ("Within each column-factor level, compare the row-factor levels.", None),
    },
    "kind": {
        "sqrt": ("Square root √(x + 0.5): for counts such as insects or weeds.", None),
        "log": ("Logarithm log(x + 1): for values spread over a wide range.", None),
        "arcsine": ("Angular arcsin √(p/100): for percentages such as germination or disease %.", None),
    },
    "spread": {
        "var": ("The variance of single plants in that generation.", None),
        "vmean": ("The variance of the generation mean.", None),
        "se": ("The standard error of the generation mean.", None),
    },
    "scale": {
        "log": ("Log10 of the dose — the usual scale for LD50 / LC50.", None),
        "linear": ("Doses as entered — when they are already on a log scale or evenly spaced.", None),
    },
    "xlog": {
        "0": ("The X column holds concentrations; they are log-transformed for the fit.", None),
        "1": ("The X column already holds log10 concentrations.", None),
    },
    "level": {
        "g": ("Genotypic correlations: the heritable association between characters.", None),
        "p": ("Phenotypic correlations: the association observed in the field.", None),
    },
    "intensity": {
        "5": ("Selecting the best 5% (k = 2.06) — the usual figure.", None),
        "10": ("Selecting the best 10% (k = 1.76).", None),
        "1": ("Selecting the best 1% (k = 2.67).", None),
    },
    "alpha": {
        "0.05": ("5% level — the usual choice.", None),
        "0.01": ("1% level — stricter; fewer false positives.", None),
    },
    "scenario": {
        "extremes": ("One treatment higher and one lower by the difference, the rest at the mean.", None),
        "one": ("A single treatment differs from all the others.", None),
    },
    "simple": {
        "bac": ("Compares the sub plot factor (B) within each combination of the main plot (A) and sub-sub plot (C) "
                "factors, using Errors (b) and (c).", None),
        "all": ("Every simple effect: A within B × C, A within B, A within C, B within C, B within A, C within A "
                "and C within B.", None),
        "none": ("No simple-effect comparisons; only the main effects and C within A × B.", None),
    },
    "yates": {"1": ("Corrected chi-square for a 2 × 2 table; safer with small counts.", None),
              "0": ("Uncorrected chi-square.", None)},
    "pairwise": {"1": ("A t-test for every pair of treatments using the pooled error.", None),
                 "0": ("Leave the pairwise t-tests out.", None)},
    "scores": {"0": ("Only loadings and explained variance.", None),
               "1": ("Also each observation's score on every component.", None)},
    "serp": {"1": ("Numbering goes back and forth row by row, as plots are walked in the field.", None),
             "0": ("Every row numbered left to right.", None)},
}


def options_for(fd: dict) -> dict:
    """{value: {"desc": ..., "example": ...}} for a drop-down."""
    info = OPTION_INFO.get(fd["name"], {})
    return {v: {"desc": info[v][0], "example": info[v][1]} for v, _ in fd["options"] if v in info}


NAMES_INFO = {
    "header": "Names of the columns (groups or variables), separated by commas. Leave as is to take them from the "
              "heading row of the data.",
    "labels": "Names of the rows (treatments or genotypes), separated by commas. Leave as is to take them from the "
              "label column of the data.",
    None: "Names, separated by commas, in the order of the data.",
}


def info_for(m: dict, fd: dict, names_from: str | None) -> str:
    key = (m["id"], fd["name"])
    if key in MODULE_FIELD_INFO:
        return MODULE_FIELD_INFO[key]
    if fd["name"] == "data" or fd["type"] == "textarea":
        if "label" in fd["label"].lower() and "number" not in fd["label"].lower():
            return FIELD_INFO["trt"]
        base = m.get("help") or m.get("desc", "")
        return base if m.get("raw") else f"{base} {HEADINGS_OK}"
    if fd["name"] == "names":
        if m["id"] in ("genparam", "gcorr", "path", "d2"):
            return ("Names of the characters, one per block of data, separated by commas"
                    + (" — the dependent character (e.g. yield) last." if m["id"] == "path" else "."))
        return NAMES_INFO.get(names_from, NAMES_INFO[None])
    return FIELD_INFO.get(fd["name"], "")
