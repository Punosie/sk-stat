"""Helpers shared by the API tests: bundled datasets and reading result tables."""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / f"{name}.csv")


def tsv(rows) -> str:
    return "\n".join("\t".join(f"{v:g}" if isinstance(v, (int, float)) else str(v) for v in r) for r in rows)


def table(res, heading):
    for s in res["sections"]:
        if s["type"] == "table" and heading.lower() in s["heading"].lower():
            return s
    raise KeyError(f"no table '{heading}' in {[s.get('heading') for s in res['sections']]}")


def cell(res, heading, row, col):
    t = table(res, heading)
    ci = t["columns"].index(col)
    for r in t["rows"]:
        if str(r[0]).strip().lower().startswith(row.lower()):
            return r[ci]
    raise KeyError(f"row '{row}' not in '{heading}': {[r[0] for r in t['rows']]}")


def groups(res, heading):
    """{name: set of letters} from a mean-comparison table."""
    return {str(r[0]): set(str(r[-1])) for r in table(res, heading)["rows"]}


def letters_consistent(grp, reject):
    """Means share a letter exactly when the pair is not significantly different."""
    return [(a, b) for (a, b), rej in reject.items() if bool(grp[a] & grp[b]) == rej]
