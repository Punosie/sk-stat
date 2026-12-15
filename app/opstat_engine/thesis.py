"""The thesis set read from the standard data sheet (one row per plot): genetic parameters, correlations, path
analysis, D², stability and the pooled analysis over environments. The sheet is turned into exactly the inputs
the block-per-character / block-per-environment engine functions take, so the numbers are the same."""
from __future__ import annotations

import re

import numpy as np

from . import genetics, longform, multichar
from .common import Result

ENV_WORDS = {"env", "environment", "environments", "location", "locations", "loc", "site", "sites", "year", "years",
             "season", "seasons", "trial", "trials", "place", "places"}
GENO_WORDS = {"genotype", "genotypes", "variety", "varieties", "entry", "entries", "line", "lines", "hybrid",
              "hybrids", "treatment", "treatments", "cultivar", "cultivars", "strain", "accession"}
DISCLAIMER = ("Verify these results against your own calculation or a reference package before you publish them.")


def is_sheet(text: str) -> longform.Plots | None:
    """The plots of a one-row-per-plot sheet, or None for pasted blocks (which are separated by blank lines)."""
    lines = text.replace("\r", "").strip("\n").split("\n")
    if any(not l.strip() for l in lines):
        return None
    p = longform.parse(text)
    return None if p is None or p.side else p


def _complete(p: longform.Plots, what: str):
    if np.isnan(p.Y).any():
        i, j, k = map(int, np.argwhere(np.isnan(p.Y))[0])
        raise ValueError(f"{what}: no value for {p.combos[j]}, replication {p.rep_names[k]}, character "
                         f"{p.value_names[i]}; every genotype needs every replication.")


def character_blocks(p: longform.Plots, what: str = "This analysis") -> list[list[list[float]]]:
    """One genotypes x replications block per character (the sheet has a single factor)."""
    if len(p.factor_names) != 1:
        raise ValueError(f"{what} needs one factor column (Genotype / Treatment) and a Replication column, but the "
                         f"sheet has {len(p.factor_names)} factors ({', '.join(p.factor_names)}).")
    _complete(p, what)
    return [p.Y[i].tolist() for i in range(len(p.value_names))]


def _words(name: str) -> set[str]:
    return set(re.findall(r"[a-z]+", name.lower()))


def _env_axis(p: longform.Plots) -> tuple[int, str | None]:
    """(index of the environment factor, a note when it had to be guessed). Whole words of the heading only, so a
    column such as "Local check" is not mistaken for a location."""
    names = p.factor_names
    env = [a for a, nm in enumerate(names) if _words(nm) & ENV_WORDS]
    geno = [a for a, nm in enumerate(names) if _words(nm) & GENO_WORDS]
    if len(env) == 1 and env != geno:
        return env[0], None
    if len(geno) == 1 and (not env or geno != env):
        return 1 - geno[0], None
    return 1, (f"No column heading names the environment (Environment, Location, Year, Season, Site, Trial) or the "
               f"genotype (Genotype, Variety, Entry, Line, Hybrid, Treatment), so '{names[1]}' was taken as the "
               f"environment and '{names[0]}' as the genotype. Rename the headings if that is the wrong way round.")


def environment_blocks(p: longform.Plots, what: str = "This analysis"):
    """Per character: a list of genotypes x replications blocks, one per environment; plus the genotype and
    environment labels, and a note when the environment column was a guess."""
    if len(p.factor_names) != 2:
        raise ValueError(f"{what} needs two factor columns (Genotype, then Environment / Location) and a Replication "
                         f"column, but the sheet has {len(p.factor_names)} ({', '.join(p.factor_names)}).")
    _complete(p, what)
    ea, note = _env_axis(p)
    ga = 1 - ea
    shape = (len(p.levels[0]), len(p.levels[1]), len(p.rep_names))
    out = []
    for i in range(len(p.value_names)):
        Y = p.Y[i].reshape(shape)
        out.append([np.take(Y, e, axis=ea).tolist() for e in range(shape[ea])])
    return out, p.levels[ga], p.levels[ea], note


def pick_names(p: longform.Plots, typed: list[str] | None, default: str | None = None) -> list[str]:
    """Character names: typed ones when they fit and were changed from the example, else the sheet headings."""
    if typed and len(typed) == len(p.value_names) and ", ".join(typed) != default:
        return typed
    return list(p.value_names)


def combine(parts: list[Result], chars: list[str], title: str) -> Result:
    """One report from per-character results: headings are prefixed with the character."""
    res = Result(title)
    for ch, part in zip(chars, parts):
        for sec in part.sections:
            sec = dict(sec)
            if sec["type"] == "table":
                sec["heading"] = f"{ch}: {sec['heading']}"
            elif sec["type"] == "chart":
                sec["title"] = f"{ch}: {sec['title']}"
            elif sec["type"] == "note":
                sec["heading"] = f"{ch} — {sec['heading']}" if sec["heading"] else ch
            elif sec["type"] == "data":
                sec["key"] = f"{ch}:{sec['key']}"
            res.sections.append(sec)
    res.tabs = list(chars) if len(chars) > 1 else None
    return res


def _append(res: Result, sub: Result, part: str, keep_data: bool = False):
    res.note("Same calculations as the stand-alone analysis of this name.", part)
    for sec in sub.sections:
        sec = dict(sec)
        if sec["type"] == "data":
            if not keep_data:
                sec["key"] = f"{part}:{sec['key']}"
        elif sec["type"] == "table":
            sec["heading"] = f"{part} — {sec['heading']}"
        elif sec["type"] == "chart":
            sec["title"] = f"{part} — {sec['title']}"
        res.sections.append(sec)


def thesis_set(text: str, design: str = "rbd", dependent: str = "", intensity: int = 5,
               method: str = "lsd") -> Result:
    """Everything a thesis usually needs from one sheet: ANOVA of every character with a summary table, genetic
    parameters, genotypic and phenotypic correlations and path analysis (dependent = last character unless named)."""
    p = is_sheet(text)
    if p is None:
        raise ValueError("Paste the standard data sheet: one row per plot with a Genotype / Treatment column, a "
                         "Replication column and one column per character, headings included.")
    blocks = character_blocks(p, "The thesis set")
    chars = list(p.value_names)
    k = len(chars)
    res = Result(f"Thesis set — {len(p.combos)} genotypes × {len(p.rep_names)} replications, {k} character"
                 f"{'s' if k > 1 else ''}")
    res.note(f"Read as {p.describe()}. Sections: 1. ANOVA and summary of every character; 2. genetic parameters; "
             "3. genotypic and phenotypic correlations; 4. path analysis. " + DISCLAIMER, "Data")
    _append(res, multichar.multi_character(text, len(p.combos), len(p.rep_names), k, design, "auto", None, None,
                                           method, False), "1. ANOVA", keep_data=True)
    parts = [("2. Genetic parameters", lambda: genetics.genetic_parameters(blocks, chars, intensity))]
    if k >= 2:
        dep = dependent.strip()
        if dep:
            if dep not in chars:
                raise ValueError(f"The dependent character '{dep}' is not a column of the sheet "
                                 f"({', '.join(chars)}).")
        else:
            dep = chars[-1]
        order = [c for c in chars if c != dep] + [dep]
        ordered = [blocks[chars.index(c)] for c in order]
        corr = genetics.genetic_correlations(ordered, order)
        parts.append(("3. Correlations", lambda: corr))
        parts.append(("4. Path analysis (genotypic)", lambda: genetics.path_analysis(
            corr.raw("Rg"), order, f"(genotypic, dependent: {dep})")))
        parts.append(("4. Path analysis (phenotypic)", lambda: genetics.path_analysis(
            corr.raw("Rp"), order, f"(phenotypic, dependent: {dep})")))
    else:
        res.note("Correlations and path analysis need at least two characters; the sheet has one.", "Note")
    for part, fn in parts:
        try:
            _append(res, fn(), part)
        except ValueError as e:
            res.note(f"Could not be run: {e}", part)
    res.note(DISCLAIMER, "Verify before you publish")
    res.tabs = chars if k > 1 else None
    return res

