"""Worked examples for the SEO pages, computed by the SK Stat engine itself.

Every number printed in an example comes from running the module (the same code the API uses) on its built-in sample
or on data given in the example, the first time a page is requested; the result is cached. The text can therefore never
drift away from what the app does."""
from __future__ import annotations

from functools import lru_cache
from html import escape

from modules import BY_ID


def defaults(mid: str) -> dict[str, str]:
    return {f["name"]: str(f.get("default", "")) for f in BY_ID[mid]["fields"]}


@lru_cache(maxsize=256)
def _run(mid: str, over: tuple) -> dict:
    fields = defaults(mid)
    fields.update(dict(over))
    return BY_ID[mid]["run"](fields).to_dict()


def col_index(columns: list, col: str) -> int:
    """Index of a column by exact name, or by its beginning when that is unambiguous (headings carry df, e.g.
    'Genotypes (df 5)')."""
    if col in columns:
        return columns.index(col)
    hits = [i for i, c in enumerate(columns) if str(c).startswith(col)]
    if len(hits) != 1:
        raise KeyError(f"column '{col}' not found uniquely in {columns}")
    return hits[0]


def fmt(x, digits: int = 7) -> str:
    """A number as the app shows it: no trailing zeros, no exponent."""
    if isinstance(x, str):
        return x
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, int):
        return str(x)
    s = f"{x:.{digits}g}"
    if "e" in s:
        s = f"{x:.10f}".rstrip("0").rstrip(".")
    return s.replace("-", "−")


class Example:
    """A module run on its built-in sample (or on `over`), with lookups by table heading and row label."""

    def __init__(self, mid: str, **over):
        self.mid = mid
        self.fields = defaults(mid)
        self.fields.update({k: str(v) for k, v in over.items()})
        self.res = _run(mid, tuple(sorted((k, str(v)) for k, v in over.items())))

    # ---- finding things
    def sec(self, heading: str, nth: int = 0) -> dict:
        hits = [s for s in self.res["sections"] if s["type"] == "table" and heading.lower() in (s.get("heading") or "").lower()]
        if len(hits) <= nth:
            raise KeyError(f"{self.mid}: no table '{heading}' in {[s.get('heading') for s in self.res['sections']]}")
        return hits[nth]

    def row(self, heading: str, first, nth: int = 0) -> list:
        s = self.sec(heading, nth)
        for r in s["rows"]:
            if str(r[0]).strip().lower().startswith(str(first).lower()):
                return r
        raise KeyError(f"{self.mid}: row '{first}' not in '{heading}': {[r[0] for r in s['rows']]}")

    def raw(self, heading: str, first, col: str, nth: int = 0):
        s = self.sec(heading, nth)
        return self.row(heading, first, nth)[col_index(s["columns"], col)]

    def v(self, heading: str, first, col: str, nth: int = 0) -> str:
        """The value, formatted and safe to put in HTML (p values can read '< 0.0001')."""
        return escape(fmt(self.raw(heading, first, col, nth)))

    def one(self, heading: str, col: str, nth: int = 0) -> str:
        """The value in a one-row table."""
        s = self.sec(heading, nth)
        return escape(fmt(s["rows"][0][col_index(s["columns"], col)]))

    def note(self, heading: str | None = None) -> str:
        for s in self.res["sections"]:
            if s["type"] == "note" and (heading is None or s.get("heading") == heading):
                return s["text"]
        raise KeyError(heading)

    # ---- showing things
    def input_table(self, field: str = "data", header: list[str] | None = None, labels: list[str] | None = None,
                    label_head: str = "") -> str:
        rows = [ln.split("\t") for ln in self.fields[field].splitlines() if ln.strip()]
        return html_table(header, rows, labels, label_head)

    def table_html(self, heading: str, cols: list[str] | None = None, nth: int = 0, rows: list[str] | None = None) -> str:
        s = self.sec(heading, nth)
        idx = [col_index(s["columns"], c) for c in cols] if cols else list(range(len(s["columns"])))
        body = [[fmt(r[i]) for i in idx] for r in s["rows"] if rows is None or str(r[0]).strip() in rows]
        return html_table([s["columns"][i] for i in idx], body)


def html_table(header, rows, labels=None, label_head: str = "") -> str:
    head = ""
    if header:
        cells = ([label_head] if labels else []) + list(header)
        head = "<thead><tr>" + "".join(f"<th>{escape(str(c))}</th>" for c in cells) + "</tr></thead>"
    body = "".join(
        "<tr>" + (f"<th scope=\"row\">{escape(str(labels[i]))}</th>" if labels else "")
        + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for i, r in enumerate(rows))
    return f'<div class="seo-table"><table>{head}<tbody>{body}</tbody></table></div>'
