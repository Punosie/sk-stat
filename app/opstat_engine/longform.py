"""The standard data sheet: one row per plot — factor columns, a Replication column, then one column per
character (Prism's "indexed" layout). Read it, rebuild the grids the design modules use, and write it back out
in the OPSTAT (treatments x replications) and Prism grouped-table layouts. Label cells left blank under a group
heading (Excel merged cells, or a label typed only on the first row of its group) take the label above them."""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass

import numpy as np

REP_WORDS = ("rep", "replication", "replicate", "replica", "block", "blk", "r")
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


def _is_rep_heading(h: str) -> bool:
    """'Replication', 'Rep.', 'Block' ... but not 'R1' (a replication's own column in a grid)."""
    if re.search(r"\d", h):
        return False
    h = re.sub(r"[^a-z]", "", h.lower())
    return h in REP_WORDS or any(h.startswith(w) for w in REP_WORDS if len(w) > 2)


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
    if first and not any(_is_num(c) for c in first):
        header, rows = rows[0], rows[1:]
    if len(rows) < 2:
        return None

    def numeric(j):
        cells = [r[j] for r in rows if r[j].lower() not in MISSING]
        return bool(cells) and all(_is_num(c) for c in cells)

    used = [j for j in range(width) if any(r[j] for r in rows)]
    rep_head = next((j for j in used if header and _is_rep_heading(header[j])), None)
    def wordy(j):
        # a label column is mostly text; one stray word among numbers is a typo, not a label
        cells = [r[j] for r in rows if r[j].lower() not in MISSING]
        return bool(cells) and sum(not _is_num(c) for c in cells) > 0.5 * len(cells)

    text_cols = [j for j in used if wordy(j)]
    if rep_head is not None and rep_head > 0:
        # standard sheet: everything up to the Replication column is a label, even numeric levels (0, 40, 80)
        last_label = rep_head
    elif text_cols:
        # labels sit left of the values: numeric codes left of the last text column are labels too
        last_label = max(text_cols)
    else:
        return None
    label_cols = [j for j in used if j <= last_label]
    # a mostly-numeric column right of the labels is data: a word in it is a typo to name, never a reason to drop the
    # whole column (it used to be left out silently, analysing fewer replications than were pasted)
    body0 = 1 if header is not None else 0
    for j in range(last_label + 1, width):
        if j in used and not numeric(j) and not wordy(j):
            i, c = next((i, r[j]) for i, r in enumerate(rows) if r[j].lower() not in MISSING and not _is_num(r[j]))
            raise ValueError(f"Cell {_col_letter(j + 1)}{line_no[i + body0]} contains '{c}', which is not a number. "
                             "Every value in the data must be a number: mark a missing plot with * or leave it blank, "
                             "and keep headings and labels in the first row and the label columns.")
    value_cols = [j for j in range(last_label + 1, width) if numeric(j)]
    if not value_cols:
        return None

    filled = False
    for j in label_cols:
        prev = None
        for i, r in enumerate(rows):
            if r[j]:
                prev = r[j]
            elif prev is None:
                raise ValueError(f"Row {i + 1 + (header is not None)}: the label column "
                                 f"'{header[j] if header else j + 1}' starts with a blank cell.")
            else:
                r[j] = prev
                filled = True

    rep_col = next((j for j in label_cols if header and _is_rep_heading(header[j])), None)
    if rep_col is None:
        rep_col = next((j for j in label_cols if all(REP_CODE.match(r[j]) for r in rows)), None)
    factor_cols = [j for j in label_cols if j != rep_col]
    if not factor_cols:
        return None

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
        raise ValueError(f"The factors are not fully crossed: no plots for {missing}. "
                         f"Found {len(index)} of {n_combo} combinations.")
    factor_names = [header[j] if header and header[j] else f"Factor {n + 1}" for n, j in enumerate(factor_cols)]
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
                                 f"{' × '.join(rows[i][j] for j in factor_cols)} appears twice.")
            Y[:, idx, rk] = [float(rows[i][j]) if rows[i][j].lower() not in MISSING else np.nan for j in value_cols]
    values = [header[j] if header and header[j] else f"Column {j + 1}" for j in value_cols]
    return Plots(factor_names, levels, rep_names, values, Y, filled)
