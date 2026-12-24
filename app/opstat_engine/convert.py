"""Convert data in any of the usual layouts into the standard data sheet (one row per plot), and show it back
in the Prism grouped-table layout. Blocks separated by a blank row are taken as separate characters."""
from __future__ import annotations

import re

import numpy as np

from . import longform
from .common import Result, heading_row

LAYOUTS = {
    "auto": "Identify automatically",
    "plots": "One row per plot",
    "grouped": "Prism grouped table",
    "side": "Characters side by side",
}
# which analyses can use the sheet, by number of factors
USES = {1: ["multichar", "crd", "rbd", "oneway", "kruskal", "missrbd"],
        2: ["multichar", "factorial", "twoway", "split", "strip"],
        3: ["multichar", "factorial", "splitsplit"]}


def _blocks(text: str) -> list[list[list[str]]]:
    blocks, cur = [], []
    for line in text.replace("\r", "").split("\n"):
        if line.strip():
            cur.append(longform._split(line))
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    if not blocks:
        raise ValueError("No data found. Paste the sheet copied from Excel, or upload the file.")
    return blocks


def _numeric_block(rows: list[list[str]]):
    """Strip a heading row and leading label columns; return (values, row labels, heading cells over the values)."""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    is_num = lambda c: c.lower() in longform.MISSING or longform._is_num(c)
    header = None
    n0, n1 = (sum(is_num(c) for c in r) for r in rows[:2]) if len(rows) > 1 else (0, 0)
    # as many numbers as the next row: a heading only when it says so ("Trt, 1, 2, 3"), else the first treatment
    named = heading_row(rows[0], rows[1:], lambda c: longform.is_name_heading(c) or longform.is_serial_heading(c)
                        or longform.is_rep_heading(c))
    if len(rows) > 1 and not all(is_num(c) for c in rows[0]) and (n1 > n0 or (n1 == n0 and named)):
        header, rows = rows[0], rows[1:]
    lead = 0
    while lead < width - 1 and sum(not is_num(r[lead]) for r in rows) >= 0.5 * len(rows):
        lead += 1
    vals = []
    for i, r in enumerate(rows, 1):
        line = []
        for j, c in enumerate(r[lead:], lead + 1):
            if not is_num(c):
                raise ValueError(f"Row {i}, column {j}: '{c}' is not a number (mark missing plots with * or leave blank).")
            line.append(np.nan if c.lower() in longform.MISSING else float(c))
        vals.append(line)
    while vals and all(np.isnan(r[-1]) for r in vals):       # trailing empty columns
        vals = [r[:-1] for r in vals]
    labels = [" ".join(c for c in r[:lead] if c) for r in rows] if lead else None
    return np.array(vals, float), labels, (header[lead:] if header else None)


def _ints(s: str, what: str) -> list[int]:
    try:
        out = [int(x) for x in str(s or "").replace(";", ",").split(",") if x.strip()]
    except ValueError:
        raise ValueError(f"{what}: enter whole numbers separated by commas, e.g. 3, 6.") from None
    if any(v < 1 for v in out):
        raise ValueError(f"{what} must be at least 1.")
    return out


def _names(s: str) -> list[str]:
    return [x.strip() for x in str(s or "").split(",") if x.strip()]


def _level_names(s: str, levels: list[int], factor_names: list[str], row_labels=None) -> list[list[str]]:
    """'N0, N40, N80; V1, V2' (factors separated by ';'), or labels from the sheet, or A1, A2 ..."""
    given = [_names(part) for part in str(s or "").split(";")] if str(s or "").strip() else []
    out = []
    for i, n in enumerate(levels):
        if i < len(given) and len(given[i]) == n:
            out.append(given[i])
        elif len(levels) == 1 and row_labels and len(set(row_labels)) == n:
            out.append(list(row_labels))
        else:
            prefix = chr(65 + i) if factor_names[i].startswith("Factor ") else factor_names[i][:1].upper()
            out.append([f"{prefix}{k + 1}" for k in range(n)])
    return out


def _factor_names(s: str, n: int) -> list[str]:
    given = _names(s)
    return [given[i] if i < len(given) else ("Treatment" if n == 1 else f"Factor {chr(65 + i)}") for i in range(n)]


def _char_names(s: str, k: int, found=None) -> list[str]:
    given = _names(s)
    if len(given) == k:
        return given
    if found and len(found) == k and all(found):
        return list(found)
    return ["Value"] if k == 1 else [f"Character {i + 1}" for i in range(k)]


def to_plots(text: str, layout: str = "auto", factors: str = "", reps: str = "",
             level_names: str = "", chars: str = "") -> tuple[longform.Plots, str]:
    """The plots and the layout they were read in."""
    if layout in ("", "grid", None):        # drafts saved by older versions: treat as automatic
        layout = "auto"
    if layout in ("auto", "plots"):
        p = longform.parse(text)
        if p is not None:
            if _names(chars) and len(_names(chars)) == len(p.value_names):
                p.value_names = _names(chars)
            if _names(factors) and len(_names(factors)) == len(p.factor_names):
                p.factor_names = _names(factors)
            return p, "plots"
        if layout == "plots":
            raise ValueError("No factor / treatment label columns found. In the one-row-per-plot layout the first "
                             "columns hold the labels (treatment or factor levels, then Replication) and the last "
                             "columns hold the characters.")
        if layout == "auto":
            raise ValueError("Could not recognise the layout. One row per plot needs label columns (treatment or factor "
                             "levels, then Replication) before the values; for a Prism grouped table or characters side "
                             "by side, choose that layout and fill in the box it needs.")
    if layout not in ("grouped", "side"):
        raise ValueError(f"Unknown layout '{layout}'.")
    blocks = [_numeric_block(b) for b in _blocks(text)]
    if layout == "side":
        if len(blocks) > 1:
            raise ValueError("Characters side by side: paste a single block (no blank rows).")
        r = (_ints(reps, "Replications") or [0])[0]
        X, row_labels, head = blocks[0]
        if not r or X.shape[1] % r:
            raise ValueError(f"Enter the number of replications: the {X.shape[1]} value columns must split into "
                             "characters × replications.")
        k = X.shape[1] // r
        found = [re.sub(r"[\s_\-]*(r|rep|replication)?[\s_\-]*\d+$", "", head[c * r], flags=re.I).strip() or head[c * r]
                 if head else None for c in range(k)]
        Ms = [X[:, c * r:(c + 1) * r] for c in range(k)]
    else:
        Ms = [b[0] for b in blocks]
        row_labels, head = blocks[0][1], blocks[0][2]
        found = None
        if len({M.shape for M in Ms}) != 1:
            raise ValueError("Every character block must have the same number of rows and columns: "
                             + ", ".join(f"{M.shape[0]}×{M.shape[1]}" for M in Ms) + ".")
    n_rows, n_cols = Ms[0].shape
    if layout == "grouped":
        r = (_ints(reps, "Replicates") or [0])[0]
        if not r or n_cols % r:
            raise ValueError(f"Enter the number of replicates per cell: the {n_cols} value columns must split into "
                             "column-factor levels × replicates.")
        lv = [n_rows, n_cols // r]
        fn = _factor_names(factors, 2)
        names = _level_names(level_names, lv, fn)
        if not str(level_names or "").strip():
            if row_labels and len(set(row_labels)) == n_rows:
                names[0] = list(row_labels)
            col_heads = [head[c * r] for c in range(lv[1])] if head else None
            if col_heads and all(col_heads) and len(set(col_heads)) == lv[1]:
                names[1] = col_heads
        Y = np.array([M.reshape(n_rows, lv[1], r).reshape(n_rows * lv[1], r) for M in Ms])
    else:
        r = n_cols
        lv = [n_rows]
        fn = _factor_names(factors, 1)
        names = _level_names(level_names, lv, fn, row_labels)
        Y = np.array(Ms)
    return longform.Plots(fn, names, [str(k + 1) for k in range(r)],
                          _char_names(chars, len(Ms), found), Y, False), layout


def convert(text: str, layout: str = "auto", factors: str = "", reps: str = "",
            level_names: str = "", chars: str = "") -> Result:
    p, used = to_plots(text, layout, factors, reps, level_names, chars)
    if len(p.combos) < 2:
        raise ValueError("Found only one treatment. Check the layout: each row of a block is a treatment "
                         "and each column a replication.")
    n_obs = int((~np.isnan(p.Y)).sum())
    res = Result("Standard data sheet")
    res.note(f"Read as {p.describe()}." if used == "plots" else
             f"Read as the {LAYOUTS[used]} layout: {len(p.value_names)} character(s), "
             f"{len(p.combos)} treatment(s), {len(p.rep_names)} replication(s).", "Data")
    res.table("Layout", ["Item", "Count", "Names"],
              [[f"Factor: {n}", len(l), ", ".join(l)] for n, l in zip(p.factor_names, p.levels)]
              + [["Treatments (combinations)", len(p.combos), ""],
                 ["Replications", len(p.rep_names), ", ".join(p.rep_names)],
                 ["Characters", len(p.value_names), ", ".join(p.value_names)],
                 ["Observations", n_obs, f"{p.Y.size - n_obs} missing" if p.Y.size > n_obs else "none missing"]])
    cols, rows = p.sheet()
    res.table("Standard data sheet (one row per plot)", cols, rows)
    for i, ch in enumerate(p.value_names):
        if len(p.levels) == 2:
            res.table(f"{ch}: Prism grouped table ({p.factor_names[0]} × {p.factor_names[1]})", *p.prism(i))
    res.note("Use the standard sheet in any analysis: copy it, download it as Excel (the Excel button), or pick an "
             "analysis below. Factor columns come first, then Replication, then one column per character.")
    res.use = {"data": "\n".join("\t".join(r) for r in [cols] + rows), "t": len(p.combos), "r": len(p.rep_names),
               "k": len(p.value_names), "factors": len(p.levels),
               "modules": USES.get(len(p.levels), ["multichar", "factorial"])}
    return res
