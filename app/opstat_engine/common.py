"""Shared helpers: result builder, parsing, significance formatting."""
from __future__ import annotations

import math
from typing import Any, Iterable

import numpy as np
from scipy import stats


class Result:
    """A report made of ordered sections (tables and notes), serialisable to JSON."""

    def __init__(self, title: str):
        self.title = title
        self.sections: list[dict[str, Any]] = []

    def table(self, heading: str, columns: list[str], rows: Iterable[Iterable[Any]]):
        rows = [list(r) for r in rows]
        self.sections.append({
            "type": "table",
            "heading": heading,
            "columns": list(columns),
            "rows": [[fmt(v) for v in r] for r in rows],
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
        return {
            "title": self.title,
            "sections": [{k: v for k, v in s.items() if k != "_raw"} for s in self.sections if s["type"] != "data"],
        }


def fmt(v: Any, nd: int = 4):
    if v is None:
        return ""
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
        if av >= 1e7:
            return round(float(v), 2)  # sums of squares of yield data: keep every integer digit
        if av < 1:
            nd = max(nd, 3 - math.floor(math.log10(av)))  # at least 4 significant digits
        return round(float(v), nd)
    return v


def clean_ss(ss: float, scale: float) -> float:
    """A sum of squares obtained by subtraction comes out as ±1e-13 when the true value is 0 (perfectly
    additive data); treat such rounding noise as 0 so square roots and F ratios stay meaningful."""
    return 0.0 if abs(ss) <= 1e-10 * max(abs(scale), 1.0) else ss


def sig_mark(p: float) -> str:
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return ""
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "NS"


def f_test(ms_effect: float, ms_error: float, df_effect: int, df_error: int):
    if ms_error <= 0 or df_error <= 0 or df_effect <= 0:
        return float("nan"), float("nan")
    f = ms_effect / ms_error
    p = float(stats.f.sf(f, df_effect, df_error))
    return f, p


def t_crit(alpha: float, df: float) -> float:
    return float(stats.t.ppf(1 - alpha / 2, df))


def to_number(c: str, row: int, col: int) -> float:
    try:
        return float(c)
    except ValueError:
        raise ValueError(f"Row {row}, column {col}: '{c}' is not a number. Paste numbers only "
                         "(leave out header rows and label columns).") from None


def parse_matrix(text: str, allow_ragged: bool = False) -> list[list[float]]:
    """Parse text pasted from Excel (tabs, commas, or spaces). Blank cells allowed
    only when allow_ragged=True (used for CRD with unequal replication)."""
    rows: list[list[float]] = []
    for i, line in enumerate(text.strip().splitlines(), 1):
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
            if c == "":
                if allow_ragged:
                    continue
                raise ValueError(f"Row {i}, column {j} is blank; fill all cells (or use CRD for unequal replication).")
            vals.append(to_number(c, i, j))
        if vals:
            rows.append(vals)
    if not rows:
        raise ValueError("No numeric data found.")
    if not allow_ragged and len({len(r) for r in rows}) != 1:
        raise ValueError("All rows must have the same number of values.")
    return rows


def parse_blocks(text: str) -> list[list[list[float]]]:
    """Split pasted text into several matrices separated by blank lines."""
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
        raise ValueError("No numeric data found.")
    return blocks


def labels(prefix: str, n: int, given: list[str] | None = None) -> list[str]:
    if given and len(given) == n:
        return list(given)
    return [f"{prefix}{i + 1}" for i in range(n)]
