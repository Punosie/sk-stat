"""The standard data sheet: one row per plot — factor columns, a Replication column, then one column per
character (Prism's "indexed" layout). Read it, rebuild the grids the design modules use, and write it back out
in the OPSTAT (treatments x replications) and Prism grouped-table layouts. Label cells left blank under a group
heading (Excel merged cells, or a label typed only on the first row of its group) take the label above them."""
from __future__ import annotations

import itertools
import re
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .common import heading_row, is_label_heading

REP_WORDS = {"r", "rep", "reps", "repl", "replication", "replications", "replicate", "replicates", "replica", "replicas",
             "repetition", "repetitions", "repln", "replns", "rept", "block", "blocks", "blk", "blks"}
NAME_WORDS = {"treatment", "treatments", "treat", "trt", "trts", "variety", "varieties", "genotype", "genotypes", "entry",
              "entries", "line", "lines", "cultivar", "cultivars", "hybrid", "hybrids", "accession", "accessions",
              "germplasm", "combination", "combinations"}
SERIAL_WORDS = {"s", "sl", "sr", "serial", "sno", "slno", "srno", "plot", "plots"}
FILLER = {"no", "nos", "number", "code", "codes", "id", "name", "names"}
REP_CODE = re.compile(r"^(r|rep|replication|replicate|replica|b|block|blk)[\s._-]*\d+$", re.I)
MISSING = {"", "*", "na", "nan", "-", ".", "?"}


def _split(line: str) -> list[str]:
    if "\t" in line:
        return [c.strip() for c in line.split("\t")]
    if "," in line:
        return [c.strip() for c in line.split(",")]
    return line.split()


def _is_num(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def _col_letter(n: int) -> str:
    """1-based column number -> Excel letters (1 -> 'A', 27 -> 'AA')."""
    letters = ""
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def _words(h: str) -> set[str]:
    """Words of a heading without a bracketed remark and without No. / code / name; empty when it has a digit."""
    h = re.sub(r"\([^)]*\)", " ", str(h).lower())
    if re.search(r"\d", h):
        return set()
    # "RepNo", "BlockNo": the No is written together with the word
    words = (w[:-2] if w.endswith("no") and w[:-2] in REP_WORDS else w for w in re.findall(r"[a-z]+", h))
    return set(words) - FILLER


def is_rep_heading(h: str) -> bool:
    """'Replication', 'Rep.', 'Block No.' ... as whole words: not 'Reproductive tillers', and not 'R1' (a
    replication's own column in a grid)."""
    w = _words(h)
    return bool(w) and w <= REP_WORDS


def is_serial_heading(h: str) -> bool:
    """'S. No.', 'Sl. No.', 'Plot No.': numbers the rows. A bare 'S' is more likely sulphur."""
    w = _words(h)
    return bool(w) and w <= SERIAL_WORDS and (w != {"s"} or bool(re.search(r"no|number", str(h), re.I)))


def is_name_heading(h: str) -> bool:
    """'Treatment', 'Genotype', 'Entry No.' ...: the column names the treatments, even when it holds numbers."""
    w = _words(h)
    return not is_serial_heading(h) and (is_label_heading(h) or (bool(w) and w <= NAME_WORDS))


def _holds_rep_codes(h: str, cells: list[str]) -> bool:
    """R1, R2 ... or Block 1 ... in every cell. Under a heading with the same first letter ('Boron' with B1, B2 or 'Row
    spacing' with R1, R2) such codes are levels of that factor."""
    return bool(cells) and all(REP_CODE.match(c) and (not h or c[0].lower() != h.strip()[0].lower()) for c in cells)


def _repeats(cells: list[str]) -> bool:
    """At least two different values, each found more than once."""
    n = Counter(cells)
    return len(n) > 1 and min(n.values()) > 1


def _balanced(items: list, least: int = 2) -> bool:
    """Every item occurs equally often, at least `least` times."""
    n = set(Counter(items).values())
    return len(n) == 1 and n.pop() >= least


def _some(cells: list[str]) -> str:
    seen = list(dict.fromkeys(cells))
    return ", ".join(seen[:4]) + (" ..." if len(seen) > 4 else "")


def _natural(s):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(s))]


@dataclass
class Plots:
    factor_names: list[str]
    levels: list[list[str]]          # level labels of each factor, in order of first appearance
    rep_names: list[str]
    value_names: list[str]
    Y: np.ndarray                    # values x combinations (first factor slowest) x replications; NaN = missing
    filled: bool                     # blank label cells were filled from the row above
    side: bool = False               # read from one row per treatment with replications side by side

    @property
    def combos(self) -> list[str]:
        return [" × ".join(c) for c in itertools.product(*self.levels)]

    def single(self, i: int) -> Plots:
        """The same plots with only value column i."""
        return Plots(self.factor_names, self.levels, self.rep_names, [self.value_names[i]], self.Y[i:i + 1], self.filled,
                     self.side)

    def sheet(self) -> tuple[list[str], list[list[str]]]:
        """Columns and rows of the standard data sheet (every label written out; blank = missing)."""
        cols = self.factor_names + ["Replication"] + self.value_names
        rows = []
        for c, combo in enumerate(itertools.product(*self.levels)):
            for k, rep in enumerate(self.rep_names):
                vals = self.Y[:, c, k]
                if not np.isnan(vals).all():
                    rows.append(list(combo) + [rep] + ["" if np.isnan(v) else _fmt(v) for v in vals])
        return cols, rows

    def prism(self, i: int = 0) -> tuple[list[str], list[list[str]]]:
        """Prism grouped table for two factors: rows = first factor, columns = second factor x replicates."""
        a, b = self.levels
        r = len(self.rep_names)
        cols = [f"{self.factor_names[0]} \\ {self.factor_names[1]}"] + [f"{lb}: {k + 1}" for lb in b for k in range(r)]
        M = self.Y[i].reshape(len(a), len(b) * r)
        return cols, [[la] + [_cell(v) for v in row] for la, row in zip(a, M)]

    def describe(self) -> str:
        fac = ", ".join(f"{n} ({len(l)} levels)" for n, l in zip(self.factor_names, self.levels))
        if self.side:
            return (f"one row per treatment with the replications side by side — {fac}; "
                    f"{len(self.rep_names)} replications ({', '.join(self.rep_names)}); labels and headings used as names")
        return (f"one row per plot — factors {fac}; {len(self.rep_names)} replications; "
                f"value column{'s' if len(self.value_names) > 1 else ''} {', '.join(self.value_names)}"
                + ("; blank label cells filled from the row above" if self.filled else ""))

    def grid(self, what: str = "Data", complete: bool = True) -> np.ndarray:
        """Combinations x replications of the (single) value column."""
        if len(self.value_names) > 1:
            raise ValueError(f"{what}: the sheet has {len(self.value_names)} value columns "
                             f"({', '.join(self.value_names)}); this analysis takes one at a time here. "
                             "Paste one table per character (each under its name, a blank line between them) or use "
                             "'CRD / RBD — many characters' for several characters.")
        M = self.Y[0]
        if complete and np.isnan(M).any():
            i, j = map(int, np.argwhere(np.isnan(M))[0])
            raise ValueError(f"{what}: no value for {self.combos[i]}, replication {self.rep_names[j]}; "
                             "every combination needs every replication.")
        return M


def _fmt(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.10g}"


def _cell(v: float) -> str:
    return "*" if np.isnan(v) else _fmt(v)


def parse(text: str) -> Plots | None:
    """Return the plots if `text` is a long-format sheet with label columns, else None (a plain grid)."""
    numbered = [(n + 1, l) for n, l in enumerate(text.replace("\r", "").split("\n")) if l.strip()]
    lines = [l for _, l in numbered]
    line_no = [n for n, _ in numbered]          # the sheet row of each kept line (blank lines are skipped)
    if len(lines) < 3:
        return None
    rows = [_split(l) for l in lines]
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    header = None
    first = [c for c in rows[0] if c]
    if first and (not any(_is_num(c) for c in first)                    # words only, or "Trt, 1, 2, 3"
                  or heading_row(rows[0], rows[1:],
                                 lambda c: is_name_heading(c) or is_serial_heading(c) or is_rep_heading(c))):
        header, rows = rows[0], rows[1:]
    if len(rows) < 2:
        return None
    n_head = 1 if header is not None else 0
    head = header or [""] * width

    def cells(j):
        return [r[j] for r in rows if r[j].lower() not in MISSING]

    def numeric(j):
        return bool(cells(j)) and all(_is_num(c) for c in cells(j))

    def wordy(j):
        # a label column is mostly text; one stray word among numbers is a typo, not a label
        return bool(cells(j)) and sum(not _is_num(c) for c in cells(j)) > 0.5 * len(cells(j))

    def coded(j):
        """Numbers under a heading that names treatments or replications: whole-number codes, or repeated values."""
        c = cells(j)
        return bool(c) and all(_is_num(x) for x in c) and (all(re.fullmatch(r"\d+", x) for x in c)
                                                           or min(Counter(c).values()) > 1)

    used = [j for j in range(width) if any(r[j] for r in rows)]
    rep_col = next((j for j in used if is_rep_heading(head[j]) and (wordy(j) or coded(j))), None)
    known = [j for j in used if wordy(j) or j == rep_col
             or ((is_name_heading(head[j]) or is_serial_heading(head[j])) and coded(j)
                 and (j == used[0] or not _words(head[j]) <= {"sl", "sr"} or re.search(r"no|number", head[j], re.I)))]
    # a text column after the last numbers is a remark, not a label, when the labels stand left of the numbers
    while len(known) > 1 and known[-1] != rep_col and wordy(known[-1]) and known[-1] - known[-2] > 1 \
            and not any(numeric(j) for j in range(known[-1] + 1, width)):
        known.pop()
    if not known:
        return None
    # labels sit left of the values: everything up to the last label column (Replication in the standard sheet) is a
    # label, even numeric levels (0, 40, 80)
    last_label = known[-1]
    label_cols = [j for j in used if j <= last_label]
    # a mostly-numeric column right of the labels is data: a word in it is a typo to name, never a reason to drop the
    # whole column (it used to be left out silently, analysing fewer replications than were pasted)
    for j in range(last_label + 1, width):
        if j in used and not numeric(j) and not wordy(j):
            i, c = next((i, r[j]) for i, r in enumerate(rows) if r[j].lower() not in MISSING and not _is_num(r[j]))
            raise ValueError(f"Cell {_col_letter(j + 1)}{line_no[i + n_head]} contains '{c}', which is not a number. "
                             "Every value in the data must be a number: mark a missing plot with * or leave it blank, "
                             "and keep headings and labels in the first row and the label columns.")
    value_cols = [j for j in range(last_label + 1, width) if numeric(j)]
    if not value_cols:
        return None
    if rep_col is None and not any(wordy(j) for j in known):
        # "Treatment, Control" can also be two groups to compare: numbers are codes when they repeat or, with the
        # replications side by side, when they are numbered headings (R1, R2) or consecutive codes
        c = cells(last_label)
        if len(value_cols) == 1 or len(set(c)) < len(c):
            codes = 2 * len(set(c)) <= len(c)
        else:
            codes = all(re.search(r"\d", head[j]) for j in value_cols) or \
                sorted(map(float, c)) == list(range(int(min(map(float, c))), int(min(map(float, c))) + len(c)))
        if not codes:
            return None
    if rep_col is None:
        def single(j):
            """Without a Replication column, column j read as a factor would leave one value per combination."""
            others = [q for q in label_cols if q != j and not is_serial_heading(head[q])]
            combos = {tuple(r[q] for q in [*others, j]) for r in rows}
            return bool(others) and len(combos) == len(rows) and not all(REP_CODE.match(head[q]) for q in value_cols)
        rep_col = next((j for j in label_cols if _holds_rep_codes(head[j], [r[j] for r in rows if r[j]])
                        and (not head[j] or single(j))
                        and not (header is None and any(re.fullmatch(r"[aA]\d+", rows[0][q]) for q in label_cols))), None)
    # a serial or plot number next to a real label column numbers the rows; it is not a factor
    serial = [j for j in label_cols if j != rep_col and is_serial_heading(head[j])]
    if any(j != rep_col and j not in serial for j in label_cols):
        label_cols = [j for j in label_cols if j not in serial]

    filled = False
    for j in label_cols:
        prev = None
        for i, r in enumerate(rows):
            if r[j]:
                prev = r[j]
            elif prev is None:
                raise ValueError(f"Row {i + 1 + n_head}: the label column "
                                 f"'{head[j] or j + 1}' starts with a blank cell.")
            else:
                r[j] = prev
                filled = True

    def fits(cols, least=2):
        """Fully crossed, and no plot twice (without a Replication column: each combination equally often)."""
        combos = [tuple(r[j] for j in cols) for r in rows]
        n = int(np.prod([len({c[q] for c in combos}) for q in range(len(cols))]))
        if len(set(combos)) != n:
            return False
        if rep_col is not None:
            return len({(c, r[rep_col]) for c, r in zip(combos, rows)}) == len(rows)
        return _balanced(combos, least)

    factor_cols = [j for j in label_cols if j != rep_col]
    if not factor_cols and (rep_col is None or not _balanced([r[rep_col] for r in rows])):
        return None

    # numeric levels right of the last recognised label ("Rep, Variety, Nitrogen, Yield" with Nitrogen 0, 40, 80) are
    # factors only when the sheet cannot be read without them and is complete with them
    extra = []
    for j in value_cols[:-1]:
        if j != last_label + len(extra) + 1 or not _repeats(cells(j)) or len(cells(j)) < len(rows):
            break
        extra.append(j)
    if rep_col is not None and factor_cols == serial and any(fits(extra[:n]) for n in range(1, len(extra) + 1)):
        factor_cols = []                                 # "S. No., Rep, Nitrogen, Yield": still only a row number
    if rep_col is not None and extra and not (factor_cols and fits(factor_cols)) \
            and len({tuple(r[j] for j in [*factor_cols, rep_col]) for r in rows}) < len(rows):
        n = next((n for n in range(1, len(extra) + 1) if fits(factor_cols + extra[:n])), 0)
        factor_cols = factor_cols + extra[:n]
        value_cols = value_cols[n:]
    elif rep_col is None and factor_cols and extra and header is not None and fits(factor_cols):
        j = extra[0]
        if fits(factor_cols + [j], 1 if len(set(cells(j))) > 2 else 2) and all(re.fullmatch(r"\d+", c) for c in cells(j)):
            raise ValueError(f"The column '{head[j]}' could be a factor or replication (its values {_some(cells(j))} occur "
                             "equally often with every treatment) or a measured character. If it is a factor, put it "
                             "left of a column headed Replication; if it holds the replications, head it Replication.")
    unread = [head[j] for j in value_cols[:-1] if head[j]]
    hint = (f" If {' or '.join(repr(h) for h in unread[:3])} is a factor, put the factor columns left of the Replication "
            "column." if rep_col is not None and unread else "")
    if not factor_cols:
        if not extra:
            return None
        raise ValueError("No treatment or factor column was found next to the Replication column: each replication "
                         "has several rows." + hint)

    levels = []
    for j in factor_cols:
        seen = []
        for r in rows:
            if r[j] not in seen:
                seen.append(r[j])
        levels.append(seen)
    shape = [len(l) for l in levels]
    index = {}
    for i, r in enumerate(rows):
        idx = 0
        for j, lv in zip(factor_cols, levels):
            idx = idx * len(lv) + lv.index(r[j])
        index.setdefault(idx, []).append(i)
    n_combo = int(np.prod(shape))
    if len(index) != n_combo:
        missing = next(" × ".join(c) for k, c in enumerate(itertools.product(*levels)) if k not in index)
        guess = [head[j] for j in factor_cols if j not in known and head[j]]
        raise ValueError(f"The factors are not fully crossed: no plots for {missing}. "
                         f"Found {len(index)} of {n_combo} combinations."
                         + (f" If {' or '.join(repr(h) for h in guess[:3])} is a measured character, put it right of the "
                            "label columns." if guess else ""))
    factor_names = [head[j] or f"Factor {n + 1}" for n, j in enumerate(factor_cols)]
    if rep_col is None and len(value_cols) > 1 and all(len(v) == 1 for v in index.values()):
        # one row per combination with the replications side by side
        Y = np.array([[[float(rows[index[k][0]][j]) if rows[index[k][0]][j].lower() not in MISSING else np.nan
                        for j in value_cols] for k in range(n_combo)]])
        reps = [header[j] if header and header[j] else f"R{n + 1}" for n, j in enumerate(value_cols)]
        return Plots(factor_names, levels, reps, ["Value"], Y, filled, side=True)
    if rep_col is not None:
        rep_names = sorted({r[rep_col] for r in rows}, key=_natural)
    else:
        rep_names = [str(k + 1) for k in range(max(len(v) for v in index.values()))]
    Y = np.full((len(value_cols), n_combo, len(rep_names)), np.nan)
    for idx, members in index.items():
        for k, i in enumerate(members):
            rk = rep_names.index(rows[i][rep_col]) if rep_col is not None else k
            if not np.isnan(Y[:, idx, rk]).all():
                raise ValueError(f"Row {i + 1 + (header is not None)}: replication {rep_names[rk]} of "
                                 f"{' × '.join(rows[i][j] for j in factor_cols)} appears twice." + hint)
            Y[:, idx, rk] = [float(rows[i][j]) if rows[i][j].lower() not in MISSING else np.nan for j in value_cols]
    values = [header[j] if header and header[j] else f"Column {j + 1}" for j in value_cols]
    return Plots(factor_names, levels, rep_names, values, Y, filled)


_CODE_PART = r"([A-Za-z]+)\s*(\d+)"
_CODE_NEXT = re.compile(r"\s*(?:[x×X*:/_&+.,-]\s*)?" + _CODE_PART)


def _code_parts(label: str) -> list[tuple[str, str]] | None:
    """'V1S1N2', 'V1 x S1 x N2', 'V1-S1-N2' -> [('V', '1'), ('S', '1'), ('N', '2')]; None for anything else."""
    label = label.strip()
    m = re.match(_CODE_PART, label)
    parts = []
    while m:
        parts.append(m.groups())
        if m.end() == len(label):
            return parts
        m = _CODE_NEXT.match(label, m.end())
    return None


def split_codes(p: Plots, nfac: int | None = None, names: list[str] | None = None) -> Plots | None:
    """The factors behind a single column of run-together treatment codes (V1S1N1, V1S1N2, ...): one factor per part,
    levels in order of first appearance, the first factor changing slowest whatever the order of the rows. None when
    the labels are not such codes, are not fully crossed, or do not have nfac parts."""
    if len(p.factor_names) != 1:
        return None
    codes = [_code_parts(l) for l in p.levels[0]]
    if any(c is None for c in codes):
        return None
    letters = [a.upper() for a, _ in codes[0]]
    if len(letters) < 2 or (nfac is not None and len(letters) != nfac) or len(set(letters)) != len(letters) \
            or any([a.upper() for a, _ in c] != letters for c in codes):
        return None
    levels = [list(dict.fromkeys(c[f][1] for c in codes)) for f in range(len(letters))]
    where = {tuple(n for _, n in c): i for i, c in enumerate(codes)}
    grid = list(itertools.product(*levels))
    if min(map(len, levels)) < 2 or len(where) != len(codes) or len(grid) != len(codes) or any(g not in where for g in grid):
        return None
    heads = [a for a, _ in codes[0]]
    return Plots(list(names) if names and len(names) == len(heads) else heads,
                 [[f"{h}{n}" for n in lv] for h, lv in zip(heads, levels)],
                 p.rep_names, p.value_names, p.Y[:, [where[g] for g in grid], :], p.filled, p.side)
