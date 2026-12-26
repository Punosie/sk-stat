"""Module registry: describes every analysis (for the UI) and maps form input to engine calls."""
from __future__ import annotations

import functools
import re

import numpy as np
from field_info import info_for, options_for
from opstat_engine import (
    ammi,
    basic,
    breeding,
    contrasts,
    convert,
    covariance,
    designs,
    genetics,
    lattice,
    longform,
    multichar,
    multivariate,
    nonparametric,
    planning,
    prism,
    probit,
    rsm,
    thesis,
)
from purposes import PURPOSE
from opstat_engine.common import parse_blocks, parse_matrix, reject_non_finite, strip_headings, to_number

METHOD_FIELD = {"name": "method", "label": "Mean comparison", "type": "select",
                "options": [["lsd", "LSD / C.D."], ["dmrt", "DMRT (Duncan)"], ["tukey", "Tukey HSD"], ["none", "None"]],
                "default": "lsd"}


def _names(s):
    if not s:
        return None
    parts = [p.strip() for p in s.replace("\t", ",").split(",") if p.strip()]
    return parts or None


def _factor_names(s, n):
    """Exactly n factor names; missing ones default to A, B, C ..."""
    given = _names(s) or []
    return tuple(given[i] if i < len(given) else chr(65 + i) for i in range(n))


def _cols(text):
    """Matrix pasted with variables in columns -> list of columns."""
    M = parse_matrix(text)
    return [list(c) for c in np.asarray(M).T]


def _ragged_cols(text):
    """Columns that may have different lengths (blank cells at the bottom)."""
    lines = [l for l in text.strip("\r\n").splitlines() if l.strip()]      # a leading blank cell stays a cell
    sep = "\t" if any("\t" in l for l in lines) else ("," if any("," in l for l in lines) else None)
    rows = [(l.split(sep) if sep else l.split()) for l in lines]
    ncol = max(len(r) for r in rows)
    cols = [[] for _ in range(ncol)]
    for i, r in enumerate(rows, 1):
        for j, c in enumerate(r):
            if c.strip():
                cols[j].append(to_number(c.strip(), i, j + 1))
    return [c for c in cols if c]


def _num(v, cast=int):
    return cast(str(v).strip())


MISSING_TOKENS = {"*", "na", "nan", "-", ".", "?"}


def _split(line):
    if "\t" in line:
        return line.split("\t")
    if "," in line:
        return line.split(",")
    return line.split()


def _missing_matrix(text):
    """Grid with missing cells marked *, NA, -, . or left blank (blank cells need tab/comma separators)."""
    rows = []
    for i, line in enumerate([l for l in text.strip("\r\n").splitlines() if l.strip()], 1):
        vals = []
        for j, c in enumerate(_split(line.rstrip("\r\n")), 1):
            c = c.strip()
            vals.append(float("nan") if c == "" or c.lower() in MISSING_TOKENS else to_number(c, i, j))
        rows.append(vals)
    if not rows:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    if len({len(r) for r in rows}) != 1:
        counts = [len(r) for r in rows]
        usual = max(set(counts), key=counts.count)
        bad = next(i for i, n in enumerate(counts, 1) if n != usual)
        raise ValueError(f"Row {bad} has {counts[bad - 1]} cells but most rows have {usual}. Every row needs the same "
                         "number of cells: mark a missing plot with * or NA instead of leaving it out.")
    return np.asarray(rows, float)


def _label_grid(text):
    return [l.split("\t") if "\t" in l else l.split() for l in text.strip().splitlines() if l.strip()]


# ---- sheets pasted in long format (one row per plot, factor / replication label columns)
def _plots(f, what, nfac=None):
    """The plots of a long-format sheet, or None when the data is a plain grid of numbers. One column of run-together
    codes (V1S1N1, V1S1N2 ...) is split into its factors, named as typed in the form."""
    p = longform.parse(f["data"])
    if p is not None and len(p.factor_names) == 1 and nfac != 1 and (nfac or what == "Factorial analysis"):
        typed = str(f.get("names") or f.get("factors") or "").strip()
        example = {str(fd.get("default", "")).strip() for i in ("factorial", "split", "strip", "splitsplit")
                   for fd in BY_ID[i]["fields"] if fd["name"] in ("names", "factors")}
        # the example's factor names belong to the example's data: the letters of the codes are used instead
        p = longform.split_codes(p, nfac, _names("" if typed in example else typed)) or p
        if len(p.factor_names) == 1 and nfac:
            raise ValueError(f"{what} needs {nfac} factors, but the sheet has one label column ({p.factor_names[0]}) and its "
                             f"labels could not be split into {nfac} factors. Write them as codes such as "
                             f"{''.join(c + '1' for c in 'VSN'[:nfac])}, {''.join(c + '1' for c in 'VSN'[:nfac - 1])}"
                             f"{'VSN'[nfac - 1]}2 … with every combination present once, or give each factor its own column.")
    if p is not None and nfac is not None and len(p.factor_names) != nfac:
        raise ValueError(f"{what} needs {nfac} factor column{'s' if nfac > 1 else ''}, but the sheet has "
                         f"{len(p.factor_names)} ({', '.join(p.factor_names)}). Put the replication column's heading "
                         "as Rep / Replication if it was taken as a factor.")
    return p


def _in_pasted_order(res):
    res.note("The label column could not be split into factors, so the rows were taken in the order pasted: the first "
             "factor must change slowest (A1B1, A1B2, …, A2B1 …). To be safe, give each factor its own column.", "Warning")
    return res


GENERATIONS = ("P1", "P2", "F1", "F2", "BC1", "BC2")
_GEN_ALIAS = {"B1": "BC1", "B2": "BC2", "BCP1": "BC1", "BCP2": "BC2"}


def _by_label(rows, labels_, order, what):
    """Rows put in `order` by their labels; rows without labels are taken as pasted."""
    if not labels_ or not any(labels_):
        return rows
    missing = [x for x in order if x not in labels_]
    if missing or len(set(labels_)) != len(labels_) or len(labels_) != len(order):
        raise ValueError(f"{what}: the row labels should be {', '.join(order[:8])}{' …' if len(order) > 8 else ''}, each once"
                         + (f"; {', '.join(missing[:5])} was not found" if missing else "")
                         + ". Correct the labels, or remove the label column and paste the rows in that order.")
    return [rows[labels_.index(x)] for x in order]


def _generations(f):
    """The six generation rows in the order of the analysis, and whether they were taken in the pasted order because
    the parents have their own names (HD1, HD2). Any other unknown label is an error."""
    M, given = parse_matrix(f["data"]), f.get("_labels", {}).get("data") or []
    labels_ = [re.sub(r"[^A-Z0-9]", "", re.sub(r"\([^)]*\)", "", x.upper())) for x in given]        # BC1 (F1 x P1)
    labels_ = [_GEN_ALIAS.get(x, x) for x in labels_]
    if len(labels_) == len(GENERATIONS) and tuple(labels_[2:]) == GENERATIONS[2:] \
            and all(x == g or x not in GENERATIONS for x, g in zip(labels_, GENERATIONS)) and labels_[:2] != ["P1", "P2"]:
        return M, True
    return _by_label(M, labels_, list(GENERATIONS), "Generation means"), False


def _gma(f):
    M, as_pasted = _generations(f)
    res = breeding.generation_mean(M, f.get("spread", "var"))
    if as_pasted:
        res.note("The parents have their own names, so the rows were taken in the order pasted: P1, P2, F1, F2, BC1 "
                 "(F1 x P1), BC2 (F1 x P2). Check that your rows are in this order.", "Warning")
    return res


def _crosses(f):
    """Line x Tester crosses: labels such as L2xT1 are put in the order the analysis needs. Other names are taken in
    the pasted order (first line with every tester, then the second line ...)."""
    M, nl, nt = parse_matrix(f["data"]), _num(f["l"]), _num(f["t"])
    codes = [re.fullmatch(r"L\D*?(\d+)\W*[x×*]?\W*T\D*?(\d+)", x.strip(), re.I) for x in f.get("_labels", {}).get("data") or []]
    if not codes or not all(codes):
        return M
    have = [f"L{int(c[1])}xT{int(c[2])}" for c in codes]
    return _by_label(M, have, [f"L{i + 1}xT{j + 1}" for i in range(nl) for j in range(nt)], "Line x Tester")


def _lxt_parents(f):
    if not str(f.get("parents", "")).strip():
        return None
    M, labels_ = parse_matrix(f["parents"]), f.get("_labels", {}).get("parents") or []
    codes = [re.fullmatch(r"(L|T)\D*?(\d+)", x.strip(), re.I) for x in labels_]
    if not codes or not all(codes):
        return M
    order = [f"L{i + 1}" for i in range(_num(f["l"]))] + [f"T{j + 1}" for j in range(_num(f["t"]))]
    return _by_label(M, [f"{c[1].upper()}{int(c[2])}" for c in codes], order, "Parents")


def _two_only(cols, res):
    """A note when a two-sample test was given more than two columns."""
    if len(cols) > 2:
        res.note(f"The data has {len(cols)} columns; only the first two were compared. To compare more groups use one-way "
                 "ANOVA or the Kruskal-Wallis / Friedman test.", "Warning")
    return res


def _one_sample(f, what, test):
    """test(values) of a single sample. '4,17' on every line is a decimal comma here: there is only one column to read."""
    text = str(f["data"])
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) > 1 and all(re.fullmatch(r"-?\d+(,\d+)?", l) for l in lines):
        comma = [l for l in lines if "," in l]
        if comma and all(re.search(r",\d{3}$", l) for l in comma):
            raise ValueError(f"'{comma[0]}' can mean {comma[0].replace(',', '')} or {comma[0].replace(',', '.')}. Write the "
                             "values without a thousands separator and with a point for decimals.")
        text = "\n".join(l.replace(",", ".") for l in lines)
    else:
        comma = []
    cols = _ragged_cols(text)
    if len(cols) > 1 and max(map(len, cols)) > 1:
        raise ValueError(f"{what} takes one sample, but the data has {len(cols)} columns. Paste one column of values.")
    res = test([v for c in cols for v in c])
    if comma:
        res.note(f"Commas were read as decimal commas ({comma[0]} = {comma[0].replace(',', '.')}), one value per row. If they "
                 "separate values, paste one value per row instead.", "Warning")
    return res


def _stability_means(f):
    """(replications, error MS) for a pasted table of means. The example's own values belong to the example's data, so
    they are not used with other data."""
    default = {fd["name"]: fd.get("default") for fd in BY_ID["stability"]["fields"]}
    stale = str(f.get("mse", "")).strip() == default["mse"] and \
        parse_blocks(f["data"]) != parse_blocks(default["data"])
    return (None, None, True) if stale else (_opt_num(f.get("reps"), int), _opt_num(f.get("mse")), False)


def _stability(f):
    blocks = parse_blocks(f["data"])
    reps, mse, stale = _stability_means(f)
    res = breeding.eberhart_russell(blocks, _names(f.get("names")), reps, mse)
    if stale and len(blocks) == 1:
        res.note("The replications and pooled error MS boxes still held the values of the example, so they were not used and "
                 "S²di is not tested. Enter the values of your own trial to test it.", "Warning")
    return res


def _read_as(res, p):
    res.sections.insert(0, {"type": "note", "heading": "Data", "text": f"Read as {p.describe()}."})
    return res


def _sheet(on_sheet, on_blocks):
    """run() for the thesis set: a one-row-per-plot sheet is turned into the blocks the engine takes; text with
    blank-line separated blocks goes the old way."""
    def run(f):
        p = thesis.is_sheet(f["data"])
        if p is None:
            return on_blocks(f)
        return _read_as(on_sheet(f, p), p)
    return run


def _char_names(f, p, example=None):
    return thesis.pick_names(p, _names(f.get("names")), example)


def _per_env(f, p, what, on_blocks):
    """Sheet with Genotype and Environment columns: the analysis of each character from its environment blocks."""
    blocks, genos, envs, env_note = thesis.environment_blocks(p, what)
    typed = _names(f.get("names"))
    names = typed if typed and len(typed) == len(genos) else genos
    parts = [on_blocks(b, names, envs) for b in blocks]
    res = parts[0] if len(parts) == 1 else thesis.combine(parts, p.value_names,
                                                          f"{parts[0].title} — {len(parts)} characters")
    if env_note:
        res.sections.insert(0, {"type": "note", "heading": "Environment column", "text": env_note})
    return res


def _path_run(f, corr, names):
    g = f.get("level", "g") == "g"
    return genetics.path_analysis(corr.raw("Rg" if g else "Rp"), names, "(genotypic)" if g else "(phenotypic)")


def _long(what, nfac, on_long, on_grid):
    """run() that takes the long-format route when the sheet has label columns; a sheet with several
    character columns is analysed character by character."""
    def run(f):
        p = _plots(f, what, nfac)
        if p is None:
            return on_grid(f)
        if len(p.value_names) == 1:
            return _read_as(on_long(f, p), p)
        parts = [on_long(f, p.single(i)) for i in range(len(p.value_names))]
        res = thesis.combine(parts, p.value_names, f"{parts[0].title} — {len(parts)} characters")
        return _read_as(res, p)
    return run


def _counts(f):
    """Treatments, replications and characters for quick paste; blank boxes are filled from a standard sheet."""
    if all(str(f.get(x, "")).strip() for x in ("t", "r", "k")):
        return _num(f["t"]), _num(f["r"]), _num(f["k"])
    p = longform.parse(f["data"])
    if p is None:
        raise ValueError("Enter the number of treatments, replications and characters (they can be left blank "
                         "only for a sheet with one row per plot and a Replication column).")
    return len(p.combos), len(p.rep_names), len(p.value_names)


def _groups(p):
    """One list of observations per treatment (combination); missing plots dropped."""
    return [[v for v in row if not np.isnan(v)] for row in p.grid(complete=False)]


def _two_way_grid(p):
    """Rows = levels of the first factor; columns = levels of the second factor x replications."""
    a, b = (len(l) for l in p.levels)
    return p.grid(complete=False).reshape(a, b * len(p.rep_names))


def _records_multi(text):
    """Augmented design: one plot per row as block, entry, then one value per character. A heading row names the
    characters. Returns the character names and, for each character, its (block, entry, value) records; a blank or
    missing value leaves that plot out of that character only."""
    out, head, ncol = [], None, None
    for i, line in enumerate([l for l in text.strip().splitlines() if l.strip()], 1):
        # a trailing tab is a blank last value, not white space: the first plot may be the one with a value missing
        cells = [c.strip() for c in _split(line.lstrip().rstrip(" \r\n"))]
        if ncol:
            while len(cells) - 2 > ncol and not cells[-1]:
                cells.pop()                     # empty columns beyond the last character
        if len(cells) < 3 or not cells[0] or not cells[1]:
            raise ValueError(f"Row {i}: each row needs block, entry name and at least one observation "
                             "(one column per character).")
        if i == 1:
            try:
                [float(c) for c in cells[2:] if c]
            except ValueError:
                head = cells[2:]            # heading row such as "Block, Entry, Yield, Height"
                while len(head) > 1 and not head[-1]:
                    head.pop()
                ncol = len(head)
                continue
        ncol = ncol or len(cells) - 2
        if len(cells) - 2 > ncol:
            raise ValueError(f"Row {i} has {len(cells) - 2} observations, but the rows above have {ncol}. Give every "
                             "row the same columns: block, entry, then one value per character.")
        vals = []
        for j, c in enumerate(cells[2:], 3):
            if c == "" or c.lower() in ("*", "na"):
                vals.append(None)
                continue
            try:
                vals.append(float(c))
            except ValueError:
                raise ValueError(f"Row {i}: '{c}' is not a number (column {j} is an observation).") from None
        out.append((cells[0], cells[1], vals + [None] * (ncol - len(vals))))
    if not out:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    while ncol > 1 and len(head or []) < ncol and all(v[ncol - 1] is None for _, _, v in out):
        ncol -= 1                               # an empty column selected with the data in Excel is not a character
    names = [h or f"Character {k}" for k, h in enumerate((head or [])[:ncol] + [""] * (ncol - len(head or [])), 1)]
    sets = [[(b, e, v[k]) for b, e, v in out if v[k] is not None] for k in range(ncol)]
    return names, sets


def _augmented(f):
    names, sets = _records_multi(f["data"])
    if len(sets) == 1:
        return designs.augmented_rbd(sets[0])
    parts = []
    for name, recs in zip(names, sets):
        try:
            parts.append(designs.augmented_rbd(recs))
        except ValueError as e:
            raise ValueError(f"{name}: {e}") from e
    res = thesis.combine(parts, names, f"{parts[0].title} — {len(parts)} characters")
    res.sections.insert(0, {"type": "note", "heading": "Data", "text": (
        f"Read as {len(parts)} characters, one value column each: {', '.join(names)}. Each character is analysed "
        "on its own, exactly as if pasted alone.")})
    return res


def _lattice(f):
    names, sets, note = lattice.read_plots(f["data"])
    method = f.get("method", "lsd")
    if len(sets) == 1:
        res = lattice.alpha_lattice(sets[0], method)
        res.sections.insert(0, {"type": "note", "heading": "Data", "text": note})
        return res
    parts = []
    for name, recs in zip(names, sets):
        try:
            parts.append(lattice.alpha_lattice(recs, method))
        except ValueError as e:
            raise ValueError(f"{name}: {e}") from e
    res = thesis.combine(parts, names, f"{parts[0].title} — {len(parts)} characters")
    res.sections.insert(0, {"type": "note", "heading": "Data", "text": (
        f"Read as {len(parts)} characters, one value column each: {', '.join(names)}. Each character is analysed "
        "on its own, exactly as if pasted alone.")})
    return res


_SUMMARY = re.compile(r"^(grand |over\s?all |general )?(means?|average|avg\.?|totals?|sum|c\.?\s?d\.?|c\.?\s?v\.?|s\.?\s?e\.?\s?(\(?[md]\)?)?\.?)"
                      r"(\s*\(?\s*(5%?|1%?|%)\s*\)?)?$", re.I)


def _check_gxe(text):
    """Grids of genotypes by replications or environments: stop when something in them would be analysed as data and is
    not: a Mean row or column, a heading of years, or a column of codes without a heading."""
    grids = [[[c.strip() for c in _split(l)] for l in b.splitlines()] for b in re.split(r"\n[ \t]*\n+", text.replace("\r", "").strip("\n"))
             if b.strip()]
    fix = ("Put the genotype names in the first column and a heading row above it (Genotype, then one name per column), and leave "
           "out means and totals.")
    firsts = []
    for grid in grids:
        bad = next((c for c in grid[0] + [r[0] for r in grid] if _SUMMARY.match(c)), None)
        if bad:
            raise ValueError(f"'{bad}' would be analysed as if it were a genotype or an environment. Remove that row or column.")
        if len(grid) < 3 or not all(longform._is_num(c) for r in grid for c in r if c.lower() not in longform.MISSING):
            continue                                             # there are names, so nothing has to be guessed
        whole = [[float(c).is_integer() if longform._is_num(c) else False for c in r] for r in grid]
        body = [float(c) for r in grid[1:] for c in r if longform._is_num(c)]
        years = [float(c) for c in grid[0] if longform._is_num(c)]
        if len(years) > 1 and all(w and 1900 <= y <= 2100 for w, y in zip(whole[0], years)) and not all(1900 <= v <= 2100 for v in body):
            raise ValueError(f"The first row looks like years, but would be analysed as a genotype. {fix}")
        cols = [[r[j] if j < len(r) else "" for r in grid] for j in range(max(map(len, grid)))]
        codes = [all(w[j] if j < len(w) else False for w in whole) for j in range(len(cols))]
        if len(grids) == 1 and any(codes[j] and len(set(c)) <= len(c) / 2 for j, c in enumerate(cols)):
            raise ValueError("One column holds codes that repeat (genotype, environment or replication numbers), but would be "
                             "analysed as measurements. Add a heading row: Genotype, Environment, Replication, then the character.")
        serial = codes[0] and len(set(cols[0])) == len(cols[0]) and (
            sorted(float(c) for c in cols[0]) == list(range(int(min(map(float, cols[0]))), int(min(map(float, cols[0]))) + len(grid)))
            or not all(codes[1:]))
        firsts.append(cols[0] if serial else None)
    if firsts and all(firsts):
        raise ValueError(f"The first column holds whole numbers that look like genotype numbers, but would be analysed as "
                         f"measurements. {fix}")


def _gge(f):
    """Environment blocks, or one table of means whose heading row names the environments."""
    blocks = parse_blocks(f["data"])
    heads = f.get("_heads", {}).get("data") if len(blocks) == 1 else None
    return ammi.gge(blocks, _names(f.get("names")), heads)


def _survival_records(text):
    """Rows: time, event (1 = event, 0 = censored), optional group. A heading row is skipped."""
    out = []
    for i, line in enumerate([l for l in text.strip().splitlines() if l.strip()], 1):
        cells = [c.strip() for c in _split(line.strip())]
        try:
            tm, ev = float(cells[0]), float(cells[1])
        except (ValueError, IndexError):
            if i == 1 and not out:
                continue            # heading such as "Time, Status, Group"
            raise ValueError(f"Row {i}: each row needs time, event (1 or 0) and optionally a group name.") from None
        if ev not in (0, 1):
            raise ValueError(f"Row {i}: event must be 1 (event) or 0 (censored), not {cells[1]}.")
        out.append((tm, int(ev), cells[2] if len(cells) > 2 and cells[2] else "All subjects"))
    if not out:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    return out


def _two_nums(s):
    """'a, b' -> (a, b), or None when blank."""
    parts = [p for p in str(s or "").replace("\t", ",").replace(";", ",").replace(" ", ",").split(",") if p]
    if not parts:
        return None
    if len(parts) != 2:
        raise ValueError("Enter two numbers separated by a comma (cost of factor 1, cost of factor 2).")
    return float(parts[0]), float(parts[1])


def _min_cols(cols, k, what):
    if len(cols) < k:
        raise ValueError(f"{what} needs at least {k} columns of data (one column per group).")
    return cols


def _opt_num(v, cast=float):
    s = str(v or "").strip()
    return cast(s) if s else None


def _control(s):
    """'exposed, responding' for the untreated control, or blank."""
    parts = [p for p in str(s or "").replace("\t", ",").replace(";", ",").replace(" ", ",").split(",") if p]
    if not parts:
        return None
    if len(parts) != 2:
        raise ValueError("Control: enter two numbers — number exposed, number responding (e.g. 50, 2).")
    return float(parts[0]), float(parts[1])


# headings of replications without a digit: I, II, III; Rep I; Block A
_REP_NAME = re.compile(r"^((r|rep|repl|replication|replicate|block|blk)[\s._-]*([ivx]+|[a-z])|[ivx]+)$", re.I)


def _number_labels(text, word=None):
    """A first column of plain numbers under its own heading ("Nitrogen", then 0, 40, 80) names the rows. It is marked as
    'Nitrogen 0', 'Nitrogen 40' ... (or with the given word), so that it is not read as a replication. Sheets with one row
    per plot are left alone; with one block per character every block is treated by itself."""
    blocks = _character_blocks(text)
    if blocks:
        out = []
        for lines in blocks:
            name = [lines[0]] if _character_name(lines) else []
            out.append("\n".join([*name, _number_labels("\n".join(lines[len(name):]), word)]))
        return "\n\n".join(out)
    try:
        if longform.parse(text) is not None:
            return text
    except ValueError:
        return text
    rows = [[c.strip() for c in _split(ln)] for ln in text.replace("\r", "").split("\n") if ln.strip()]
    head = rows[0] if rows else []
    if len(rows) > 2 and len(head) > 2 and head[0] and not _is_number(head[0]) and not longform.is_rep_heading(head[0]) \
            and not longform.REP_CODE.match(head[0]) and not all(_REP_NAME.match(c) for c in head) \
            and all(_is_number(r[0]) for r in rows[1:]):
        label = word or re.sub(r"[^A-Za-z ]", "", re.sub(r"\([^)]*\)", "", head[0])).strip() or "Dose"
        return "\n".join("\t".join(r) for r in [head] + [[f"{label} {r[0]}"] + r[1:] for r in rows[1:]])
    return text


def _name_repeated_rows(text):
    """A treatment written on two rows of a treatments x replications table is named; in a sheet with one row per plot
    names repeat by design."""
    rows = [[c.strip() for c in _split(ln)] for ln in text.replace("\r", "").split("\n") if ln.strip()]
    head = rows[0][1:]
    if any(_is_number(c) for c in head) and not head == [str(k + 1) for k in range(len(head))]:        # no heading row
        first = {r[1] for r in rows if len(r) > 1}
        if first == {str(k + 1) for k in range(len(first))}:                                          # replication numbers
            return
    elif len(head) > 1 and all(longform.REP_CODE.match(c) or c.isdigit() for c in head):
        rows = rows[1:]
    else:
        return
    if len(head) > 1 and all(c.lower() in MISSING_TOKENS or c == "" or _is_number(c) for r in rows for c in r[1:]):
        contrasts.check_names([r[0] for r in rows if r[0]])


def _is_number(c):
    try:
        float(c)
        return True
    except ValueError:
        return False


def _trial(f, p=None):
    """The design analysis behind planned comparisons, from a grid (rows = treatments) or a one-row-per-plot sheet."""
    design = f.get("design", "rbd")
    what = "The comparison of treatments"
    if p is not None and not p.side:
        _name_repeated_rows(f["data"])
    if design == "lsd":
        if p is not None and not p.side:
            raise ValueError("For a Latin square paste the values as a grid in field layout and the treatment names in the "
                             "second box.")
        return contrasts.trial("lsd", parse_matrix(f["data"]) if p is None else p.grid(what), trt=_label_grid(f.get("trt", "")))
    levels = names = level_names = None
    if design in ("factorial", "factcrd"):
        if p is not None and len(p.levels) > 1:
            levels, names, level_names = [len(x) for x in p.levels], p.factor_names, p.levels
        else:
            try:
                levels = [int(x) for x in _names(f.get("levels")) or []]
            except ValueError:
                raise ValueError("Levels of each factor must be whole numbers separated by commas, e.g. 2, 3.") from None
    if p is not None:
        data, rows = (_groups(p) if design == "crd" else p.grid(what)), p.combos
        if any(len(x) == 0 for x in data):
            keep = [i for i, x in enumerate(data) if len(x)]
            data, rows = [data[i] for i in keep], [rows[i] for i in keep]
    else:
        data, rows = parse_matrix(f["data"], allow_ragged=design == "crd"), _names(f.get("names"))
    return contrasts.trial(design, data, rows, None, levels, names, level_names)


def _trend(f, p=None):
    note = None
    if p is None and not f.get("_labels", {}).get("data") and str(f.get("doses") or "").strip():
        M = parse_matrix(f["data"], allow_ragged=f.get("design") == "crd")
        first, typed = [r[0] for r in M], contrasts.typed_doses(f["doses"])
        if min(map(len, M)) > 1 and first == typed:
            f = dict(f, data="\n".join("\t".join(map(repr, r[1:])) for r in M))
            if not _names(f.get("names")):
                f["names"] = ", ".join(f"Dose {v:g}" for v in first)
            note = ("The first column of the data is the same as the doses typed, so it was read as the dose of each row, not as "
                    "a replication.")
        elif len(M) > 2 and min(map(len, M)) > 1 and contrasts.are_codes(first):
            raise ValueError(f"The first column of the data holds only the row numbers {first[0]:g}, {first[1]:g}, {first[2]:g} ... "
                             "It would be read as a replication. Remove it, or put a heading row above the data.")
    tr = _trial(f, p)
    res = contrasts.dose_trend(tr, contrasts.doses_of(tr.names, f.get("doses")))
    if note:
        res.sections.insert(0, {"type": "note", "heading": "Data", "text": note})
    return res


SAMPLE_RBD = """25.1\t26.0\t24.8
28.4\t27.9\t29.1
22.0\t23.5\t21.8
30.2\t31.0\t29.6
26.5\t25.7\t27.2"""

SAMPLE_FACT = """20\t22\t21
24\t25\t23
27\t26\t28
22\t23\t21
29\t30\t28
33\t31\t32"""

SAMPLE_SPLIT = """42\t44\t41
48\t47\t50
51\t53\t52
40\t42\t39
50\t49\t52
56\t55\t58"""

SAMPLE_TRAITS = """89.7\t95.2\t93.5
104.3\t107.5\t106.3
99.2\t99.3\t99.7
108.9\t110.9\t109.4
89.8\t89.3\t87.9
99.8\t101.7\t101.5

9.4\t10.4\t10.1
9.8\t10.3\t11.2
12.6\t13.1\t13.0
11.3\t9.7\t10.0
9.9\t9.2\t9.1
11.8\t11.3\t12.2

28.5\t27.5\t27.8
32.6\t32.0\t32.6
34.5\t34.6\t33.9
32.0\t32.5\t31.8
25.9\t27.5\t26.2
34.2\t32.7\t34.3"""

EX_TRAITS = "Plant height, Tillers, Yield"

SAMPLE_ENV = """52.1\t50.8\t53.0
48.2\t47.5\t49.1
55.6\t56.4\t54.9
45.0\t46.2\t44.1
58.3\t57.0\t59.2

49.5\t51.0\t50.2
46.0\t45.1\t47.3
54.2\t53.0\t55.1
44.8\t43.5\t45.9
55.0\t56.2\t54.4

53.4\t54.0\t52.2
50.1\t49.0\t51.3
57.9\t56.5\t58.0
47.2\t48.0\t46.1
60.1\t59.4\t61.0"""

# Gomez & Gomez (1984) rice split-split plot, first two N levels: N (main) x management (sub) x variety (sub-sub)
SAMPLE_SPLIT_SPLIT = """3.32\t3.864\t4.507
6.101\t5.122\t4.815
5.355\t5.536\t5.244
3.766\t4.311\t4.875
5.096\t4.873\t4.166
7.442\t6.462\t5.584
4.66\t5.915\t5.4
6.573\t5.495\t4.225
7.018\t8.02\t7.642
3.188\t4.752\t4.756
5.595\t6.78\t5.39
6.706\t6.546\t7.092
3.625\t4.809\t5.295
6.357\t5.925\t5.163
8.592\t7.646\t7.212
5.232\t5.17\t6.046
7.016\t7.442\t4.478
8.48\t9.942\t8.714"""

# 6-parent half diallel (parents + F1s, 4 reps) from agridat grover.diallel
SAMPLE_DIALLEL = """1\t1\t104.86\t84.32\t76.92\t76.48
1\t2\t88.66\t105.04\t80.8\t73.54
1\t3\t109.76\t78.22\t74.52\t99.52
1\t4\t128.1\t123.84\t92.56\t115.28
1\t5\t128.36\t119.84\t103.24\t129.72
1\t6\t74.4\t70.86\t60.94\t68
2\t2\t88.02\t106.52\t89.52\t108.68
2\t3\t110.16\t116.26\t99.76\t120.12
2\t4\t101.26\t80.22\t82.84\t88.36
2\t5\t91.52\t113.96\t87.26\t106.98
2\t6\t59.06\t65.52\t81.62\t86.76
3\t3\t77.94\t71.34\t77.52\t69.48
3\t4\t114.44\t119.96\t84.76\t86.42
3\t5\t96.88\t100.86\t86.88\t92.52
3\t6\t109.86\t98.16\t93.26\t102.26
4\t4\t80.82\t106.54\t83.28\t95.92
4\t5\t86.2\t76.36\t79.06\t99.52
4\t6\t103.14\t109.66\t90.98\t119.4
5\t5\t59.96\t52.48\t52.98\t50.98
5\t6\t98.46\t73.1\t89.18\t75.86
6\t6\t96.44\t98.82\t99.14\t107.16"""


# McLeod barley (agridat mcleod.barley, first 20 plots): plants, tillers, heads, grains, weight, yield
SAMPLE_BARLEY = """86\t4.92\t4.51\t17\t42.6\t1.95
136\t3.81\t3.13\t15.7\t42.6\t2.22
155\t4.09\t2.77\t15\t43.2\t2.41
195\t3.61\t2.29\t14.8\t39.7\t2.49
255\t3.01\t1.73\t14.4\t40.2\t2.68
104\t5.06\t4.8\t19.7\t47\t3.75
147\t3.97\t3.69\t18.9\t47.1\t4.06
201\t3.28\t2.84\t18.1\t46.4\t4.28
247\t2.88\t2.47\t17\t45.9\t4.34
287\t2.6\t2.26\t16.8\t44.8\t4.38
84\t4.66\t4.55\t20.1\t39.6\t2.58
123\t4.21\t3.48\t19.3\t39.8\t2.77
152\t4.23\t2.84\t19.3\t39.4\t2.86
186\t4.05\t2.34\t17.8\t37.9\t3.01
229\t3.47\t1.93\t17.7\t38.7\t2.92
126\t5.42\t3.96\t23.8\t48.7\t4.71
185\t4.22\t2.98\t22.2\t46.6\t5.17
220\t3.87\t2.78\t20.9\t45.8\t5.21
225\t3.48\t2.46\t19.8\t44.9\t5.05
307\t3.22\t2.19\t19.5\t44\t5.28"""

# PlantGrowth (R datasets): dried plant weight, control vs treatment 2 / all three groups
SAMPLE_PG2 = """4.17\t6.31
5.58\t5.12
5.18\t5.54
6.11\t5.5
4.5\t5.37
4.61\t5.29
5.17\t4.92
4.53\t6.15
5.33\t5.8
5.14\t5.26"""

SAMPLE_PG3 = """4.17\t4.81\t6.31
5.58\t4.17\t5.12
5.18\t4.41\t5.54
6.11\t3.59\t5.5
4.5\t5.87\t5.37
4.61\t3.83\t5.29
5.17\t6.03\t4.92
4.53\t4.89\t6.15
5.33\t4.32\t5.8
5.14\t4.69\t5.26"""

# sleep (R datasets, Student 1908): extra hours of sleep with drug 1 and drug 2 on the same 10 patients
SAMPLE_SLEEP = """0.7\t1.9
-1.6\t0.8
-0.2\t1.1
-1.2\t0.1
-0.1\t-0.1
3.4\t4.4
3.7\t5.5
0.8\t1.6
0\t4.6
2\t3.4"""

# Yates' oats (nlme Oats): grain yield summed over the 3 varieties, nitrogen level x block
SAMPLE_OATS_N = """333\t227\t217\t208\t205\t239
384\t323\t295\t281\t242\t255
436\t344\t333\t317\t303\t323
471\t393\t306\t372\t341\t338"""

# Deguelin applied to chrysanthemum aphis (Martin 1940; Finney's Probit Analysis; drc deguelin)
SAMPLE_PROBIT = """5.13\t49\t16
10\t48\t18
20.42\t48\t34
30.2\t49\t47
40.74\t50\t47
50.12\t48\t48"""

# Sorghum yield of 18 genotypes in 6 environments (agridat omer.sorghum), genotype x environment means
SAMPLE_STAB_MEANS = """130.58\t242.80\t581.86\t294.11\t196.97\t836.71
182.52\t330.92\t515.34\t639.76\t157.93\t1220.62
159.31\t211.98\t804.93\t272.42\t221.40\t902.28
185.56\t128.70\t749.25\t393.53\t121.39\t814.45
157.23\t105.19\t642.91\t456.91\t207.39\t1180.01
164.60\t167.57\t314.65\t146.63\t191.21\t1170.31
36.59\t188.61\t937.06\t524.21\t159.10\t1156.64
122.67\t482.54\t741.38\t419.06\t130.89\t1238.67
235.54\t439.70\t813.16\t352.96\t115.24\t1312.49
286.62\t196.47\t738.52\t658.98\t398.38\t1267.38
177.07\t353.76\t728.14\t640.29\t210.67\t1022.50
157.31\t505.94\t538.98\t295.42\t169.30\t1338.74
96.36\t643.51\t825.03\t590.88\t340.99\t1220.62
100.63\t323.91\t582.91\t401.31\t203.68\t1649.54
22.32\t440.95\t646.58\t481.32\t210.70\t1749.92
188.11\t268.64\t604.66\t320.67\t122.13\t918.75
19.81\t293.55\t285.20\t996.35\t210.67\t1323.43
174.48\t260.23\t1030.13\t670.73\t78.00\t992.58"""

# Illustrative generation means for plant height (cm): mean, variance among plants, number of plants
SAMPLE_GMA = """85.2\t12.4\t30
62.4\t10.8\t30
80.1\t11.6\t30
74.3\t38.5\t200
82.6\t24.1\t60
70.8\t22.7\t60"""

# spring oats, alpha design: 24 genotypes, 3 replications, 6 blocks of 4 plots (John and Williams 1995; agridat john.alpha)
SAMPLE_LATTICE = """Replication	Block	Genotype	Yield
R1	B1	G11	4.1172
R1	B1	G04	4.4461
R1	B1	G05	5.8757
R1	B1	G22	4.5784
R1	B2	G21	4.654
R1	B2	G10	4.1736
R1	B2	G20	4.0141
R1	B2	G02	4.335
R1	B3	G23	4.2323
R1	B3	G14	4.7572
R1	B3	G16	4.4906
R1	B3	G18	3.9737
R1	B4	G13	4.253
R1	B4	G03	3.342
R1	B4	G19	4.7269
R1	B4	G08	4.9989
R1	B5	G17	4.7876
R1	B5	G15	5.0902
R1	B5	G07	4.1505
R1	B5	G01	5.1202
R1	B6	G06	4.7085
R1	B6	G12	5.256
R1	B6	G24	4.9577
R1	B6	G09	3.3986
R2	B1	G08	3.9926
R2	B1	G20	3.6056
R2	B1	G14	4.5294
R2	B1	G04	4.3599
R2	B2	G24	3.9039
R2	B2	G15	4.9114
R2	B2	G03	3.7999
R2	B2	G23	4.3042
R2	B3	G12	5.3127
R2	B3	G11	5.1163
R2	B3	G21	5.3802
R2	B3	G17	5.0744
R2	B4	G05	5.1202
R2	B4	G09	4.2955
R2	B4	G10	4.9057
R2	B4	G01	5.7161
R2	B5	G02	5.1566
R2	B5	G18	5.0988
R2	B5	G13	5.484
R2	B5	G22	5.0969
R2	B6	G19	5.3148
R2	B6	G07	4.6297
R2	B6	G06	5.1751
R2	B6	G16	5.3024
R3	B1	G11	3.9205
R3	B1	G01	4.6512
R3	B1	G14	4.3887
R3	B1	G19	4.5552
R3	B2	G02	4.051
R3	B2	G15	4.6783
R3	B2	G09	3.1407
R3	B2	G08	3.9821
R3	B3	G17	4.3234
R3	B3	G18	4.2486
R3	B3	G04	4.396
R3	B3	G06	4.2474
R3	B4	G12	4.1746
R3	B4	G13	4.7512
R3	B4	G10	4.0875
R3	B4	G23	3.8721
R3	B5	G21	4.413
R3	B5	G22	4.2397
R3	B5	G16	4.3852
R3	B5	G24	3.5655
R3	B6	G03	2.8873
R3	B6	G05	4.1972
R3	B6	G20	3.7349
R3	B6	G07	3.6096"""

# sorghum yields of genotypes G01-G08 in 6 environments x 4 replications (agridat omer.sorghum)
SAMPLE_AMMI = """139.82	141.26	126.72	114.52
182.52	182.52	182.52	182.52
171.71	160.97	138.15	166.4
200.49	164.43	143.66	233.68
157.23	157.23	157.23	157.23
177.22	209.38	97.89	173.92
55.36	36.59	17.81	36.59
89.54	186.04	105.88	109.22

401.71	210.38	166.95	192.17
296.22	375.53	337.11	314.83
180.31	51.14	385.3	231.17
102.44	87.83	148.35	176.17
174.77	38.22	104.99	102.79
101.79	59.34	104.79	404.35
342.7	60.21	84.98	266.55
635.42	470.73	238.12	585.9

449.4	440.62	663.81	773.59
457.84	515.34	625.93	462.25
545.45	962.56	932.53	779.18
546.92	908.08	671.24	870.78
784.27	444.36	700.09	642.91
501.1	295.59	195.59	266.32
1098.97	937.06	798.29	913.92
882.42	579.89	795.27	707.95

458.43	192.78	338.52	186.69
862.26	591.57	604.8	500.43
400.05	242.55	204.12	242.97
393.5	417.9	442.26	320.46
65.73	411.81	397.74	952.35
219.24	32.97	153.3	181.02
237.09	634.2	607.53	618.03
716.52	277.83	341.25	340.62

195.35	195.1	197.93	199.5
168.85	158.85	147.01	157.01
195.12	200.0	211.63	278.85
123.12	121.4	118.53	122.5
220.0	199.4	213.55	196.61
190.89	181.13	197.81	195.0
159.1	159.1	159.1	159.1
130.89	130.89	130.89	130.89

984.38	689.06	836.72	836.68
984.38	1220.62	1594.68	1082.81
754.69	885.69	951.56	1017.19
885.93	271.88	918.75	1181.25
1209.37	885.69	1181.25	1443.75
1214.06	1170.31	787.5	1509.38
984.38	1050.0	1246.88	1345.31
1181.25	1082.81	1312.5	1378.13"""

# winter wheat in Ontario, 1993: 18 varieties x 9 environments, means in t/ha (Yan and Kang 2002; agridat yan.winterwheat)
SAMPLE_GGE = """Genotype	BH93	EA93	HW93	ID93	KE93	NN93	OA93	RN93	WP93
Ann	4.46	4.15	2.849	3.084	5.94	4.45	4.351	4.039	2.672
Ari	4.417	4.771	2.912	3.506	5.699	5.152	4.956	4.386	2.938
Aug	4.669	4.578	3.098	3.46	6.07	5.025	4.73	3.9	2.621
Cas	4.732	4.745	3.375	3.904	6.224	5.34	4.226	4.893	3.451
Del	4.39	4.603	3.511	3.848	5.773	5.421	5.147	4.098	2.832
Dia	5.178	4.475	2.99	3.774	6.583	5.045	3.985	4.271	2.776
Ena	3.375	4.175	2.741	3.157	5.342	4.267	4.162	4.063	2.032
Fun	4.852	4.664	4.425	3.952	5.536	5.832	4.168	5.06	3.574
Ham	5.038	4.741	3.508	3.437	5.96	4.859	4.977	4.514	2.859
Har	5.195	4.662	3.596	3.759	5.937	5.345	3.895	4.45	3.3
Kar	4.293	4.53	2.76	3.422	6.142	5.25	4.856	4.137	3.149
Kat	3.151	3.04	2.388	2.35	4.229	4.257	3.384	4.071	2.103
Luc	4.104	3.878	2.302	3.718	4.555	5.149	2.596	4.956	2.886
m12	3.34	3.854	2.419	2.783	4.629	5.09	3.281	3.918	2.561
Reb	4.375	4.701	3.655	3.592	6.189	5.141	3.933	4.208	2.925
Ron	4.94	4.698	2.95	3.898	6.063	5.326	4.302	4.299	3.031
Rub	3.786	4.969	3.379	3.353	4.774	5.304	4.322	4.858	3.382
Zav	4.238	4.654	3.607	3.914	6.641	4.83	5.014	4.363	3.111"""

# Meadowfoam thousand-seed weight, augmented design: 6 blocks, checks G89-G91 (agridat kling.augmented)
SAMPLE_AUGMENTED = """B1\tG08\t9.25
B1\tG45\t9.43
B1\tG90\t10.3
B1\tG09\t9.02
B1\tG27\t10.97
B1\tG28\t10.52
B1\tG89\t9.86
B1\tG42\t10.56
B1\tG18\t10.39
B1\tG14\t10.97
B1\tG41\t10.32
B1\tG91\t10.44
B2\tG31\t11.58
B2\tG03\t9.95
B2\tG90\t9.24
B2\tG36\t10.27
B2\tG44\t9.34
B2\tG30\t11.01
B2\tG05\t10.05
B2\tG13\t9.84
B2\tG07\t8.81
B2\tG91\t9.4
B2\tG11\t10.98
B2\tG89\t9.18
B3\tG24\t10.35
B3\tG34\t11.01
B3\tG50\t9.39
B3\tG49\t9.3
B3\tG04\t10.31
B3\tG89\t10.32
B3\tG20\t10.86
B3\tG02\t9.86
B3\tG35\t8.29
B3\tG19\t10.54
B3\tG90\t10.27
B3\tG91\t10.5
B4\tG47\t11.15
B4\tG32\t9.63
B4\tG16\t10.35
B4\tG22\t10.4
B4\tG89\t10.06
B4\tG48\t9.91
B4\tG40\t10.88
B4\tG90\t10.02
B4\tG15\t9.84
B4\tG23\t11.34
B4\tG01\t10.72
B4\tG91\t10.61
B5\tG06\t9.6
B5\tG12\t10.53
B5\tG89\t9.48
B5\tG43\t10.27
B5\tG39\t10.85
B5\tG29\t10.64
B5\tG38\t10.76
B5\tG37\t10.73
B5\tG91\t9.92
B5\tG10\t10.05
B5\tG21\t10.29
B5\tG90\t10.4
B6\tG91\t10.15
B6\tG89\t10.44
B6\tG25\t10.85
B6\tG46\t9.52
B6\tG90\t10.14
B6\tG26\t10.73
B6\tG33\t9.24
B6\tG17\t8.79"""

SAMPLE_RBD_MISSING = """25.1\t26.0\t24.8
28.4\t*\t29.1
22.0\t23.5\t21.8
30.2\t31.0\t29.6
26.5\t25.7\t27.2"""


def _diallel_entries(text):
    """Rows: female, male, replication values ... -> [(f, m, [values])]."""
    rows = parse_matrix(text)
    if len(rows[0]) < 4:
        raise ValueError("Each row needs: female number, male number and at least two replication values.")
    out = []
    for i, r in enumerate(rows, 1):
        if r[0] != int(r[0]) or r[1] != int(r[1]):
            raise ValueError(f"Row {i}: the first two columns must be parent numbers (1, 2, 3 ...).")
        out.append((int(r[0]), int(r[1]), r[2:]))
    return out


# real data samples: R PlantGrowth, ToothGrowth (supp x dose, 10 guinea pigs per cell), drc ryegrass, survival aml,
# and a subset of the Rothamsted oats trial in replication-wise order with label columns
SAMPLE_PLANTGROWTH = "4.17\t4.81\t6.31\n5.58\t4.17\t5.12\n5.18\t4.41\t5.54\n6.11\t3.59\t5.5\n4.5\t5.87\t5.37\n4.61\t3.83\t5.29\n5.17\t6.03\t4.92\n4.53\t4.89\t6.15\n5.33\t4.32\t5.8\n5.14\t4.69\t5.26"
SAMPLE_TOOTH = ("15.2\t21.5\t17.6\t9.7\t14.5\t10\t8.2\t9.4\t16.5\t9.7\t19.7\t23.3\t23.6\t26.4\t20\t25.2\t25.8\t21.2\t14.5\t27.3\t"
                "25.5\t26.4\t22.4\t24.5\t24.8\t30.9\t26.4\t27.3\t29.4\t23\n"
                "4.2\t11.5\t7.3\t5.8\t6.4\t10\t11.2\t11.2\t5.2\t7\t16.5\t16.5\t15.2\t17.3\t22.5\t17.3\t13.6\t14.5\t18.8\t15.5\t"
                "23.6\t18.5\t33.9\t25.5\t26.4\t32.5\t26.7\t21.5\t23.3\t29.5")
SAMPLE_RYEGRASS = "0.94\t8.355556\t6.914286\t7.75\t\t\t\n1.88\t6.871429\t6.45\t5.922222\t\t\t\n3.75\t1.925\t2.885714\t4.233333\t\t\t\n7.5\t1.1875\t0.8571429\t1.057143\t\t\t\n15\t0.6875\t0.525\t0.825\t\t\t\n30\t0.25\t0.22\t0.44\t\t\t\n0\t7.58\t8\t8.328571\t7.25\t7.375\t7.9625"
SAMPLE_AML = ("9\t1\tMaintained\n13\t1\tMaintained\n13\t0\tMaintained\n18\t1\tMaintained\n23\t1\tMaintained\n28\t0\tMaintained\n"
              "31\t1\tMaintained\n34\t1\tMaintained\n45\t0\tMaintained\n48\t1\tMaintained\n161\t0\tMaintained\n"
              "5\t1\tNonmaintained\n5\t1\tNonmaintained\n8\t1\tNonmaintained\n8\t1\tNonmaintained\n12\t1\tNonmaintained\n"
              "16\t0\tNonmaintained\n23\t1\tNonmaintained\n27\t1\tNonmaintained\n30\t1\tNonmaintained\n33\t1\tNonmaintained\n"
              "43\t1\tNonmaintained\n45\t1\tNonmaintained")
SAMPLE_MULTI = ("Treatment\tBlock\tGrain\tStraw\n1me\tj\t76.5\t147\n1ml\tj\t87.125\t154.5\n1se\tj\t76.875\t165.5\n"
                "1sl\tj\t79.625\t142.5\n2me\tj\t78.25\t200\n1me\tk\t86.5\t150\n1ml\tk\t87.375\t119\n1se\tk\t88.25\t127.5\n"
                "1sl\tk\t88.125\t140\n2me\tk\t83.875\t181\n1me\tl\t79.375\t128\n1ml\tl\t87.625\t141.5\n1se\tl\t69\t108\n"
                "1sl\tl\t67.875\t100\n2me\tl\t81.875\t138\n1me\tm\t93.5\t142\n1ml\tm\t93.25\t162\n1se\tm\t90.75\t147.5\n"
                "1sl\tm\t80.75\t154.5\n2me\tm\t83.875\t192.5")
# Heady et al. (1955) Iowa corn: N and P (lb/acre), 2 replicates; subset of agridat heady.fertilizer
SAMPLE_HEADY = "0\t0\t24.5\n0\t0\t6.2\n0\t80\t22.1\n0\t80\t30.6\n0\t160\t12\n0\t160\t34\n0\t240\t38\n0\t240\t35\n0\t320\t5.3\n0\t320\t17.9\n80\t0\t28.7\n80\t0\t6.4\n80\t80\t99.5\n80\t80\t115.4\n80\t160\t102.2\n80\t160\t108.6\n80\t240\t97.2\n80\t240\t107.8\n80\t320\t116.9\n80\t320\t83.6\n160\t0\t17.3\n160\t0\t4.2\n160\t80\t115.9\n160\t80\t72.6\n160\t160\t129.7\n160\t160\t116.3\n160\t240\t127.6\n160\t240\t125.8\n160\t320\t122.9\n160\t320\t122.7\n240\t0\t16.2\n240\t0\t6.8\n240\t80\t112.4\n240\t80\t125.6\n240\t160\t130.5\n240\t160\t124.3\n240\t240\t121.1\n240\t240\t114.2\n240\t320\t127.3\n240\t320\t139.5\n320\t0\t25.1\n320\t0\t19\n320\t80\t129\n320\t80\t82\n320\t160\t135.6\n320\t160\t122.7\n320\t240\t130.9\n320\t240\t144.9\n320\t320\t127.9\n320\t320\t118.8"

# Illustrative data for planned comparisons, a dose trend, ANCOVA and repeated measures (yields in q/ha, heights in cm)
SAMPLE_CONTROL = """Treatment\tR1\tR2\tR3\tR4
Control\t31.2\t29.8\t32.5\t30.4
FYM\t34.1\t33.0\t36.2\t33.9
Urea\t38.4\t36.9\t40.1\t37.2
NPK\t41.0\t40.3\t42.8\t38.9"""
SAMPLE_CONTROL_SQUARE = "Control\tFYM\tUrea\tNPK\nFYM\tUrea\tNPK\tControl\nUrea\tNPK\tControl\tFYM\nNPK\tControl\tFYM\tUrea"
SAMPLE_DOSES = """Nitrogen (kg/ha)\tR1\tR2\tR3\tR4
0\t24.6\t23.1\t25.8\t24.0
30\t31.5\t30.2\t32.9\t30.8
60\t36.8\t35.1\t37.4\t36.0
120\t41.2\t39.7\t42.6\t40.1
180\t39.8\t38.5\t41.0\t39.9"""
SAMPLE_ANCOVA = """Treatment\tReplication\tPlant stand\tYield
T1\tR1\t42\t28.4
T1\tR2\t46\t30.1
T1\tR3\t39\t26.9
T1\tR4\t45\t30.6
T2\tR1\t48\t34.7
T2\tR2\t44\t32.0
T2\tR3\t41\t31.2
T2\tR4\t50\t35.9
T3\tR1\t40\t33.8
T3\tR2\t47\t37.1
T3\tR3\t43\t34.0
T3\tR4\t44\t36.2
T4\tR1\t45\t31.8
T4\tR2\t49\t33.9
T4\tR3\t38\t28.1
T4\tR4\t47\t33.0"""
SAMPLE_REPEATED = """Treatment\tReplication\t30 DAS\t60 DAS\t90 DAS\t120 DAS
N0\tR1\t21.4\t48.2\t70.5\t78.1
N0\tR2\t22.8\t50.9\t74.8\t80.6
N0\tR3\t20.6\t46.1\t69.0\t77.4
N0\tR4\t23.1\t49.7\t71.2\t81.9
N60\tR1\t23.9\t56.3\t83.7\t92.0
N60\tR2\t24.6\t59.8\t86.1\t96.8
N60\tR3\t22.7\t54.9\t84.9\t91.3
N60\tR4\t25.2\t57.0\t82.4\t95.5
N120\tR1\t24.8\t61.7\t92.6\t104.2
N120\tR2\t26.3\t65.2\t97.9\t107.1
N120\tR3\t23.5\t60.4\t91.8\t103.6
N120\tR4\t26.0\t62.1\t94.0\t109.3"""

PLANNED_DESIGN = {"name": "design", "label": "Design", "type": "select",
                  "options": [["rbd", "RBD"], ["crd", "CRD"], ["lsd", "Latin square"], ["factorial", "Factorial in RBD"],
                              ["factcrd", "Factorial in CRD"]], "default": "rbd"}

ERR_FIELD = {"name": "err", "label": "Error bars on the graph", "type": "select",
             "options": [["sd", "Mean ± SD"], ["sem", "Mean ± SEM"], ["ci", "Mean with 95% CI"]], "default": "sd"}

MODULES = [
    # ------------------------------------------------ basic
    dict(id="descriptive", group="Basic Statistics", name="Descriptive Statistics",
         desc="Mean, median, variance, SD, SE, C.V., skewness, kurtosis for each column.",
         help='Paste one column per variable and one row per observation (columns may have different lengths). A heading row is fine — it is used for the variable names.',
         fields=[dict(name="data", label="Data (variables in columns)", type="textarea",
                      default="12\t45\n15\t48\n11\t40\n14\t47\n13\t44"),
                 dict(name="names", label="Variable names (comma separated)", type="text", default="Height, Weight")],
         run=lambda f: basic.descriptive(_ragged_cols(f["data"]), _names(f.get("names")))),
    dict(id="t1", group="Basic Statistics", name="One-sample t-test",
         desc="Test whether a sample mean equals a hypothesised value.",
         help='Paste the observations in a single column, one value per line, and enter the hypothesised mean.',
         fields=[dict(name="data", label="Observations (one column)", type="textarea", default="5.1\n4.9\n5.6\n5.8\n6.0\n5.4"),
                 dict(name="mu", label="Hypothesised mean", type="number", default="5")],
         run=lambda f: _one_sample(f, "The one-sample t-test", lambda x: basic.t_one_sample(x, _num(f["mu"], float)))),
    dict(id="t2", group="Basic Statistics", name="Two-sample t-test",
         desc="Independent samples: F-test for variances, pooled and Welch t-tests.",
         help='Paste the two groups side by side in two columns; a shorter column may simply end early. A heading row is fine.',
         fields=[dict(name="data", label="Two columns (Group 1, Group 2) — unequal lengths allowed", type="textarea",
                      default="20\t25\n22\t27\n19\t26\n24\t28\n21\t24\n\t29")],
         run=lambda f: (lambda c: _two_only(c, basic.t_two_sample(*c[:2])))(
             _min_cols(_ragged_cols(f["data"]), 2, "The two-sample t-test"))),
    dict(id="tpaired", group="Basic Statistics", name="Paired t-test",
         desc="Before/after or matched pairs.",
         help='Paste two columns with one row per pair (e.g. Before in column 1, After in column 2). A heading row is fine.',
         fields=[dict(name="data", label="Two columns (Before, After)", type="textarea",
                      default="10\t12\n11\t13\n9\t11\n12\t12\n10\t13")],
         run=lambda f: (lambda c: _two_only(c, basic.t_paired(*c[:2])))(_min_cols(_cols(f["data"]), 2, "The paired t-test"))),
    dict(id="chisq", group="Basic Statistics", name="Chi-square (contingency table)",
         desc="Test of independence for an r x c table (Yates correction for 2x2).",
         help='Paste the table of observed counts (rows = classes of one character, columns = classes of the other). A heading row and a label column are fine.',
         fields=[dict(name="data", label="Observed frequencies", type="textarea", default="30\t20\n15\t35"),
                 dict(name="yates", label="Yates correction for 2x2", type="select", options=[["1", "Yes"], ["0", "No"]], default="1")],
         run=lambda f: basic.chi_contingency(parse_matrix(f["data"]), f.get("yates", "1") == "1")),
    dict(id="chigof", group="Basic Statistics", name="Chi-square (goodness of fit)",
         desc="Observed vs expected ratio, e.g. Mendelian 9:3:3:1.",
         help='Paste the observed count of each class in one row (or one column) and type the expected ratio, e.g. 9:3:3:1, in the same order.',
         fields=[dict(name="data", label="Observed frequencies (one row or column)", type="textarea", default="315\t108\t101\t32"),
                 dict(name="ratio", label="Expected ratio", type="text", default="9:3:3:1")],
         run=lambda f: basic.chi_goodness(list(np.asarray(parse_matrix(f["data"]), float).ravel()),
                                          [float(x) for x in f["ratio"].replace(",", ":").split(":")])),
    dict(id="corr", group="Basic Statistics", name="Correlation Matrix",
         desc="Pearson correlation coefficients with their p values.",
         help='Paste one column per variable and one row per observation (all columns the same length). A heading row is fine — it is used for the variable names.',
         fields=[dict(name="data", label="Data (variables in columns)", type="textarea",
                      default="10\t20\t3.1\n12\t24\t3.5\n9\t18\t2.9\n15\t29\t4.2\n11\t23\t3.0\n14\t27\t4.0"),
                 dict(name="names", label="Variable names", type="text", default="X1, X2, Yield")],
         run=lambda f: basic.correlation(_cols(f["data"]), _names(f.get("names")))),
    dict(id="regression", group="Basic Statistics", name="Linear / Multiple Regression",
         desc="First column = Y (dependent), remaining columns = X variables.",
         help='Paste the dependent variable Y in the first column and the X variables in the next columns, one row per observation. A heading row is fine.',
         fields=[dict(name="data", label="Data: Y, X1, X2 ...", type="textarea",
                      default="3.1\t10\t20\n3.5\t12\t24\n2.9\t9\t18\n4.2\t15\t29\n3.0\t11\t23\n4.0\t14\t27\n3.6\t13\t22"),
                 dict(name="names", label="X names", type="text", default="X1, X2")],
         run=lambda f: (lambda c: basic.regression(c[0], c[1:], _names(f.get("names"))))(_cols(f["data"]))),
    dict(id="transform", group="Basic Statistics", name="Data Transformation",
         desc="Square-root, logarithmic or angular (arcsine) transformation.",
         help='Paste the data in any layout of rows and columns; each value is transformed and returned in the same layout.',
         fields=[dict(name="data", label="Data", type="textarea", default="12\t45\n0\t30\n5\t60"),
                 dict(name="kind", label="Transformation", type="select",
                      options=[["sqrt", "Square root √(x+0.5)"], ["log", "log10(x+1)"], ["arcsine", "Arcsine (percent data)"]], default="sqrt")],
         run=lambda f: basic.transform(_cols(f["data"]), f["kind"])),
    # ------------------------------------------------ designs
    dict(id="crd", group="Experimental Designs", name="CRD (One Factor)",
         desc="Completely Randomized Design. Each column = one treatment; columns may have different lengths.",
         help='Paste one column per treatment, with its replications going down the column; columns may have different lengths. A heading row is fine.',
         fields=[dict(name="data", label="Treatments in columns", type="textarea",
                      default="20\t25\t30\n22\t27\t31\n19\t26\t29\n21\t\t32"),
                 dict(name="names", label="Treatment names", type="text", default=""), METHOD_FIELD],
         run=_long("CRD", None, lambda f, p: designs.crd(_groups(p), p.combos, f.get("method", "lsd")),
                   lambda f: designs.crd(_ragged_cols(f["data"]), _names(f.get("names")), f.get("method", "lsd")))),
    dict(id="rbd", group="Experimental Designs", name="RBD (One Factor)",
         desc="Randomized Block Design. Rows = treatments, columns = replications.",
         help='Paste one row per treatment and one column per replication. A heading row is fine.',
         fields=[dict(name="data", label="Treatments x Replications", type="textarea", default=SAMPLE_RBD),
                 dict(name="names", label="Treatment names", type="text", default=""), METHOD_FIELD],
         run=_long("RBD", None, lambda f, p: designs.rbd(p.grid("RBD"), p.combos, f.get("method", "lsd")),
                   lambda f: designs.rbd(parse_matrix(f["data"]), _names(f.get("names")), f.get("method", "lsd")))),
    dict(id="lsd", group="Experimental Designs", name="Latin Square Design",
         desc="Enter the value grid and, separately, the treatment-label grid in the same field layout.",
         help='Paste the observed values as an m x m grid in field layout, and in the second box the treatment letter of every plot in the same layout.',
         fields=[dict(name="data", label="Values (m x m)", type="textarea",
                      default="21\t21\t32\t23\n28\t30\t25\t23\n32\t24\t22\t28\n20\t16\t26\t27"),
                 dict(name="trt", label="Treatment labels (m x m)", type="textarea",
                      default="A\tB\tC\tD\nB\tC\tD\tA\nC\tD\tA\tB\nD\tA\tB\tC"), METHOD_FIELD],
         run=lambda f: designs.latin_square(parse_matrix(f["data"]),
                                            [l.split("\t") if "\t" in l else l.split() for l in f["trt"].strip().splitlines() if l.strip()],
                                            f.get("method", "lsd"))),
    dict(id="factorial", group="Experimental Designs", name="Factorial (2 or 3 factors)",
         desc="Rows = treatment combinations with the first factor varying slowest (A1B1, A1B2, ..., A2B1 ...); columns = replications.",
         help='Paste one row per treatment combination (first factor changing slowest: A1B1, A1B2, ..., A2B1 ...) and one column per replication, then give the number of levels of each factor.',
         fields=[dict(name="data", label="Combinations x Replications", type="textarea", default=SAMPLE_FACT),
                 dict(name="levels", label="Levels of each factor (comma separated)", type="text", default="2, 3"),
                 dict(name="names", label="Factor names", type="text", default="Nitrogen, Variety"),
                 dict(name="design", label="Basic design", type="select", options=[["rbd", "RBD"], ["crd", "CRD"]], default="rbd"),
                 METHOD_FIELD],
         run=_long("Factorial analysis", None,
                   lambda f, p: designs.factorial(p.grid("Factorial"), [len(l) for l in p.levels], p.factor_names,
                                                  f.get("design", "rbd"), f.get("method", "lsd"), p.levels)
                   if len(p.levels) > 1 else  # names that are not codes: rows in the pasted order, levels as typed
                   _in_pasted_order(designs.factorial(p.grid("Factorial"), [int(x) for x in _names(f["levels"])], _names(f.get("names")),
                                     f.get("design", "rbd"), f.get("method", "lsd"))),
                   lambda f: designs.factorial(parse_matrix(f["data"]), [int(x) for x in _names(f["levels"])],
                                               _names(f.get("names")), f.get("design", "rbd"), f.get("method", "lsd")))),
    dict(id="split", group="Experimental Designs", name="Split Plot Design",
         desc="Rows = main x sub combinations (A1B1, A1B2, ..., A2B1 ...); columns = replications.",
         help='Paste one row per main-plot x sub-plot combination (A1B1, A1B2, ..., A2B1 ...) and one column per replication, then give the number of levels of each factor.',
         fields=[dict(name="data", label="Combinations x Replications", type="textarea", default=SAMPLE_SPLIT),
                 dict(name="a", label="Main plot levels (a)", type="number", default="2"),
                 dict(name="b", label="Sub plot levels (b)", type="number", default="3"),
                 dict(name="names", label="Factor names (main, sub)", type="text", default="Irrigation, Nitrogen"),
                 METHOD_FIELD],
         run=_long("Split plot", 2,
                   lambda f, p: designs.split_plot(p.grid("Split plot"), *(len(l) for l in p.levels), tuple(p.factor_names),
                                                   f.get("method", "lsd"), level_names=p.levels),
                   lambda f: designs.split_plot(parse_matrix(f["data"]), _num(f["a"]), _num(f["b"]),
                                                _factor_names(f.get("names"), 2), f.get("method", "lsd")))),
    dict(id="strip", group="Experimental Designs", name="Strip Plot Design",
         desc="Rows = horizontal x vertical combinations (A1B1, A1B2, ...); columns = replications.",
         help='Paste one row per horizontal x vertical factor combination (A1B1, A1B2, ..., A2B1 ...) and one column per replication, then give the number of levels of each factor.',
         fields=[dict(name="data", label="Combinations x Replications", type="textarea", default=SAMPLE_SPLIT),
                 dict(name="a", label="Horizontal factor levels (a)", type="number", default="2"),
                 dict(name="b", label="Vertical factor levels (b)", type="number", default="3"),
                 dict(name="names", label="Factor names", type="text", default="Tillage, Variety"), METHOD_FIELD],
         run=_long("Strip plot", 2,
                   lambda f, p: designs.strip_plot(p.grid("Strip plot"), *(len(l) for l in p.levels), tuple(p.factor_names),
                                                   f.get("method", "lsd"), level_names=p.levels),
                   lambda f: designs.strip_plot(parse_matrix(f["data"]), _num(f["a"]), _num(f["b"]),
                                                _factor_names(f.get("names"), 2), f.get("method", "lsd")))),
    dict(id="splitsplit", group="Experimental Designs", name="Split-Split Plot Design",
         desc="Rows = A x B x C combinations, A slowest and C fastest (A1B1C1, A1B1C2, ..., A1B2C1, ...); columns = replications.",
         help='Paste one row per A x B x C combination (A changing slowest, C fastest: A1B1C1, A1B1C2, ...) and one column per replication.',
         fields=[dict(name="data", label="Combinations x Replications", type="textarea", default=SAMPLE_SPLIT_SPLIT),
                 dict(name="a", label="Main plot levels (a)", type="number", default="2"),
                 dict(name="b", label="Sub plot levels (b)", type="number", default="3"),
                 dict(name="c", label="Sub-sub plot levels (c)", type="number", default="3"),
                 dict(name="names", label="Factor names (main, sub, sub-sub)", type="text", default="Nitrogen, Management, Variety"),
                 METHOD_FIELD,
                 dict(name="simple", label="Simple-effect comparisons", type="select",
                      options=[["bac", "Sub plot (B) within each main × sub-sub (A × C)"],
                               ["all", "All simple effects"], ["none", "None"]], default="bac")],
         run=_long("Split-split plot", 3,
                   lambda f, p: designs.split_split_plot(p.grid("Split-split plot"), *(len(l) for l in p.levels),
                                                         tuple(p.factor_names), f.get("method", "lsd"),
                                                         f.get("simple", "bac"), level_names=p.levels),
                   lambda f: designs.split_split_plot(parse_matrix(f["data"]), _num(f["a"]), _num(f["b"]), _num(f["c"]),
                                                      _factor_names(f.get("names"), 3), f.get("method", "lsd"),
                                                      f.get("simple", "bac")))),
    dict(id="pooled", group="Experimental Designs", name="Pooled RBD (over years/locations)",
         desc="Paste one Treatments x Replications block per environment, separated by a blank line.",
         help='Paste one block per environment (rows = treatments, columns = replications), separating the blocks with a blank line. Keep the treatments in the same order in every block.',
         fields=[dict(name="data", label="Environment blocks", type="textarea", default=SAMPLE_ENV),
                 dict(name="names", label="Treatment names", type="text", default=""), METHOD_FIELD],
         run=_sheet(lambda f, p: _per_env(f, p, "Pooled analysis",
                                          lambda b, n, e: designs.pooled_rbd(b, n, f.get("method", "lsd"), e)),
                    lambda f: designs.pooled_rbd(parse_blocks(f["data"]), _names(f.get("names")),
                                                 f.get("method", "lsd")))),
    # ------------------------------------------------ designs (additional)
    dict(id="augmented", group="Experimental Designs", name="Augmented Block Design (Federer)",
         desc="Checks repeated in every block, new (test) entries once each: ANOVA, adjusted means, SE and C.D.",
         help="Paste one row per plot: block, entry name, observation (e.g. B1, G08, 9.25). Checks are recognised "
              "automatically as the entries that occur in every block. Several characters in one go: add one "
              "observation column per character, with a heading row naming them (e.g. Block, Entry, Yield, Height).",
         fields=[dict(name="data", label="Block, Entry, Value (one plot per row)", type="textarea",
                      default=SAMPLE_AUGMENTED)],
         run=_augmented),
    dict(id="lattice", group="Experimental Designs", name="Alpha Lattice Design (incomplete blocks)",
         desc="Alpha lattice, square and rectangular lattice trials: intra-block ANOVA, block variance by REML, adjusted "
              "means, SE(d), C.D. and relative efficiency over RBD.",
         help="Paste one row per plot: replication, block, genotype, observation (e.g. R1, B1, G11, 4.12), with a heading "
              "row. Every genotype must occur once in each replication. Blocks may be numbered afresh in each replication. "
              "Several characters in one go: add one observation column per character.",
         fields=[dict(name="data", label="Replication, Block, Genotype, Value (one plot per row)", type="textarea",
                      default=SAMPLE_LATTICE),
                 dict(name="method", label="Mean comparison", type="select",
                      options=[["lsd", "LSD / C.D."], ["tukey", "Tukey HSD"], ["none", "None"]], default="lsd")],
         run=_lattice),
    dict(id="missrbd", group="Experimental Designs", name="RBD with Missing Plots",
         desc="Yates' missing plot technique: estimates of missing values (iterative for several), ANOVA with "
              "reduced error df and bias-corrected treatment SS.",
         help="Paste one row per treatment and one column per replication, and type * (or NA) in each missing "
              "plot. A heading row is fine.",
         fields=[dict(name="data", label="Treatments x Replications (* = missing)", type="textarea",
                      default=SAMPLE_RBD_MISSING),
                 dict(name="names", label="Treatment names", type="text", default="")],
         run=_long("RBD with missing plots", None, lambda f, p: designs.missing_rbd(p.grid(complete=False), p.combos),
                   lambda f: designs.missing_rbd(_missing_matrix(f["data"]), _names(f.get("names"))))),
    dict(id="misslsd", group="Experimental Designs", name="Latin Square with Missing Plots",
         desc="Missing plot estimation for a Latin square, ANOVA with reduced error df and bias-corrected treatment SS.",
         help="Paste the values as an m x m grid in field layout with * (or NA) for each missing plot, and in the "
              "second box the treatment letter of every plot in the same layout.",
         fields=[dict(name="data", label="Values (m x m, * = missing)", type="textarea",
                      default="21\t21\t32\t23\n28\t30\t25\t*\n32\t24\t22\t28\n20\t16\t26\t27"),
                 dict(name="trt", label="Treatment labels (m x m)", type="textarea",
                      default="A\tB\tC\tD\nB\tC\tD\tA\nC\tD\tA\tB\nD\tA\tB\tC")],
         run=lambda f: designs.missing_latin(_missing_matrix(f["data"]), _label_grid(f["trt"]))),
    # ------------------------------------------------ designs (planned comparisons, covariate, repeated measures)
    dict(id="dunnett", group="Experimental Designs", name="Dunnett's Test (Compare with Control)",
         desc="Compares every treatment with one control in a CRD, RBD, Latin square or factorial: adjusted p values and the "
              "critical difference.",
         help="Paste one row per treatment and one column per replication (rows may differ in length in a CRD), then type the "
              "name of the control treatment. For a Latin square paste the values in field layout and fill in the treatment grid.",
         fields=[dict(name="data", label="Treatments x Replications", type="textarea", default=SAMPLE_CONTROL),
                 dict(name="control", label="Control treatment (name)", type="text", default="Control"),
                 PLANNED_DESIGN,
                 dict(name="names", label="Treatment names", type="text", default=""),
                 dict(name="levels", label="Levels of each factor (factorial only)", type="text", default="2, 2"),
                 dict(name="trt", label="Treatment labels (Latin square only)", type="textarea", default=SAMPLE_CONTROL_SQUARE)],
         run=_long("Dunnett's test", None, lambda f, p: contrasts.dunnett(_trial(f, p), f.get("control", "")),
                   lambda f: contrasts.dunnett(_trial(f), f.get("control", "")))),
    dict(id="contrasts", group="Experimental Designs", name="Treatment Contrasts (Orthogonal)",
         desc="Planned comparisons of groups of treatments, such as control vs the rest: estimate, SE, t, F, p and sum of "
              "squares, and whether the set is orthogonal.",
         help="Paste one row per treatment and one column per replication, then write one contrast per line: a name, a colon and "
              "one coefficient per treatment in the order of the rows, adding up to 0 (Control vs rest: 3, -1, -1, -1). For a "
              "Latin square paste the values in field layout; the coefficients follow the first row of the treatment grid.",
         fields=[dict(name="data", label="Treatments x Replications", type="textarea", default=SAMPLE_CONTROL),
                 dict(name="contrasts", label="Contrasts, one per line", type="textarea", as_typed=True,
                      default="Control vs rest: 3, -1, -1, -1\nFYM vs fertilisers: 0, 2, -1, -1\nUrea vs NPK: 0, 0, 1, -1"),
                 dict(name="design", label="Design", type="select",
                      options=[["rbd", "RBD"], ["crd", "CRD"], ["lsd", "Latin square"]], default="rbd"),
                 dict(name="names", label="Treatment names", type="text", default=""),
                 dict(name="trt", label="Treatment labels (Latin square only)", type="textarea", default=SAMPLE_CONTROL_SQUARE)],
         run=_long("Treatment contrasts", None, lambda f, p: contrasts.contrasts(_trial(f, p), f.get("contrasts", "")),
                   lambda f: contrasts.contrasts(_trial(f), f.get("contrasts", "")))),
    dict(id="trend", group="Experimental Designs", name="Dose Trend (Linear, Quadratic, Cubic)",
         desc="Orthogonal polynomial trends of the response over doses, at equal or unequal spacing, with the lack of fit and the "
              "fitted equations.",
         help="Paste one row per dose and one column per replication. The doses are read from the first column (0, 40, 80 or N0, "
              "N40, N80) or typed in the Doses box in the order of the rows; they need not be equally spaced.",
         fields=[dict(name="data", label="Doses x Replications", type="textarea", default=SAMPLE_DOSES),
                 dict(name="doses", label="Doses (blank = from the first column)", type="text", default=""),
                 dict(name="design", label="Design", type="select", options=[["rbd", "RBD"], ["crd", "CRD"]], default="rbd"),
                 dict(name="names", label="Row names", type="text", default="")],
         run=_long("Dose trend", 1, _trend, _trend)),
    dict(id="ancova", group="Experimental Designs", name="ANCOVA (Analysis of Covariance)",
         desc="CRD or RBD with one covariate, such as plant stand or initial weight: adjusted treatment means with SE and C.D., the "
              "regression coefficient and a test for equal slopes.",
         help="Paste one row per plot with four columns: treatment, replication, covariate X and response Y, headings included.",
         fields=[dict(name="data", label="Treatment, Replication, Covariate X, Response Y", type="textarea", default=SAMPLE_ANCOVA),
                 dict(name="design", label="Design", type="select", options=[["rbd", "RBD"], ["crd", "CRD"]], default="rbd")],
         run=lambda f: covariance.ancova(covariance.read_plots(f["data"], "ANCOVA", 2, f.get("design", "rbd") == "crd"),
                                         f.get("design", "rbd"))),
    dict(id="repeated", group="Experimental Designs", name="Repeated Measures ANOVA",
         desc="Treatments measured on the same plots at several times: between- and within-plot ANOVA, Mauchly's test, and "
              "Greenhouse-Geisser and Huynh-Feldt corrected p values.",
         help="Paste one row per plot: treatment, replication, then one column for each time (30 DAS, 60 DAS, 90 DAS ...), headings "
              "included.",
         fields=[dict(name="data", label="Treatment, Replication, then one column per time", type="textarea", default=SAMPLE_REPEATED),
                 dict(name="design", label="Design", type="select", options=[["rbd", "RBD"], ["crd", "CRD"]], default="rbd")],
         run=lambda f: covariance.repeated_measures(covariance.read_plots(f["data"], "Repeated measures ANOVA"),
                                                    f.get("design", "rbd"))),
    # ------------------------------------------------ genetics
    dict(id="genparam", group="Plant Breeding & Genetics", name="Genetic Parameters (GCV, PCV, h², GA)",
         desc="One Genotypes x Replications block per character, separated by blank lines.",
         help='Paste one block per character (rows = genotypes, columns = replications), separating characters with a blank line. Keep the genotypes in the same order in every block.',
         fields=[dict(name="data", label="Character blocks", type="textarea", default=SAMPLE_TRAITS),
                 dict(name="names", label="Character names", type="text", default="Plant height, Tillers, Yield"),
                 dict(name="intensity", label="Selection intensity", type="select",
                      options=[["5", "5% (k = 2.06)"], ["10", "10% (k = 1.76)"], ["1", "1% (k = 2.64)"]], default="5")],
         run=_sheet(lambda f, p: genetics.genetic_parameters(thesis.character_blocks(p, "Genetic parameters"),
                                                             _char_names(f, p, EX_TRAITS), _num(f.get("intensity", 5))),
                    lambda f: genetics.genetic_parameters(parse_blocks(f["data"]), _names(f.get("names")),
                                                          _num(f.get("intensity", 5))))),
    dict(id="gcorr", group="Plant Breeding & Genetics", name="Genotypic & Phenotypic Correlation",
         desc="One Genotypes x Replications block per character (put yield last), separated by blank lines.",
         help='Paste one block per character (rows = genotypes, columns = replications), separated by blank lines, with yield as the last block. Keep the genotypes in the same order.',
         fields=[dict(name="data", label="Character blocks", type="textarea", default=SAMPLE_TRAITS),
                 dict(name="names", label="Character names", type="text", default="Plant height, Tillers, Yield")],
         run=_sheet(lambda f, p: genetics.genetic_correlations(thesis.character_blocks(p, "Correlations"),
                                                               _char_names(f, p, EX_TRAITS)),
                    lambda f: genetics.genetic_correlations(parse_blocks(f["data"]), _names(f.get("names"))))),
    dict(id="path", group="Plant Breeding & Genetics", name="Path Coefficient Analysis",
         desc="From replicated data (genotypic & phenotypic paths) — last character is the dependent variable (yield).",
         help='Paste one block per character (rows = genotypes, columns = replications), separated by blank lines; the last block is the dependent character (yield).',
         fields=[dict(name="data", label="Character blocks", type="textarea", default=SAMPLE_TRAITS),
                 dict(name="names", label="Character names (dependent last)", type="text", default="Plant height, Tillers, Yield"),
                 dict(name="level", label="Level", type="select", options=[["g", "Genotypic"], ["p", "Phenotypic"]], default="g")],
         run=_sheet(lambda f, p: _path_run(f, genetics.genetic_correlations(thesis.character_blocks(p, "Path analysis"),
                                                                            _char_names(f, p, EX_TRAITS)),
                                           _char_names(f, p, EX_TRAITS)),
                    lambda f: _path_run(f, genetics.genetic_correlations(parse_blocks(f["data"]), _names(f.get("names"))),
                                        _names(f.get("names"))))),
    dict(id="lxt", group="Plant Breeding & Genetics", name="Line x Tester Analysis",
         desc="Crosses: rows L1xT1, L1xT2, ..., L2xT1 ...; columns = replications. Parents optional (lines first, then testers).",
         help='Paste the crosses one per row (L1xT1, L1xT2, ..., L2xT1 ...) with replications in columns. Optionally paste the parents (lines first, then testers) in the second box.',
         fields=[dict(name="data", label="Crosses x Replications", type="textarea",
                      default="40\t42\t41\n45\t44\t46\n38\t39\t37\n47\t48\t46\n43\t42\t44\n50\t52\t51\n39\t40\t41\n44\t46\t45"),
                 dict(name="parents", label="Parents x Replications (optional)", type="textarea",
                      default="35\t36\t34\n38\t37\t39\n33\t34\t35\n36\t35\t37\n40\t41\t39\n37\t38\t36"),
                 dict(name="l", label="Number of lines", type="number", default="4"),
                 dict(name="t", label="Number of testers", type="number", default="2")],
         run=lambda f: genetics.line_tester(_crosses(f), _num(f["l"]), _num(f["t"]), _lxt_parents(f))),
    dict(id="diallel", group="Plant Breeding & Genetics", name="Diallel Analysis (Griffing)",
         desc="One row per entry: female number, male number, then replication values. Method 1: all p² entries; "
              "2: parents + F1s (i ≤ j); 3: F1s + reciprocals; 4: F1s only.",
         help='Paste one row per entry: female parent number, male parent number, then the replication values. Number the parents 1, 2, 3 ...',
         fields=[dict(name="data", label="Entries (female, male, R1, R2, ...)", type="textarea", default=SAMPLE_DIALLEL),
                 dict(name="p", label="Number of parents (p)", type="number", default="6"),
                 dict(name="method", label="Griffing method", type="select",
                      options=[["2", "Method 2: parents + F1s"], ["1", "Method 1: parents + F1s + reciprocals"],
                               ["3", "Method 3: F1s + reciprocals"], ["4", "Method 4: F1s only"]], default="2"),
                 dict(name="names", label="Parent names (optional, comma separated)", type="text", default="")],
         run=lambda f: genetics.diallel(_diallel_entries(f["data"]), _num(f["p"]), _num(f.get("method", 2)),
                                        _names(f.get("names")))),
    # ------------------------------------------------ plant breeding (additional)
    dict(id="stability", group="Plant Breeding & Genetics", name="Stability Analysis (Eberhart & Russell)",
         desc="Eberhart & Russell (1966) regression stability model: ANOVA, mean, bi and S²di for each genotype.",
         help="Either paste one Genotypes x Replications block per environment separated by blank lines, or paste "
              "a single Genotypes x Environments table of means (then give the replications and pooled error MS "
              "to test S²di). Keep genotypes in the same order everywhere.",
         fields=[dict(name="data", label="Environment blocks, or one Genotype x Environment table of means",
                      type="textarea", default=SAMPLE_STAB_MEANS),
                 dict(name="names", label="Genotype names", type="text", default=""),
                 dict(name="reps", label="Replications per environment (means table only)", type="number",
                      default="4"),
                 dict(name="mse", label="Pooled error MS, plot basis (means table only)", type="number",
                      default="24659.48")],
         run=_sheet(lambda f, p: _per_env(f, p, "Stability analysis", lambda b, n, e: breeding.eberhart_russell(b, n, env_names=e)),
                    _stability)),
    dict(id="ammi", group="Plant Breeding & Genetics", name="AMMI Analysis (G x E, stability value)",
         desc="Genotype x environment interaction by AMMI: combined ANOVA, interaction axes (IPCA) with Gollob's F test, "
              "AMMI1 and AMMI2 biplots, AMMI stability value (ASV) and ranking.",
         help="Paste one Genotypes x Replications block per environment (at least 3 environments, RBD in each), separated by "
              "blank lines. Keep the same genotypes and number of replications in every block.",
         fields=[dict(name="data", label="Environment blocks (genotypes x replications)", type="textarea", default=SAMPLE_AMMI),
                 dict(name="names", label="Genotype names", type="text", default="")],
         run=_sheet(lambda f, p: _per_env(f, p, "AMMI analysis", ammi.ammi),
                    lambda f: ammi.ammi(parse_blocks(f["data"]), _names(f.get("names"))))),
    dict(id="gge", group="Plant Breeding & Genetics", name="GGE Biplot (which won where)",
         desc="GGE biplot of a multi-environment trial: which genotype won in which environment, the polygon view, and how "
              "the environments rank the genotypes.",
         help="Paste a Genotypes x Environments table of means with the environment names in the heading row, or one Genotypes x "
              "Replications block per environment separated by blank lines (at least 3 environments).",
         fields=[dict(name="data", label="Genotype x Environment table of means, or environment blocks", type="textarea",
                      default=SAMPLE_GGE),
                 dict(name="names", label="Genotype names", type="text", default="")],
         run=_sheet(lambda f, p: _per_env(f, p, "GGE biplot", ammi.gge), _gge)),
    dict(id="d2", group="Plant Breeding & Genetics", name="Mahalanobis D² & Tocher Clustering",
         desc="Genetic divergence (Rao 1952): D² between genotypes from replicated data, Tocher's clusters, "
              "intra/inter-cluster distances, cluster means and contribution of each character.",
         help="Paste one block per character (rows = genotypes, columns = replications), separating characters "
              "with a blank line. Keep the genotypes in the same order in every block.",
         fields=[dict(name="data", label="Character blocks", type="textarea", default=SAMPLE_TRAITS),
                 dict(name="names", label="Character names", type="text", default="Plant height, Tillers, Yield"),
                 dict(name="genotypes", label="Genotype names (optional)", type="text", default="")],
         run=_sheet(lambda f, p: multivariate.mahalanobis_d2(thesis.character_blocks(p, "D² analysis"),
                                                             _char_names(f, p, EX_TRAITS),
                                                             _names(f.get("genotypes")) or p.combos),
                    lambda f: multivariate.mahalanobis_d2(parse_blocks(f["data"]), _names(f.get("names")),
                                                          _names(f.get("genotypes")) or f.get("_labels", {}).get("data")))),
    dict(id="gma", group="Plant Breeding & Genetics", name="Generation Mean Analysis",
         desc="Scaling tests A, B, C, D; Cavalli's joint scaling test; Hayman's six-parameter model and type of epistasis.",
         help="Paste six rows in this order: P1, P2, F1, F2, BC1 (F1 x P1), BC2 (F1 x P2). Each row: mean, "
              "variance (or SE, as chosen below) and number of plants.",
         fields=[dict(name="data", label="Rows P1, P2, F1, F2, BC1, BC2: mean, variance, n", type="textarea",
                      default=SAMPLE_GMA),
                 dict(name="spread", label="Second column is", type="select",
                      options=[["var", "Variance among plants (n used)"], ["vmean", "Variance of the mean"],
                               ["se", "Standard error of the mean"]], default="var")],
         run=_gma),
    # ------------------------------------------------ non-parametric
    dict(id="mannwhitney", group="Non-parametric Tests", name="Mann-Whitney U Test",
         desc="Two independent samples (non-parametric alternative to the two-sample t-test).",
         help="Paste the two groups side by side in two columns; a shorter column may simply end early. "
              "A heading row is fine.",
         fields=[dict(name="data", label="Two columns (Group 1, Group 2) — unequal lengths allowed", type="textarea",
                      default=SAMPLE_PG2),
                 dict(name="names", label="Group names", type="text", default="Control, Treatment 2")],
         run=lambda f: (lambda c: _two_only(c, nonparametric.mann_whitney(*c[:2], (_names(f.get("names")) or [])[:2] or None)))(
             _min_cols(_ragged_cols(f["data"]), 2, "Mann-Whitney test"))),
    dict(id="wilcoxon", group="Non-parametric Tests", name="Wilcoxon Signed-Rank Test",
         desc="Paired samples (non-parametric alternative to the paired t-test).",
         help="Paste two columns with one row per pair (e.g. Before in column 1, After in column 2). A heading row is fine.",
         fields=[dict(name="data", label="Two columns (paired values)", type="textarea", default=SAMPLE_SLEEP),
                 dict(name="names", label="Column names", type="text", default="Drug 1, Drug 2")],
         run=lambda f: (lambda c: _two_only(c, nonparametric.wilcoxon_signed_rank(*c[:2], (_names(f.get("names")) or [])[:2] or None)))(
             _min_cols(_cols(f["data"]), 2, "Wilcoxon test"))),
    dict(id="kruskal", group="Non-parametric Tests", name="Kruskal-Wallis H Test",
         desc="k independent samples (non-parametric one-way ANOVA / CRD); groups may have different sizes.",
         help="Paste one column per group (treatment), with the observations going down the column; columns can "
              "have different lengths. A heading row is fine.",
         fields=[dict(name="data", label="Groups in columns", type="textarea", default=SAMPLE_PG3),
                 dict(name="names", label="Group names", type="text", default="Control, Treatment 1, Treatment 2")],
         run=_long("Kruskal-Wallis test", None, lambda f, p: nonparametric.kruskal_wallis(_groups(p), p.combos),
                   lambda f: nonparametric.kruskal_wallis(_min_cols(_ragged_cols(f["data"]), 2, "Kruskal-Wallis test"),
                                                          _names(f.get("names"))))),
    dict(id="friedman", group="Non-parametric Tests", name="Friedman Test",
         desc="Treatments x blocks (non-parametric RBD). Values are ranked within each block.",
         help="Paste one row per treatment and one column per block (replication). A heading row is fine.",
         fields=[dict(name="data", label="Treatments x Blocks", type="textarea", default=SAMPLE_OATS_N),
                 dict(name="names", label="Treatment names", type="text", default="N 0, N 0.2, N 0.4, N 0.6")],
         run=_long("Friedman test", 1, lambda f, p: nonparametric.friedman(p.grid("Friedman test"), p.combos),
                   lambda f: nonparametric.friedman(parse_matrix(f["data"]), _names(f.get("names"))))),
    # ------------------------------------------------ multivariate & other
    dict(id="pcorr", group="Multivariate & Other", name="Partial Correlation Matrix",
         desc="Correlation of each pair of variables with all other variables held constant, with t-tests.",
         help="Paste one column per variable and one row per observation (all columns the same length). "
              "A heading row is fine — it is used for the variable names.",
         fields=[dict(name="data", label="Data (variables in columns)", type="textarea", default=SAMPLE_BARLEY),
                 dict(name="names", label="Variable names", type="text",
                      default="Plants, Tillers, Heads, Grains, Grain weight, Yield")],
         run=lambda f: multivariate.partial_correlation(_cols(f["data"]), _names(f.get("names")))),
    dict(id="pca", group="Multivariate & Other", name="Principal Component Analysis",
         desc="PCA on the correlation matrix: eigenvalues, % variance, eigenvectors, loadings and (optionally) scores.",
         help="Paste one column per variable (character) and one row per observation (genotype or plot). "
              "A heading row is fine — it is used for the variable names.",
         fields=[dict(name="data", label="Data (variables in columns)", type="textarea", default=SAMPLE_BARLEY),
                 dict(name="names", label="Variable names", type="text",
                      default="Plants, Tillers, Heads, Grains, Grain weight, Yield"),
                 dict(name="scores", label="Show component scores", type="select",
                      options=[["0", "No"], ["1", "Yes"]], default="0")],
         run=lambda f: multivariate.pca(_cols(f["data"]), _names(f.get("names")), f.get("scores", "0") == "1")),
    dict(id="probit", group="Multivariate & Other", name="Probit Analysis (LD50 / LC50)",
         desc="Finney's maximum-likelihood probit analysis: regression, LD50 and LD90 with 95% fiducial limits, "
              "heterogeneity χ²; optional Abbott's correction for control mortality.",
         help="Paste one row per dose: dose (concentration), number of insects exposed, number dead (responding). "
              "Do not include the untreated control here — type its numbers in the Control box.",
         fields=[dict(name="data", label="Dose, Exposed, Responding", type="textarea", default=SAMPLE_PROBIT),
                 dict(name="control", label="Control: exposed, responding (optional, for Abbott's correction)",
                      type="text", default=""),
                 dict(name="scale", label="Dose scale", type="select",
                      options=[["log", "log10(dose)"], ["linear", "Dose as entered"]], default="log")],
         run=lambda f: probit.probit(parse_matrix(f["data"]), _control(f.get("control")),
                                     f.get("scale", "log") != "linear")),
    # ------------------------------------------------ advanced analyses with publication graphs
    dict(id="oneway", group="Advanced Analysis & Graphs", name="One-way ANOVA + Multiple Comparisons",
         desc="Ordinary one-way ANOVA with Brown-Forsythe, Bartlett and Welch tests, adjusted P values and 95% CIs "
              "for Tukey, Bonferroni, Šidák, Holm-Šidák, Dunnett or Fisher's LSD, and a bar graph with the data points.",
         help="Paste one column per group (treatment). Columns may have different lengths — leave the extra cells "
              "blank. A heading row is fine — it is used for the group names.",
         fields=[dict(name="data", label="Groups in columns", type="textarea", default=SAMPLE_PLANTGROWTH),
                 dict(name="names", label="Group names", type="text", default="Control, Treatment 1, Treatment 2"),
                 dict(name="posthoc", label="Multiple comparisons", type="select",
                      options=[["tukey", "Tukey (compare all pairs)"], ["dunnett", "Dunnett (compare with control)"],
                               ["sidak", "Šidák"], ["bonferroni", "Bonferroni"], ["holm", "Holm-Šidák"],
                               ["fisher", "Fisher's LSD (no correction)"], ["none", "None"]], default="tukey"),
                 dict(name="control", label="Control group (column number, for Dunnett)", type="number", default="1"),
                 ERR_FIELD],
         run=_long("One-way ANOVA", None,
                   lambda f, p: prism.one_way_anova(_groups(p), p.combos, f.get("posthoc", "tukey"),
                                                    _num(f.get("control") or 1), f.get("err", "sd")),
                   lambda f: prism.one_way_anova(_ragged_cols(f["data"]), _names(f.get("names")), f.get("posthoc", "tukey"),
                                                 _num(f.get("control") or 1), f.get("err", "sd")))),
    dict(id="twoway", group="Advanced Analysis & Graphs", name="Two-way ANOVA (grouped table)",
         desc="Two factors with replicates: interaction, row and column factor effects (Type III SS, unbalanced data "
              "allowed), % of variation, cell means, simple-effect comparisons and a grouped bar graph.",
         help="One row per level of the row factor. For each level of the column factor paste its replicate values "
              "side by side (e.g. 3 replicates × 2 levels = 6 columns). Missing replicates can be left blank.",
         fields=[dict(name="data", label="Rows = row-factor levels; columns = column-factor levels × replicates",
                      type="textarea", default=SAMPLE_TOOTH),
                 dict(name="reps", label="Replicates per cell (sub-columns)", type="number", default="10"),
                 dict(name="factors", label="Factor names (rows, columns)", type="text", default="Supplement, Dose"),
                 dict(name="rows", label="Row level names", type="text", default="OJ, VC"),
                 dict(name="cols", label="Column level names", type="text", default="0.5 mg, 1 mg, 2 mg"),
                 dict(name="posthoc", label="Multiple comparisons", type="select",
                      options=[["sidak", "Šidák"], ["tukey", "Tukey"], ["bonferroni", "Bonferroni"],
                               ["fisher", "Fisher's LSD"], ["none", "None"]], default="tukey"),
                 dict(name="compare", label="Compare", type="select",
                      options=[["cols_in_rows", "Column levels within each row"], ["rows_in_cols", "Row levels within each column"]],
                      default="rows_in_cols"),
                 ERR_FIELD],
         run=_long("Two-way ANOVA", 2,
                   lambda f, p: prism.two_way_anova(_two_way_grid(p), len(p.rep_names), *p.levels, tuple(p.factor_names),
                                                    f.get("posthoc", "tukey"), f.get("compare", "rows_in_cols"),
                                                    f.get("err", "sd")),
                   lambda f: prism.two_way_anova(_missing_matrix(f["data"]), _num(f["reps"]), _names(f.get("rows")),
                                                 _names(f.get("cols")), _factor_names(f.get("factors"), 2),
                                                 f.get("posthoc", "tukey"), f.get("compare", "rows_in_cols"),
                                                 f.get("err", "sd")))),
    dict(id="colstats", group="Advanced Analysis & Graphs", name="Column Statistics & Normality Tests",
         desc="N, mean, SD, SEM, 95% CI, median, quartiles, CV, geometric mean, skewness, kurtosis; Shapiro-Wilk, "
              "D'Agostino-Pearson and Anderson-Darling normality tests; bar and box-and-whisker graphs.",
         help="Paste one column per data set (blank cells allowed at the bottom). A heading row is fine.",
         fields=[dict(name="data", label="Data sets in columns", type="textarea", default=SAMPLE_PLANTGROWTH),
                 dict(name="names", label="Column names", type="text", default="Control, Treatment 1, Treatment 2"),
                 ERR_FIELD],
         run=lambda f: prism.column_stats(_ragged_cols(f["data"]), _names(f.get("names")), f.get("err", "sd"))),
    dict(id="grubbs", group="Advanced Analysis & Graphs", name="Outlier Test (Grubbs)",
         desc="Iterative two-sided Grubbs' test: G statistic, critical value and p for each step (p is the Bonferroni bound 2n·P(t > T), capped at 1; it matches R outliers::grubbs.test when p ≤ 0.5 and is exact below 0.05).",
         help="Paste the values of one sample in a single column (or row).",
         fields=[dict(name="data", label="Values", type="textarea", default="4.17\n5.58\n5.18\n6.11\n4.5\n4.61\n5.17\n4.53\n5.33\n9.85"),
                 dict(name="alpha", label="Significance level", type="select",
                      options=[["0.05", "0.05"], ["0.01", "0.01"]], default="0.05")],
         run=lambda f: _one_sample(f, "Grubbs' test", lambda x: prism.grubbs(x, float(f.get("alpha", 0.05))))),
    dict(id="fisher", group="Advanced Analysis & Graphs", name="Fisher's Exact Test (2 x 2)",
         desc="Exact two-sided P value, conditional odds ratio with exact 95% CI (as R's fisher.test), relative risk.",
         help="Paste the 2 × 2 table of counts: rows = groups, columns = outcomes (e.g. affected / not affected).",
         fields=[dict(name="data", label="2 × 2 counts", type="textarea", default="3\t1\n1\t3")],
         run=lambda f: prism.fisher_exact(parse_matrix(f["data"]))),
    dict(id="doseresp", group="Advanced Analysis & Graphs", name="Dose-Response Curve (4PL, EC50)",
         desc="Nonlinear regression: log(agonist) vs response, variable slope (four parameters). Best-fit values, "
              "EC50 with 95% CI, R², Sy.x and a fitted curve graph.",
         help="One row per concentration: the concentration first, then the replicate responses side by side "
              "(blank cells allowed). Use positive concentrations, or tick that X is already log10.",
         fields=[dict(name="data", label="Concentration, replicate responses ...", type="textarea", default=SAMPLE_RYEGRASS),
                 dict(name="xlog", label="X values", type="select",
                      options=[["0", "Concentrations (log10 will be taken)"], ["1", "Already log10"]], default="0")],
         run=lambda f: (lambda M: prism.dose_response(list(M[:, 0]), [list(r) for r in M[:, 1:]], f.get("xlog") == "1"))(
             _missing_matrix(f["data"]))),
    dict(id="survival", group="Advanced Analysis & Graphs", name="Survival Curves (Kaplan-Meier, Log-rank)",
         desc="Kaplan-Meier estimates with Greenwood SE, median survival, log-rank (Mantel-Cox) test, hazard ratio "
              "and survival-curve graph.",
         help="One row per subject: time, event (1 = event/death, 0 = censored), group name. A heading row is fine.",
         fields=[dict(name="data", label="Time, Event (1/0), Group", type="textarea", default=SAMPLE_AML)],
         run=lambda f: prism.survival(_survival_records(f["data"]))),
    # ------------------------------------------------ planning, simulation and 3D response surfaces
    dict(id="rsm", group="Planning, Simulation & 3D", name="Response Surface (3D) & Optimum Dose",
         desc="Second-order response surface for two factors (e.g. N and P rates): coefficients, ANOVA with lack of "
              "fit, stationary point (maximum / minimum / saddle), best dose within the tested range, economic "
              "optimum, and an interactive 3D surface with contour view.",
         help="One row per plot: level of factor 1, level of factor 2, observed response. Replicated plots are "
              "welcome (they allow the lack-of-fit test). Enter prices only if you want the economic optimum.",
         fields=[dict(name="data", label="Factor 1 level, Factor 2 level, Response", type="textarea", default=SAMPLE_HEADY),
                 dict(name="names", label="Factor names", type="text", default="Nitrogen, Phosphorus"),
                 dict(name="response", label="Response name", type="text", default="Corn yield"),
                 dict(name="price", label="Price per unit of response (optional)", type="text", default=""),
                 dict(name="costs", label="Cost per unit of factor 1, factor 2 (optional)", type="text", default="")],
         run=lambda f: rsm.response_surface(parse_matrix(f["data"]), _factor_names(f.get("names"), 2),
                                            (f.get("response") or "Response").strip(), _opt_num(f.get("price")),
                                            _two_nums(f.get("costs")))),
    dict(id="layout", group="Planning, Simulation & 3D", name="Field Layout & Randomization",
         desc="Randomize a trial before sowing: CRD, RBD, Latin square, split plot, factorial RBD or alpha lattice. Gives "
              "the field sketch, a coloured field map and a field book to download (Excel / CSV) — reproducible with the seed.",
         help="Type the treatment names separated by commas, the number of replications, and (for split plot or "
              "factorial) the factor B names. An alpha lattice needs a block size that divides the number of treatments. Leave the seed empty for a fresh randomization.",
         fields=[dict(name="design", label="Design", type="select",
                      options=[["rbd", "RBD"], ["crd", "CRD"], ["lsd", "Latin square"], ["split", "Split plot"],
                               ["factorial", "Factorial (RBD)"], ["alpha", "Alpha lattice"]], default="rbd"),
                 dict(name="names", label="Treatments (factor A / main plots)", type="text",
                      default="Control, Urea, DAP, NPK, FYM, Vermicompost"),
                 dict(name="sub", label="Factor B / sub-plot treatments (split plot and factorial)", type="text",
                      default="V1, V2, V3"),
                 dict(name="reps", label="Replications (blocks)", type="number", default="4"),
                 dict(name="k", label="Block size (alpha lattice)", type="number", default="3"),
                 dict(name="seed", label="Random seed (optional)", type="text", default="2026"),
                 dict(name="serp", label="CRD plot numbering", type="select",
                      options=[["1", "Serpentine (zig-zag)"], ["0", "Row by row"]], default="1")],
         run=lambda f: planning.field_layout(f.get("design", "rbd"), _names(f.get("names")) or [], _num(f.get("reps") or 0),
                                             _opt_num(f.get("seed"), int), _names(f.get("sub")), f.get("serp", "1") == "1",
                                             _num(f.get("k") or 0) if f.get("design") == "alpha" else None)),
    dict(id="power", group="Planning, Simulation & 3D", name="Replications & Power (simulation)",
         desc="How many replications do you need? Exact power of the ANOVA F test and the LSD (C.D.) test for a "
              "given C.V. and difference to detect, confirmed by Monte Carlo simulation of the whole trial.",
         help="Enter the number of treatments, the expected mean and C.V. (%) from earlier trials of the same crop, "
              "and the smallest difference worth detecting as a % of the mean.",
         fields=[dict(name="design", label="Design", type="select", options=[["rbd", "RBD"], ["crd", "CRD"]], default="rbd"),
                 dict(name="t", label="Number of treatments", type="number", default="6"),
                 dict(name="mean", label="Expected mean", type="number", default="45"),
                 dict(name="cv", label="Expected C.V. (%)", type="number", default="12"),
                 dict(name="diff", label="Difference to detect (% of mean)", type="number", default="20"),
                 dict(name="alpha", label="Significance level", type="select", options=[["0.05", "5%"], ["0.01", "1%"]],
                      default="0.05"),
                 dict(name="scenario", label="Scenario", type="select",
                      options=[["extremes", "Two treatments differ (conservative)"], ["one", "One treatment differs from all others"]],
                      default="extremes"),
                 dict(name="rmax", label="Largest number of replications to show", type="number", default="15"),
                 dict(name="sims", label="Simulated trials per replication level", type="number", default="2000"),
                 dict(name="seed", label="Random seed (optional)", type="text", default="1")],
         run=lambda f: planning.power_analysis(f.get("design", "rbd"), _num(f["t"]), _num(f["mean"], float), _num(f["cv"], float),
                                               _num(f["diff"], float), float(f.get("alpha", 0.05)), _num(f.get("rmax") or 10),
                                               _num(f.get("sims") or 2000), f.get("scenario", "extremes"),
                                               _opt_num(f.get("seed"), int))),
]

# the quick-paste multi-character CRD/RBD goes first in the designs group
MODULES.insert(next(i for i, m in enumerate(MODULES) if m["id"] == "crd"), dict(
    id="multichar", group="Experimental Designs", name="CRD / RBD — many characters (quick paste)",
    desc="Enter the number of treatments, replications and characters, then paste the raw Excel sheet — headings "
         "and treatment / replication columns included. The layout is identified automatically. Gives mean, SD, SE, "
         "t values, ANOVA, SE(m), SE(d), C.D. and C.V. for every character.",
    help="Paste the sheet as it is in Excel: e.g. columns Treatment, Replication, Character 1, Character 2 ... with "
         "one row per plot (any order), or one row per treatment with replications side by side. Headings are used "
         "as names.",
    raw=True,
    fields=[dict(name="data", label="Data from Excel (headings allowed)", type="textarea", default=SAMPLE_MULTI),
            dict(name="design", label="Design", type="select", options=[["crd", "CRD"], ["rbd", "RBD"]], default="rbd"),
            dict(name="t", label="Treatments", type="number", default="5"),
            dict(name="r", label="Replications", type="number", default="4"),
            dict(name="k", label="Characters", type="number", default="2"),
            dict(name="layout", label="Data layout", type="select",
                 options=[[k_, v_] for k_, v_ in multichar.LAYOUTS.items()], default="auto"),
            dict(name="chars", label="Character names", type="text", default=""),
            dict(name="names", label="Treatment names", type="text", default=""),
            METHOD_FIELD,
            dict(name="pairwise", label="Pairwise t-tests", type="select", options=[["0", "Hide"], ["1", "Show (with Holm-adjusted p)"]], default="0")],
    run=lambda f: multichar.multi_character(f["data"], *_counts(f), f.get("design", "crd"),
                                            f.get("layout", "auto"), _names(f.get("chars")), _names(f.get("names")),
                                            f.get("method", "lsd"), f.get("pairwise", "0") == "1")))

# thesis-set analyses: one row per plot with a Genotype column (Environment too for ENV_IDS)
THESIS_IDS = ("genparam", "gcorr", "path", "d2", "stability", "ammi", "gge", "pooled")
ENV_IDS = ("stability", "ammi", "gge", "pooled")
for m_ in MODULES:
    if m_["id"] in THESIS_IDS:
        m_["long"] = True
        m_["sheet"] = True
        cols = ("Genotype, Environment (or Location), Replication, then one column per character"
                if m_["id"] in ENV_IDS else "Genotype, Replication, then one column per character")
        m_["help"] = (m_.get("help") or m_["desc"]) + (
            f" Or paste the standard data sheet with one row per plot — {cols}, headings included; the characters "
            "and genotypes are then taken from the sheet.")

# modules that also read a sheet with one row per plot (factor / replication label columns, headings included)
LONG_IDS = ("crd", "rbd", "factorial", "split", "strip", "splitsplit", "missrbd", "oneway", "kruskal", "twoway", "friedman",
            "dunnett", "contrasts", "trend")
SEVERAL_CHARACTERS = (" Several characters (e.g. plant height and yield) in one go: paste one table per character, each "
                      "under a line with its name, with a blank line between the tables.")
SIDE_BY_SIDE = " Do not put the characters side by side — extra columns are read as more replications."
# analyses without the one-row-per-plot sheet that still take one block per character in the data box
BLOCK_HELP = {
    "lsd": SEVERAL_CHARACTERS + " The treatment letters box stays one grid, used for every character.",
    "misslsd": SEVERAL_CHARACTERS + " The treatment letters box stays one grid, used for every character.",
    "lxt": SEVERAL_CHARACTERS + " If you give the parents, paste one parents block per character in that box too, "
                                "in the same order." + SIDE_BY_SIDE,
    "diallel": SEVERAL_CHARACTERS + SIDE_BY_SIDE,
}
BLOCK_FIELDS = {"lxt": ("parents",)}
for m_ in MODULES:
    if m_["id"] in BLOCK_HELP:
        m_["blocks"] = True
        m_["block_fields"] = BLOCK_FIELDS.get(m_["id"], ())
        m_["help"] = (m_.get("help") or m_["desc"]) + BLOCK_HELP[m_["id"]]
    if m_["id"] in LONG_IDS:
        m_["long"] = True
        m_["help"] = (m_.get("help") or m_["desc"]) + SEVERAL_CHARACTERS + SIDE_BY_SIDE + (
            " Or paste the sheet as it is in Excel with one row per plot — factor columns, a replication column and "
            "one value column per character, headings included (labels written only on the first row of each group "
            "are fine); levels and names are then taken from the sheet.")

# Nitrogen x Variety in RBD, labels written once per group as in many field books (SAMPLE_FACT values)
SAMPLE_CONVERT = ("Nitrogen\tVariety\tReplication\tYield\tPlant height\n"
                  "N0\tV1\t1\t20\t85\n\t\t2\t22\t88\n\t\t3\t21\t86\n"
                  "\tV2\t1\t24\t90\n\t\t2\t25\t92\n\t\t3\t23\t89\n"
                  "\tV3\t1\t27\t95\n\t\t2\t26\t94\n\t\t3\t28\t97\n"
                  "N60\tV1\t1\t22\t91\n\t\t2\t23\t93\n\t\t3\t21\t90\n"
                  "\tV2\t1\t29\t99\n\t\t2\t30\t101\n\t\t3\t28\t98\n"
                  "\tV3\t1\t33\t104\n\t\t2\t31\t102\n\t\t3\t32\t105")

MODULES.insert(0, dict(
    id="convert", group="Data Sheet & Template", name="Convert data to template",
    action=["Convert", "Converting…", "convert"],         # run-button words: it converts, it does not analyse
    desc="Turn data in any usual layout into the standard data sheet — one row per plot: factor columns, "
         "Replication, then one column per character — and see it in the "
         "Prism grouped-table layout. Then open it in any analysis with one click, or download it as Excel.",
    help="Paste or upload your sheet as it is. One row per plot is read directly (labels written only on the first "
         "row of each group are fine). For a Prism grouped table give the "
         "replicates per cell; for characters side by side give the replications. Blocks separated by a blank row are "
         "separate characters. Download the blank template from the Template button.",
    raw=True,
    fields=[dict(name="data", label="Your data (any layout, headings allowed)", type="textarea", default=SAMPLE_CONVERT),
            dict(name="layout", label="Data layout", type="select",
                 options=[[k_, v_] for k_, v_ in convert.LAYOUTS.items()], default="auto"),
            dict(name="factors", label="Factor names", type="text", default=""),
            dict(name="reps", label="Replications", type="number",
                 default=""),
            dict(name="level_names", label="Level names", type="text", default=""),
            dict(name="chars", label="Character names", type="text", default="")],
    run=lambda f: convert.convert(f["data"], f.get("layout", "auto"), f.get("factors", ""),
                                  f.get("reps", ""), f.get("level_names", ""), f.get("chars", ""))))

# the same plots as SAMPLE_TRAITS, as the one-row-per-plot sheet (built from it, so the two never drift apart)
_TRAIT_BLOCKS = [[row.split("\t") for row in blk.split("\n")] for blk in SAMPLE_TRAITS.split("\n\n")]
SAMPLE_THESIS = ("Genotype\tReplication\tPlant height\tTillers\tYield\n"
                 + "\n".join(f"G{g + 1}\t{k + 1}\t" + "\t".join(blk[g][k] for blk in _TRAIT_BLOCKS)
                             for g in range(len(_TRAIT_BLOCKS[0])) for k in range(len(_TRAIT_BLOCKS[0][0]))))

MODULES.insert(1, dict(
    id="thesis", group="Plant Breeding & Genetics", name="Thesis set (one sheet)",
    desc="Paste the one-row-per-plot sheet once and get, one after another: ANOVA of every character with a summary "
         "table, genetic parameters, genotypic and phenotypic correlations and path analysis.",
    help="Paste the standard data sheet: a Genotype (or Treatment) column, a Replication column and one column per "
         "character, headings included. The dependent character for the path analysis is the last column unless you "
         "name another. Stability, pooled analysis over environments and D² read the same sheet in their own pages "
         "(with an Environment column for the first two).",
    raw=True,
    action=["Run the set", "Running…", "run"],
    fields=[dict(name="data", label="Standard data sheet (one row per plot)", type="textarea", default=SAMPLE_THESIS),
            dict(name="design", label="Design", type="select", options=[["rbd", "RBD"], ["crd", "CRD"]], default="rbd"),
            dict(name="dependent", label="Dependent character for path analysis (blank = last column)", type="text",
                 default=""),
            dict(name="intensity", label="Selection intensity", type="select",
                 options=[["5", "5% (k = 2.06)"], ["10", "10% (k = 1.76)"], ["1", "1% (k = 2.64)"]], default="5"),
            METHOD_FIELD],
    run=lambda f: thesis.thesis_set(f["data"], f.get("design", "rbd"), f.get("dependent", ""),
                                    _num(f.get("intensity", 5)), f.get("method", "lsd"))))

# ---- every analysis accepts a heading row and a label column in its data
# where the names box is filled from: the heading row (one column per group / variable) or the label column
# (one row per treatment / genotype); "header_x" skips the first heading (regression: Y, then the X columns)
NAMES_FROM = {"descriptive": "header", "corr": "header", "regression": "header_x", "crd": "header",
              "mannwhitney": "header", "wilcoxon": "header", "kruskal": "header", "pcorr": "header", "pca": "header",
              "oneway": "header", "colstats": "header",
              "rbd": "labels", "pooled": "labels", "missrbd": "labels", "friedman": "labels", "stability": "labels",
              "dunnett": "labels", "contrasts": "labels", "trend": "labels",
              "ammi": "labels", "gge": "labels"}
# these read text in the body themselves (entry names, group names) and skip their own heading row
OWN_HEADINGS = {"augmented", "lattice", "survival", "ancova", "repeated"}
# a first column of numbers under its own heading (Dose: 0, 40, 80) names the rows here
NUMBER_LABELS = {"dunnett", "contrasts", "trend"}
# every column is a group of measurements here, so whole numbers under "Treatment" are not row codes
COLUMN_GROUPS = {"t2", "tpaired", "mannwhitney", "wilcoxon", "oneway", "kruskal", "colstats"}
# rows are matched by their labels here, so an uploaded file keeps its label column
MATCH_LABELS = {"genparam", "gcorr", "path", "d2", "pooled", "stability", "ammi", "gge", "gma", "lxt", "factorial", "split", "strip",
                "splitsplit"}


def _is_label_field(fd):
    return fd["type"] == "textarea" and "label" in fd["label"].lower() and "number" not in fd["label"].lower()


def _text_blocks(text):
    """Pasted text split at blank lines: a list of blocks, each a list of its lines."""
    blocks, cur = [], []
    for line in str(text or "").replace("\r", "").split("\n"):
        if line.strip():
            cur.append(line)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    return blocks


def _character_blocks(text):
    """The blocks of a table pasted once per character with its label column: every block starts with a line holding only
    the character's name, or the blocks repeat the same heading row over the same row names. None for anything else, such as
    one sheet with blank rows in it."""
    blocks = _text_blocks(text)
    if len(blocks) < 2:
        return None
    if all(_character_name(b) and len(_split(b[1])) > 2 for b in blocks):
        return blocks
    names = [[_split(ln)[0].strip().lower() for ln in b[1:]] for b in blocks]
    head = [c.strip() for c in _split(blocks[0][0])]
    same = all(b[0].strip() == blocks[0][0].strip() and sorted(n) == sorted(names[0]) for b, n in zip(blocks, names))
    if same and len(head) > 2 and names[0] and all(names[0]) and len(set(names[0])) == len(names[0]) \
            and any(not _is_number(c) for c in head):
        return blocks
    return None


def _character_name(lines):
    """A block's own name: a first line holding one word or phrase and no numbers (e.g. 'Plant height')."""
    cells = [c.strip() for c in re.split(r"\t|,", lines[0]) if c.strip()]
    if len(cells) == 1 and len(lines) > 1:
        try:
            float(cells[0])
        except ValueError:
            return cells[0]
    return None


def _per_character(m, run_one, f, blocks):
    """Grid layout with one block per character (blank line between): each block is analysed as it would be on
    its own, and the reports are joined with one tab per character."""
    # other boxes that take one block per character too (Line x Tester parents), paired with the data blocks in order
    paired = {}
    for fd in m.get("block_fields", ()):
        if str(f.get(fd, "")).strip():
            other = _text_blocks(f[fd])
            if len(other) != len(blocks):
                label = next(x["label"] for x in m["fields"] if x["name"] == fd)
                raise ValueError(f"The data box has {len(blocks)} characters (blocks), but the '{label}' box has "
                                 f"{len(other)}. Paste one block per character there too, in the same order, or "
                                 "leave it empty.")
            paired[fd] = other
    names, parts = [], []
    for k, lines in enumerate(blocks, 1):
        name = _character_name(lines)
        body = lines[1:] if name else lines
        name = name or f"Character {k}"
        if name in names:
            name = f"{name} ({k})"
        names.append(name)
        fk = dict(f, data="\n".join(body))
        for fd, other in paired.items():
            ol = other[k - 1]
            fk[fd] = "\n".join(ol[1:] if _character_name(ol) else ol)
        try:
            parts.append(run_one(fk))
        except ValueError as e:
            raise ValueError(f"{name} (block {k} of {len(blocks)}): {e}") from e
    res = thesis.combine(parts, names, f"{parts[0].title} — {len(parts)} characters")
    res.sections.insert(0, {"type": "note", "heading": "Data", "text": (
        f"Read as {len(parts)} characters, one block each, separated by blank lines: {', '.join(names)}. "
        "Each character is analysed on its own, exactly as if pasted alone.")})
    return res


def _accept_headings(m, run):
    defaults_ = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}

    def wrapped(f):
        if m.get("blocks") or (m.get("long") and not m.get("sheet")):
            blocks = _character_blocks(f.get("data", "")) if m.get("long") else None
            if blocks:
                return _per_character(m, one, f, blocks)
            sheet = None
            if m.get("long"):
                try:
                    sheet = longform.parse(f.get("data", ""))
                except ValueError:
                    sheet = True
            blocks = _text_blocks(f.get("data", "")) if sheet is None else []
            if len(blocks) > 1:
                return _per_character(m, one, f, blocks)
        return one(f)

    def one(f):
        if m.get("sheet"):
            if thesis.is_sheet(f.get("data", "")) is not None:
                return run(f)
        elif m.get("long"):
            try:
                sheet = longform.parse(f.get("data", ""))
            except ValueError:
                sheet = True        # the module's own reading reports the problem
            if sheet is not None:
                return run(f)
        if m["id"] in ("ammi", "gge"):
            _check_gxe(f.get("data", ""))
        f = dict(f)
        found = None
        for fd in m["fields"]:
            if fd["type"] != "textarea" or _is_label_field(fd) or fd.get("as_typed") or not str(f.get(fd["name"], "")).strip():
                continue
            text, header, labels_ = strip_headings(f[fd["name"]], m["id"] in MATCH_LABELS, m["id"] in COLUMN_GROUPS)
            f[fd["name"]] = text
            f.setdefault("_labels", {})[fd["name"]] = labels_       # for analyses that match rows by name
            f.setdefault("_heads", {})[fd["name"]] = header        # for analyses that name the columns (environments)
            if fd["name"] == "data":
                found = (header, labels_)
        note = None
        if found and (found[0] or found[1]):
            header, labels_ = found
            kind = NAMES_FROM.get(m["id"])
            names = labels_ if kind == "labels" else (header[1:] if kind == "header_x" and header else header) \
                if kind else None
            names = [n for n in names or [] if n]
            what = " and ".join(w for w, x in (("heading row", header), ("label column", labels_)) if x)
            note = f"The {what} of the data {'was' if ' and ' not in what else 'were'} read as names, not as numbers."
            # names typed by the user win; the module's example names give way to the sheet's own
            if names and "names" in f and (not str(f["names"]).strip() or f["names"] == defaults_.get("names")):
                f["names"] = ", ".join(names)
                note += f" Names used: {', '.join(names[:8])}{' …' if len(names) > 8 else ''}."
        res = run(f)
        if note:
            res.sections.insert(0, {"type": "note", "heading": "Data", "text": note})
        return res
    return wrapped


def _finite_only(m, run):
    """Every analysis refuses an infinite or not-a-number value in its data and number boxes, before anything reads them."""
    def checked(f):
        for fd in m["fields"]:
            v = str(f.get(fd["name"], "") or "")
            if fd["type"] == "textarea":
                if not _is_label_field(fd):
                    reject_non_finite(v)
            elif fd["type"] == "number" and _is_number(v) and not np.isfinite(float(v)):
                raise ValueError(f"'{fd['label']}' contains '{v.strip()}', which is not a usable number. Enter an ordinary number.")
        return run(f)
    return checked


for m_ in MODULES:
    if m_["id"] in MATCH_LABELS:
        m_["match_labels"] = True
    if m_["id"] in OWN_HEADINGS | NUMBER_LABELS:
        m_["own_headings"] = True   # the page imports an uploaded file unchanged (no heading/label column cut)
    if not m_.get("raw") and m_["id"] not in OWN_HEADINGS and any(fd["type"] == "textarea" for fd in m_["fields"]):
        m_["run"] = _accept_headings(m_, m_["run"])
    if m_["id"] in NUMBER_LABELS:
        m_["run"] = (lambda run, word: lambda f: run(dict(f, data=_number_labels(f.get("data", ""), word))))(
            m_["run"], "Dose" if m_["id"] == "trend" else None)
    m_["run"] = _finite_only(m_, m_["run"])

BY_ID = {m["id"]: m for m in MODULES}

# messages Python itself writes (an empty number box, data that cannot be reshaped …) are put in plain words
_PY_NUMBER = re.compile(r"(?:invalid literal for int\(\) with base 10|could not convert string to float): '(.*)'")
_PY_SHAPE = ("cannot reshape", "could not broadcast", "shapes", "index", "too many values", "not enough values",
             "out of bounds", "division by zero", "singular matrix")


# analysis -> the missing-plot analysis that takes the same table layout (offered after an empty-cell error)
MISSING_PLOT_TARGET = {"rbd": "missrbd", "lsd": "misslsd"}
_EMPTY_CELL = re.compile(r"Cell [A-Z]+\d+ is empty\.")


def explain_error(m, fields: dict, e: Exception) -> str:
    """The message shown to the user for a failed analysis."""
    return explain_error_action(m, fields, e)[0]


def explain_error_action(m, fields: dict, e: Exception) -> tuple[str, dict | None]:
    """The message for a failed analysis plus an optional follow-up action, e.g. open the missing-plot analysis."""
    msg = _explain(m, fields, e)
    action = None
    target = MISSING_PLOT_TARGET.get(m.get("id"))
    if target and target in BY_ID and _EMPTY_CELL.match(msg):
        action = {"label": f"Open {BY_ID[target]['name']}", "module": target}
    return msg, action


def _explain(m, fields: dict, e: Exception) -> str:
    msg = str(e).strip()
    hit = _PY_NUMBER.search(msg)
    if hit:
        bad = hit.group(1).strip()
        small = [fd for fd in m["fields"] if fd["type"] in ("number", "text")]
        for fd in small:
            v = str(fields.get(fd["name"], "")).strip()
            if (not bad and not v and fd["type"] == "number") or (bad and bad in v):
                return (f"'{fd['label']}' is empty — enter a number there." if not bad else
                        f"'{fd['label']}' should hold numbers, but it contains '{bad}'.")
        return (f"A box that needs a number contains '{bad}'." if bad else "A box that needs a number is empty.") + \
            " Fill in every number box above the Analyse button."
    if "singular matrix" in msg.lower():
        return ("Some values carry the same information as others (for example a column repeated, or one level "
                "with identical values everywhere), so the calculation cannot be completed. Check the data for "
                "duplicated columns or rows.")
    # Python's own messages are short phrases; the analyses' messages are full sentences
    internal = isinstance(e, (IndexError, KeyError, ZeroDivisionError)) or \
        (len(msg) < 90 and any(s in msg.lower() for s in _PY_SHAPE))
    if internal:
        return ("The data does not have the layout this analysis expects, so it could not be read. "
                + (f"How to arrange it: {m['help']}" if m.get("help") else m.get("desc", "")))
    return msg


# Words people search with that are not in an analysis's name or description (audit U1). Search also matches the id.
_DESIGN_WORDS = "anova cd critical difference lsd dmrt duncan tukey sem sed cv"
KEYWORDS = {
    "convert": "convert reshape prism grouped table template wide long",
    "thesis": "thesis one sheet all analyses anova genetic parameters correlation path",
    "descriptive": "summary mean median sd standard deviation variance cv skewness kurtosis",
    "t1": "ttest t test student one sample", "t2": "ttest t test student independent unpaired welch",
    "tpaired": "ttest t test student paired before after", "chisq": "chi square chi2 contingency independence",
    "chigof": "chi square goodness of fit mendelian ratio segregation 9:3:3:1 3:1",
    "corr": "correlation pearson r coefficient", "regression": "regression linear trend slope intercept r2 prediction",
    "transform": "transformation arcsine angular square root log percentage",
    "multichar": _DESIGN_WORDS + " many characters crd rbd quick paste",
    "crd": _DESIGN_WORDS + " completely randomized randomised one factor", "rbd": _DESIGN_WORDS + " randomized block randomised complete rcbd rcb",
    "lsd": _DESIGN_WORDS + " latin square", "factorial": _DESIGN_WORDS + " factorial two factor three factor interaction",
    "split": _DESIGN_WORDS + " split plot main plot sub plot", "strip": _DESIGN_WORDS + " strip plot",
    "splitsplit": _DESIGN_WORDS + " split split plot", "pooled": _DESIGN_WORDS + " pooled years locations seasons combined multi location multilocation",
    "lattice": _DESIGN_WORDS + " alpha lattice design incomplete block pbib resolvable reml relative efficiency adjusted mean",
    "augmented": _DESIGN_WORDS + " augmented checks", "missrbd": _DESIGN_WORDS + " missing plot",
    "misslsd": _DESIGN_WORDS + " missing plot latin",
    "dunnett": "dunnett control check comparison many to one adjusted p critical difference crd rbd latin factorial",
    "contrasts": "contrast planned comparison orthogonal single degree of freedom group comparison linear combination",
    "trend": "trend dose response linear quadratic cubic orthogonal polynomial lack of fit nitrogen levels unequal spacing",
    "ancova": "ancova analysis of covariance covariate adjusted means equal slopes plant stand initial weight cd",
    "repeated": "repeated measures within subject time days after sowing mauchly sphericity greenhouse geisser huynh feldt split plot in time",
    "genparam": "heritability h2 gcv pcv genetic advance variability genetic parameters",
    "gcorr": "genotypic correlation phenotypic correlation",
    "path": "path coefficient direct indirect effects", "lxt": "line x tester lxt gca sca combining ability",
    "diallel": "diallel griffing gca sca combining ability", "stability": "stability eberhart russell gxe g x e gei genotype environment interaction multi environment",
    "ammi": "ammi gxe gei genotype environment interaction ipca biplot asv stability value gollob multi environment trial met",
    "gge": "gge biplot which won where mega environment polygon gxe genotype environment interaction multi environment trial met",
    "d2": "d2 mahalanobis tocher divergence cluster", "gma": "generation mean scaling test gene action",
    "mannwhitney": "mann whitney u test wilcoxon rank sum nonparametric",
    "wilcoxon": "wilcoxon signed rank nonparametric paired", "kruskal": "kruskal wallis h test nonparametric",
    "friedman": "friedman nonparametric blocks ranks", "pcorr": "partial correlation",
    "pca": "pca principal component analysis", "probit": "probit ld50 lc50 bioassay toxicity insecticide mortality",
    "oneway": "anova one way tukey bonferroni post hoc", "twoway": "anova two way interaction post hoc",
    "colstats": "column statistics normality descriptive", "grubbs": "outlier grubbs",
    "fisher": "fisher exact 2x2", "doseresp": "dose response ec50 ic50 logistic 4pl",
    "survival": "survival kaplan meier log rank", "rsm": "response surface optimum dose 3d",
    "layout": "field layout randomization randomisation plan alpha lattice", "power": "power sample size replications",
}


@functools.cache
def catalog():
    """Built once per process. Callers must treat the result as read-only."""
    out = []
    for m in MODULES:
        entry = {k: v for k, v in m.items() if k != "run"}
        entry["keywords"] = KEYWORDS.get(m["id"], "")
        entry["purpose"] = PURPOSE[m["id"]]
        entry["fields"] = [dict(fd, info=fd.get("info") or info_for(m, fd, NAMES_FROM.get(m["id"])),
                                **({"option_info": options_for(fd)} if fd["type"] == "select" else {}))
                           for fd in m["fields"]]
        out.append(entry)
    return out
