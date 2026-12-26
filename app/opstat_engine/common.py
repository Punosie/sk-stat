"""Shared helpers: result builder, parsing, significance formatting."""
from __future__ import annotations

import contextvars
import math
import re
from collections.abc import Iterable
from typing import Any

import numpy as np
from scipy import stats

from .limits import check_cells, check_text_size


class Result:
    """A report made of ordered sections (tables and notes), serialisable to JSON."""

    def __init__(self, title: str):
        self.title = title
        self.sections: list[dict[str, Any]] = []
        self.use: dict[str, Any] | None = None    # data the UI can hand on to another analysis
        self.tabs: list[str] | None = None        # character names: the UI offers one tab per character

    def table(self, heading: str, columns: list[str], rows: Iterable[Iterable[Any]]):
        rows = [list(r) for r in rows]
        cols, shown, down = _show_p_values(list(columns), rows)
        self.sections.append({
            "type": "table",
            "heading": heading,
            "columns": cols,
            "rows": shown,
            **({"down": down} if down else {}),
            "_columns": list(columns),  # unrounded view for tests (with "_raw"); not sent to the browser
            "_raw": rows,           # unrounded values for tests; not sent to the browser
        })
        return self

    def raw_rows(self, heading: str):
        """Unrounded rows of the first table whose heading contains `heading`."""
        for s in self.sections:
            if s["type"] == "table" and heading.lower() in s["heading"].lower():
                return s["_raw"]
        raise KeyError(heading)

    def note(self, text: str, heading: str | None = None):
        self.sections.append({"type": "note", "heading": heading, "text": text})
        return self

    def chart(self, kind: str, title: str, spec: dict):
        """A graph the UI draws (bars, grouped, box, xy, step); spec holds plain numbers and labels."""
        self.sections.append({"type": "chart", "kind": kind, "title": title, "spec": spec})
        return self

    def data(self, key: str, value: Any):
        """Attach raw (unformatted) numbers for tests / downstream use."""
        self.sections.append({"type": "data", "key": key, "value": value})
        return self

    def raw(self, key: str):
        for s in self.sections:
            if s["type"] == "data" and s["key"] == key:
                return s["value"]
        raise KeyError(key)

    def to_dict(self):
        out = {
            "title": self.title,
            "sections": [{k: v for k, v in s.items() if k not in ("_raw", "_columns")} for s in self.sections if s["type"] != "data"],
        }
        if self.use:
            out["use"] = self.use
        if self.tabs:
            out["tabs"] = self.tabs
        return out


def fmt(v: Any, nd: int = 4):
    if v is None:
        return ""
    if isinstance(v, Cd) and v.ns:
        return "NS"
    if isinstance(v, (bool, np.bool_)):
        return "Yes" if v else "No"
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        if math.isnan(v) or math.isinf(v):
            return ""
        av = abs(v)
        if av == 0:
            return 0.0
        if av < 1e-4:
            return f"{v:.4e}"
        if av < 1:
            nd = max(nd, 3 - math.floor(math.log10(av)))  # at least 4 significant digits
        return round(float(v), nd)
    return v


def centred(Y: np.ndarray) -> np.ndarray:
    """Y minus its mean. Sums of squares do not change when a constant is taken off every value, but Σy² − CF loses
    digits when the values are large and close together (yields of 1,000,000 ± 3), so every ANOVA works on this."""
    Y = np.asarray(Y, float)
    return Y - np.nanmean(Y)


def clean_ss(ss: float, scale: float, raw: float = 0.0) -> float:
    """A sum of squares obtained by subtraction comes out as ±1e-13 when the true value is 0 (perfectly
    additive data); treat such rounding noise as 0 so square roots and F ratios stay meaningful. scale is the total
    SS; raw is the sum of y² of the data as entered: a value is stored to about 1 part in 1e16, so squared
    deviations of centred data carry a noise of about 1e-29 × Σy².
    The rule has no absolute floor, so data recorded in very small units are not mistaken for noise."""
    return 0.0 if abs(ss) <= max(1e-10 * abs(scale), 1e-29 * abs(raw)) else ss


class Cd(float):
    """A critical difference that remembers the F test it belongs to. It is an ordinary number for calculations and
    tests; the report shows NS when that F test is not significant at the level of the C.D. (thesis convention)."""

    def __new__(cls, value: float, p: float | None, alpha: float = 0.05):
        obj = super().__new__(cls, value)
        obj.ns = p is not None and not math.isnan(p) and p >= alpha
        return obj


CD_NOTE = ("Not significant: the F test of that effect is not significant at the level of the C.D. (5% or 1%), so "
           "no C.D. applies and the means are not separated. Report NS in place of the C.D.")


class Sig(str):
    """A significance mark ('**', '*', 'NS', ...) that remembers its p value, so the report can show the p value
    itself instead of the mark."""

    def __new__(cls, mark: str, p: float):
        obj = super().__new__(cls, mark)
        obj.p = p
        return obj


def sig_mark(p: float) -> str:
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return ""
    return Sig("**" if p < 0.01 else "*" if p < 0.05 else "NS", float(p))


_DEC_COMMA = re.compile(r"^\s*-?\d+,\d+\s*$")


def normalise_grid(text: str) -> str:
    """Tidy a pasted table before any analysis reads it:
    - European Excel: ';' between cells and a decimal comma ('1,5') become a tab and a decimal point;
    - tab-separated cells with a decimal comma (and no decimal points anywhere) get a decimal point, unless every such
      cell has exactly three digits after the comma (that is a thousands separator: '1,500');
    - columns that are empty in every row (a trailing tab on each line copied from Excel) are dropped.
    Text without line breaks (names, single numbers) is returned unchanged."""
    if "\n" not in text.strip():
        return text
    lines = text.replace("\r", "").split("\n")
    filled = [ln for ln in lines if ln.strip()]
    if "\t" not in text and sum(";" in ln for ln in filled) * 2 >= len(filled):
        lines = ["\t".join(c.strip().replace(",", ".") if _DEC_COMMA.match(c) else c.strip() for c in ln.split(";"))
                 if ln.strip() else ln for ln in lines]
    elif "\t" in text:
        cells = [c for ln in filled for c in ln.split("\t")]
        commas = [c.strip() for c in cells if _DEC_COMMA.match(c)]
        dotted = any(re.match(r"^\s*-?\d*\.\d+\s*$", c) for c in cells)
        if commas and not dotted and not all(len(c.split(",")[1]) == 3 for c in commas):
            lines = ["\t".join(c.replace(",", ".") if _DEC_COMMA.match(c) else c for c in ln.split("\t"))
                     for ln in lines]
    if any("\t" in ln for ln in lines):
        split = [ln.split("\t") if ln.strip() else None for ln in lines]
        last = max((max((j for j, c in enumerate(r) if c.strip()), default=-1) for r in split if r), default=-1)
        lines = ["\t".join(r[:last + 1]) if r is not None and len(r) > last + 1 else ln
                 for r, ln in zip(split, lines)]
    return "\n".join(lines)


def holm(pvals: list[float | None]) -> list[float | None]:
    """Holm's step-down adjusted p values (family-wise error), in the input order; None entries are skipped."""
    idx = [i for i, p in enumerate(pvals) if p is not None and not math.isnan(p)]
    m = len(idx)
    out: list[float | None] = [None] * len(pvals)
    running = 0.0
    for rank, i in enumerate(sorted(idx, key=lambda i: pvals[i])):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        out[i] = running
    return out


def fmt_p(p: Any):
    """p values as read in a thesis: '< 0.0001' below 0.0001, otherwise four decimals."""
    if p is None or isinstance(p, str) or (isinstance(p, float) and (math.isnan(p) or math.isinf(p))):
        return "" if p is None or not isinstance(p, str) else p
    p = float(p)
    return "< 0.0001" if p < 0.0001 else round(p, 4)


def p_text(p: float) -> str:
    """A p value inside running text: four decimals, or "< 0.0001" below that (same rule as fmt_p)."""
    p = float(p)
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def p_words(p: float) -> str:
    """'p = 0.0123' or 'p < 0.0001'."""
    t = p_text(p)
    return f"p {t}" if t.startswith("<") else f"p = {t}"


def is_p_column(name: str) -> bool:
    """The analyses write 'p'; a capital P alone is phosphorus, a variable of the user."""
    n = str(name).strip()
    if n == "P":
        return False
    n = n.lower()
    return n in ("p", "p value") or n.startswith(("p-value", "p value", "p (", "adjusted p"))


def _is_sig_column(name: str) -> bool:
    n = str(name).strip().lower()
    return n.startswith(("sig.", "summary"))


def _show_p_values(columns: list[str], rows: list[list[Any]]):
    """Displayed table: p-value columns as '< 0.0001' / 0.0123; a significance-mark column is dropped when a p-value
    column already shows the same p values, otherwise its marks are replaced by the p values."""
    def within_0_1(j):              # a variable the user called p holds other values
        return all(-1e-9 <= r[j] <= 1 + 1e-9 for r in rows if j < len(r) and isinstance(r[j], (int, float, np.floating))
                   and not math.isnan(r[j]))
    p_cols = [j for j, c in enumerate(columns) if is_p_column(c) and within_0_1(j)]
    drop, rename = set(), {}
    for j, c in enumerate(columns):
        if not _is_sig_column(c):
            continue
        marked = [(r, r[j]) for r in rows if j < len(r) and isinstance(r[j], Sig)]
        if not marked:
            continue

        def shows_same_p(q, marked=marked):
            return all(q < len(r) and isinstance(r[q], (int, float, np.floating)) and math.isclose(r[q], m.p, rel_tol=1e-9)
                       for r, m in marked)
        if any(shows_same_p(q) for q in p_cols):
            drop.add(j)
        else:      # 'Sig.' -> 'p-value', 'Sig. of r_p' -> 'p (r_p)', 'Sig. (partial)' -> 'p (partial)'
            inner = str(c).strip()[4:].strip() if str(c).lower().startswith("sig.") else ""
            inner = inner[3:].strip() if inner.lower().startswith("of ") else inner.strip("() ")
            name = f"p ({inner})" if inner else "p-value"
            if name in columns or name in rename.values():      # e.g. 'Simple r', 'Sig.' next to a p-value column
                name = f"p ({columns[j - 1]})" if j else name
            rename[j] = name
    cols = [rename.get(j, c) for j, c in enumerate(columns) if j not in drop]
    shown = []
    down: dict[str, list[list[int]]] = {}
    for r in rows:
        out = []
        for j, v in enumerate(r):
            if j in drop:
                continue
            if isinstance(v, Sig) and j in rename:
                out.append(fmt_p(v.p))
            elif j in p_cols and isinstance(v, (int, float, np.floating)) and not isinstance(v, bool):
                out.append(fmt_p(v))
            else:
                out.append(fmt(v))
                for d in _rounds_down(v, out[-1]):
                    down.setdefault(str(d), []).append([len(shown), len(out) - 1])
        shown.append(out)
    return cols, shown, down


def _rounds_down(v: Any, shown: Any) -> list[int]:
    """The page can show 2 or 3 decimals, made from the 4 it is sent. A value sent as 1.2350 may be 1.23496, which is
    1.23 and not 1.24: these are the decimals (2, 3) at which a final 5 in the sent value must be rounded down."""
    if not isinstance(shown, float) or not isinstance(v, (float, np.floating)):
        return []
    text = repr(shown)
    if "e" in text or not text.endswith("5"):
        return []
    d = len(text.partition(".")[2]) - 1
    a = abs(float(v))
    below = abs(shown) - a > 1e-9 * max(a, 1e-4)        # a true tie keeps rounding up
    return [d] if d in (2, 3) and below else []


def f_test(ms_effect: float, ms_error: float, df_effect: int, df_error: int):
    if ms_error <= 0 or df_error <= 0 or df_effect <= 0:
        return float("nan"), float("nan")
    f = ms_effect / ms_error
    p = float(stats.f.sf(f, df_effect, df_error))
    return f, p


def t_crit(alpha: float, df: float) -> float:
    return float(stats.t.ppf(1 - alpha / 2, df))


# Rows and columns removed in front of the numbers (a heading row, a label column) by strip_headings, so that cell
# names in messages point at the cell as the user pasted it. Set per request; analyses that strip nothing leave (0, 0).
CELL_OFFSET: contextvars.ContextVar[tuple[int, int]] = contextvars.ContextVar("cell_offset", default=(0, 0))


def cell_ref(row: int, col: int) -> str:
    """Excel-style cell name for a 1-based row and column of the pasted data: (3, 2) -> 'B3'."""
    dr, dc = CELL_OFFSET.get()
    row, col = row + dr, col + dc
    letters = ""
    while col > 0:
        col, rem = divmod(col - 1, 26)
        letters = chr(65 + rem) + letters
    return f"{letters}{row}"


def to_number(c: str, row: int, col: int) -> float:
    try:
        v = float(c)
    except ValueError:
        raise ValueError(f"Cell {cell_ref(row, col)} contains '{c}', which is not a number. Every value in the data "
                         "must be a number: mark a missing plot with * or leave it blank, and keep headings and "
                         "labels in the first row and first column only.") from None
    if not math.isfinite(v):
        raise ValueError(f"Cell {cell_ref(row, col)} contains '{c}', which is not a usable number (infinite, or too "
                         "large to calculate with). Check that cell; mark a missing plot with * or leave it blank.")
    return v


_MAYBE_INFINITE = re.compile(r"inf|nan|e\+?\d{3}|\d{300}", re.I)


def reject_non_finite(text: str) -> None:
    """Stop at a cell Python would read as infinite or not-a-number ('inf', '-nan', '1e400'), naming it as pasted. The
    marks for a missing value (nan, NA, * ...) are left to the analysis. A word such as 'Inf' in a column of names is a
    name."""
    if not _MAYBE_INFINITE.search(text):
        return
    rows = [[c.strip() for c in re.split(r"[\t;]" if re.search(r"[\t;]", ln) else ",", ln)] if re.search(r"[\t;,]", ln)
            else ln.split() for ln in text.replace("\r", "").split("\n")]

    def value(c):
        try:
            return float(c)
        except ValueError:
            return None
    for i, row in enumerate(rows, 1):
        for j, c in enumerate(row):
            v = value(c)
            if v is None or math.isfinite(v) or c.lower() in MISSING_MARKS:
                continue
            others = [r[j] for r in rows[1:] if j < len(r) and r[j].lower() not in MISSING_MARKS]
            words = sum(value(x) is None for x in others)
            numbers = sum(value(x) is not None and math.isfinite(value(x)) for x in others)
            # entry codes such as 12E405 read as infinite numbers: a column of words or of such codes holds names
            codes = re.fullmatch(r"\d+E\d+", c) and not numbers and any(others)
            if words <= numbers and not codes:
                col, n = "", j + 1
                while n > 0:
                    n, rem = divmod(n - 1, 26)
                    col = chr(65 + rem) + col
                raise ValueError(f"Cell {col}{i} contains '{c}', which is not a usable number (infinite, or too large to "
                                 "calculate with). Check that cell; mark a missing plot with * or leave it blank.")


def parse_matrix(text: str, allow_ragged: bool = False) -> list[list[float]]:
    """Parse text pasted from Excel (tabs, commas, or spaces). Blank cells allowed
    only when allow_ragged=True (used for CRD with unequal replication)."""
    check_text_size(text)
    rows: list[list[float]] = []
    n_cells = 0
    for i, line in enumerate(text.strip("\r\n").splitlines(), 1):
        if not line.strip():
            continue
        if "\t" in line:
            cells = line.split("\t")
        elif "," in line:
            cells = line.split(",")
        else:
            cells = line.split()
        vals = []
        for j, c in enumerate(cells, 1):
            c = c.strip()
            if c == "" or c.lower() in MISSING_MARKS:
                if allow_ragged:
                    continue
                shown = "is empty" if c == "" else f"is marked missing ('{c}')"
                raise ValueError(f"Cell {cell_ref(i, j)} {shown}. Every cell of this table needs a value. If a plot is "
                                 "missing, use the 'with missing plots' analysis or CRD (unequal replication).")
            vals.append(to_number(c, i, j))
        if vals:
            rows.append(vals)
            n_cells += len(vals)
            check_cells(n_cells)
    if not rows:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    if not allow_ragged and len({len(r) for r in rows}) != 1:
        counts = [len(r) for r in rows]
        usual = max(set(counts), key=counts.count)
        if counts.count(usual) * 2 > len(counts):               # a clear majority: name the first row that differs
            bad = next(i for i, n in enumerate(counts, 1) if n != usual)
            raise ValueError(f"Row {bad + CELL_OFFSET.get()[0]} has {counts[bad - 1]} values but most rows have "
                             f"{usual}. Every row needs the same number of values (one per column); check for a "
                             "missing or extra cell in that row.")
        shown = ", ".join(f"row {i + CELL_OFFSET.get()[0]}: {n}" for i, n in enumerate(counts[:8], 1))
        raise ValueError(f"The rows have different numbers of values ({shown}{' ...' if len(counts) > 8 else ''}). "
                         "Every row needs the same number of values (one per column).")
    return rows


def parse_blocks(text: str) -> list[list[list[float]]]:
    """Split pasted text into several matrices separated by blank lines."""
    check_text_size(text)
    blocks, cur = [], []
    for line in text.strip().splitlines():
        if line.strip() == "":
            if cur:
                blocks.append(parse_matrix("\n".join(cur)))
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append(parse_matrix("\n".join(cur)))
    if not blocks:
        raise ValueError("No numbers found in the data box. Paste the table from Excel, or use Upload file.")
    return blocks


LABEL_KIND = {"T": "treatments", "G": "genotypes", "Var": "variables", "X": "variables", "Trait": "characters",
              "Character ": "characters", "L": "lines", "P": "parents", "Group ": "groups", "Column ": "columns"}


def labels(prefix: str, n: int, given: list[str] | None = None) -> list[str]:
    """n names: the ones given, or prefix1, prefix2 ... when none are given. A list of the wrong length is an error
    rather than silently replaced, so the results never carry names the user did not mean (or lose the ones they
    typed)."""
    if not given:
        return [f"{prefix}{i + 1}" for i in range(n)]
    if len(given) != n:
        kind = LABEL_KIND.get(prefix, "items")
        shown = ", ".join(given[:6]) + (" ..." if len(given) > 6 else "")
        raise ValueError(f"{len(given)} names were given ({shown}) but the data has {n} {kind}. Give one name per "
                         f"{kind[:-1] if kind.endswith('s') else kind}, separated by commas, or leave the names box "
                         "empty to use " + f"{prefix.strip()}1, {prefix.strip()}2 ...")
    return list(given)


MISSING_MARKS = {"", "*", "na", "nan", "-", ".", "?"}


# headings of a column that names the rows, so that whole-number codes (1, 2, 3 ...) under it are names, not data
_LABEL_HEAD = re.compile(r"^(treatments?|trts?|tr|genotypes?|gen|variet(y|ies)|var|entry|entries|cultivars?|hybrids?|"
                         r"accessions?|combinations?|treatment combinations?|s\.?\s*(no|number)\.?|(sl|sr|serial)\.?\s*(no|number)?\.?)"
                         r"(\s*(no|number|code|id)\.?)?$", re.I)


def is_label_heading(h: str) -> bool:
    """'Treatment', 'Genotype', 'Entry No.', 'S. No.' ...: a column under this heading names the rows."""
    return bool(_LABEL_HEAD.match(str(h).strip()))


def heading_row(row: list[str], body: list[list[str]], known=is_label_heading) -> bool:
    """Is a first row that holds numbers a heading ("Trt, 1, 2, 3") or the first treatment ("Hybrid, 50, 52, 51")? The
    word alone cannot tell, so the row has to give other evidence. known(cell) recognises a heading word."""
    cells = [c.strip() for c in row]
    if not cells or _numeric_cell(cells[0]):
        return False
    if "\\" in cells[0] or sum(known(c) for c in cells) > 1:
        return True
    for j, c in enumerate(cells):                        # "Treatment" over 1, 2, 3
        col = [r[j].strip() for r in body if j < len(r) and r[j].strip()]
        if known(c) and col and all(_numeric_cell(x) for x in col):
            return True
    nums = [float(c) for c in cells if c.lower() not in MISSING_MARKS and _numeric_cell(c)]
    if len(nums) < 2:
        return False
    if nums == list(range(1, len(nums) + 1)) \
            or (1900 <= nums[0] <= 2100 and nums == [nums[0] + i for i in range(len(nums))]):
        return True                                      # replication numbers, or years
    levels = sorted(set(nums))
    each = len(nums) // len(levels)
    if len(levels) > 1 and each > 1 and nums == [v for v in levels for _ in range(each)]:
        return True                                      # doses with replicates: 0, 0, 40, 40
    # "Dose, 0, 40, 80" over V1, V2, V3: equal steps, and the corner is not a code like the names below it
    steps = {round(b - a, 9) for a, b in zip(nums, nums[1:])}
    names = [r[0] for r in body if r and r[0].strip()]
    return len(nums) > 2 and len(steps) == 1 and steps.pop() > 0 and not re.search(r"\d", cells[0]) \
        and bool(names) and all(re.search(r"\d", n) for n in names)


def _codes(cells: list[str]) -> bool:
    """Distinct whole numbers: row codes rather than measurements."""
    return len(cells) > 1 and all(re.fullmatch(r"\d+", c) for c in cells) and len(set(cells)) == len(cells)


def _row_codes(cells: list[str], heads: list[str]) -> bool:
    """Two groups headed "Treatment, Control" hold measurements, not codes: codes run on (1, 2, 3 or 101, 102) or stand
    beside numbered headings (R1, R2 or 1, 2)."""
    nums = sorted(map(int, cells))
    return nums == list(range(nums[0], nums[0] + len(nums))) or all(re.search(r"\d", h) for h in heads)


def _same_order(first: list[str], other: list[str], what: str, block: int) -> list[int] | None:
    """Positions that put `other` in the order of `first`; None when nothing has to move. Blocks are paired row by
    row, so names that do not match are an error instead of a silent mix-up."""
    a, b = ([re.sub(r"\s+", " ", x).strip().lower() for x in names] for names in (first, other))
    if a == b or not all(a) or not all(b):
        return None
    if len(set(a)) == len(a) and sorted(a) == sorted(b):
        return [b.index(x) for x in a]
    i = next((i for i, x in enumerate(b) if x not in a), None)
    odd = f"'{other[i]}' is not in block 1" if i is not None else "some names are repeated or missing"
    raise ValueError(f"Block {block} does not have the same {what} names as block 1 ({odd}). The blocks are matched by "
                     f"name, so every block needs the same {what}s; check the spelling of the names.")


def _numeric_cell(c: str) -> bool:
    c = c.strip()
    if c.lower() in MISSING_MARKS:
        return True
    try:
        float(c)
        return True
    except ValueError:
        return False


def strip_headings(text: str, pair: bool = True, groups: bool = False) -> tuple[str, list[str] | None, list[str] | None]:
    """Remove a heading row and a label column from pasted data, block by block (blocks are separated by blank
    rows). Returns the numbers-only text, the heading cells over the value columns and the row labels, both taken
    from the first block. Later blocks are put in the row and column order of the first block by their names.
    pair=False: the analysis reads one plain table, so a blank row in it is only a spacer. groups=True: every column is
    a group to compare, so whole numbers under "Treatment" are measurements; only a serial number is taken out."""
    def split(line):
        return line.split("\t") if "\t" in line else line.split(",") if "," in line else line.split()

    sep = "\t" if "\t" in text else "," if "," in text else " "
    blocks, cur = [], []
    for line in text.replace("\r", "").split("\n"):
        if line.strip():
            cur.append([c.strip() for c in split(line)])
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    out, header, labels_ = [], None, None
    for b, rows in enumerate(blocks):
        # rows keep their own cells (blank trailing cells can mean missing values)
        body = rows[1:] if len(rows) > 1 else rows
        lab = max(len(r) for r in rows) > 1 and any(r[0] for r in body) \
            and all(not _numeric_cell(r[0]) for r in body if r[0])
        first = 1 if lab else 0
        head = None
        if len(rows) > 1 and (any(not _numeric_cell(c) for c in rows[0][first:])
                              or heading_row(rows[0], rows[1:])):     # "Trt, 1, 2, 3"
            head, rows = rows[0], rows[1:]
        if not lab and head and len(head) > 1 and is_label_heading(head[0]) and _codes([r[0] for r in rows]) \
                and (re.match(r"s", head[0].strip(), re.I) if groups else _row_codes([r[0] for r in rows], head[1:])):
            lab, first = True, 1                 # numeric codes under "Treatment", "S. No." ... name the rows
        if b == 0:
            header = list(head[first:]) if head else None
            labels_ = [r[0] for r in rows] if lab else None
            CELL_OFFSET.set((1 if head else 0, first))
        elif not pair:
            labels_ = labels_ + [r[0] for r in rows] if lab and labels_ else labels_
        else:
            move = _same_order(labels_, [r[0] for r in rows], "row", b + 1) if lab and labels_ else None
            if move:
                rows = [rows[i] for i in move]
            width = {len(r) for r in rows}
            if head and header and len(width) == 1 and len(head) == width.pop() and len(head) - first == len(header) \
                    and sorted(head[first:]) == sorted(header) and len(set(header)) == len(header):
                cols = [first + head[first:].index(h) for h in header]
                rows = [r[:first] + [r[j] for j in cols] for r in rows]
        out.append("\n".join(sep.join(r[first:]) for r in rows))
    return "\n\n".join(out), header, labels_
