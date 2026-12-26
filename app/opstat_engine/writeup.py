"""Draft thesis text (results paragraphs, methods sentence, references) written from the tables of a design analysis.

Templated: no model and no network. Every number in the text is copied from a table of the result exactly as the
table displays it, so the text cannot disagree with the tables. Works on a Result or on its to_dict() form."""
from __future__ import annotations

import re
from typing import Any

from . import __version__
from .compare import group_labels

SITE = "https://sk-stat.vercel.app"
YEAR = "2026"
DRAFT_NOTICE = "Draft text — check against your results and your university's style before use."
VERIFY = "Verify these results against your own calculation or a reference package before you publish them."

LEVELS = "Effects with p < 0.01 are reported as highly significant and those with p < 0.05 as significant."

REF_GOMEZ = ("Gomez, K. A., & Gomez, A. A. (1984). Statistical procedures for agricultural research (2nd ed.). "
             "John Wiley & Sons.")
REF_PANSE = ("Panse, V. G., & Sukhatme, P. V. (1985). Statistical methods for agricultural workers (4th ed.). "
             "Indian Council of Agricultural Research.")
REF_DUNCAN = "Duncan, D. B. (1955). Multiple range and multiple F tests. Biometrics, 11(1), 1–42."
REF_TUKEY = "Tukey, J. W. (1949). Comparing individual means in the analysis of variance. Biometrics, 5(2), 99–114."

_PART = re.compile(r"^(\d+)\. [^—]+ — (.*)$")
_CHAR = re.compile(r"^(.+?): (ANOVA|treatment mean|mean comparison|LSD|DMRT|Tukey|SE and|Means of|Treatment means|General|pairwise)",
                   re.I)
_FACTOR_PREFIX = re.compile(r"^(Main plot factor|Sub plot factor|Sub-sub plot factor|Horizontal factor|Vertical factor) ")
# whole row labels that are not effects (a factor called "Row spacing" or "Block size" must stay an effect)
_SKIP_ROWS = re.compile(r"^(replications?|reps?|rows?|columns?|blocks?|error(\s*\(\w+\))?|total|treatment combinations?)$",
                        re.I)
_ERROR_ROW = re.compile(r"^error(\s*\(\w+\))?$", re.I)
_NOT_MEANS = ("within", "at same", "two-way", "test statistic", "pairwise", "±")


def _sections(res: Any) -> tuple[str, list[dict]]:
    if isinstance(res, dict):
        return res.get("title", ""), res["sections"]
    return res.title, [s for s in res.sections if s["type"] != "data"]


def _s(v: Any) -> str:
    """A cell as the table displays it."""
    return str(v)


def _num(v: Any) -> float | None:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return None


def _p_value(v: Any) -> tuple[float, str] | None:
    """(value used for the wording, text for the sentence) of a displayed p cell."""
    if isinstance(v, str):
        v = v.strip()
        if v.startswith("<"):
            return 0.00005, f"p {v}"
        return None
    n = _num(v)
    return (n, f"p = {_s(v)}") if n is not None else None


def _group_tables(sections: list[dict]) -> dict[str | None, list[tuple[str, dict]]]:
    """Tables of the ANOVA part, by character (None when the result has a single unnamed character)."""
    out: dict[str | None, list[tuple[str, dict]]] = {}
    for s in sections:
        if s["type"] != "table":
            continue
        head = s["heading"]
        m = _PART.match(head)
        if m:
            if m.group(1) != "1":          # the thesis set: only part 1 is the ANOVA
                continue
            head = m.group(2)
        char = None
        c = _CHAR.match(head)
        if c:
            char = c.group(1)
        out.setdefault(char, []).append((head, s))
    return out


def _method(groups: dict) -> str | None:
    for tables in groups.values():
        for head, t in tables:
            if "Group" in t["columns"]:
                h = head.upper()
                return "dmrt" if ("DMRT" in h or "DUNCAN" in h) else "tukey" if "TUKEY" in h else "lsd" if "LSD" in h else None
    return None


def _effects(anova: dict) -> list[dict]:
    rows = anova["rows"]
    out = []
    for i, r in enumerate(rows):
        label = _s(r[0]).strip()
        if _SKIP_ROWS.match(label) or len(r) < 6:
            continue
        pv = _p_value(r[5])
        f = r[4]
        if pv is None or _num(f) is None:
            continue
        raw = anova.get("_raw")                         # unrounded p of a Result; absent in the JSON form
        rp = _num(raw[i][5]) if raw and i < len(raw) and len(raw[i]) > 5 else None
        if rp is not None:
            pv = (rp, pv[1])                            # wording follows the raw p, the text quotes the displayed one
        df2 = next((rr[1] for rr in rows[i + 1:] if _ERROR_ROW.match(_s(rr[0]).strip())), None)
        label = _FACTOR_PREFIX.sub("", label)
        label = re.sub(r"\s*\(corrected for bias\)", "", label)
        out.append({"label": label, "df1": r[1], "df2": df2, "F": f, "p": pv[0], "ptext": pv[1]})
    return out


def _means_for(tables: list[tuple[str, dict]], label: str) -> list[tuple[str, float, str, str | None]] | None:
    """(name, mean, mean as displayed, group letters) of the table that holds the means of this effect."""
    inter = " x " in label
    found = []
    for head, t in tables:
        cols = t["columns"]
        hl = head.lower()
        if "Mean" not in cols or any(w in hl for w in _NOT_MEANS):
            continue
        if inter:
            ok = f"{label} (combination" in head
        elif label == "Treatments":
            ok = cols[0] in ("Treatment", "Treatments") and "combination" not in hl
        else:
            ok = cols[0] == label and "combination" not in hl
        if ok:
            found.append(t)
    if not found:
        return None
    t = next((x for x in found if "Group" in x["columns"]), found[0])
    mi = t["columns"].index("Mean")
    gi = t["columns"].index("Group") if "Group" in t["columns"] else None
    rows = []
    for r in t["rows"]:
        m = _num(r[mi])
        if m is not None:
            rows.append((_s(r[0]), m, _s(r[mi]), (str(r[gi]).strip() or None) if gi is not None else None))
    return rows or None


def _grid_means(tables, label) -> list[tuple[str, float, str, str | None]] | None:
    """Combination means of an interaction held as a two-way grid ("Means A x B": rows = A, one column per B level,
    then the row mean) in the split, strip and split-split designs."""
    for head, t in tables:
        if head.strip() != f"Means {label}" or len(t["columns"]) < 3 or "\\" not in t["columns"][0]:
            continue
        rows = []
        for r in t["rows"]:
            for c, v in zip(t["columns"][1:-1], r[1:-1]):
                if _num(v) is not None:
                    rows.append((f"{_s(r[0])} × {c}", float(v), _s(v), None))
        return rows or None
    return None


# how the SE and C.D. table writes the row of an effect: its name, alone or followed by one of these
_ROW_TAILS = ("", " means", " (main plot means)", " (sub plot means)", " (pooled, vs T x E)")


def _cd_for(tables, label, summary_row, summary_cols) -> tuple[str, float] | None:
    if summary_row is not None and label == "Treatments" and "C.D. (5%)" in summary_cols:
        v = summary_row[summary_cols.index("C.D. (5%)")]
        return (_s(v), float(v)) if _num(v) is not None else None
    for head, t in tables:
        if "C.D. (5%)" not in t["columns"] or t["columns"][0] != "Comparison":
            continue
        ci = t["columns"].index("C.D. (5%)")
        for r in t["rows"]:
            lab = _s(r[0]).strip()
            if lab in [label + tail for tail in _ROW_TAILS] and _num(r[ci]) is not None:
                return _s(r[ci]), float(r[ci])
    return None


def _cvs(tables, summary_row, summary_cols) -> list[tuple[str, str]]:
    """[(error label or '', C.V. as displayed)]"""
    for head, t in tables:
        if head == "General":
            out = []
            for c, v in zip(t["columns"], t["rows"][0]):
                if c.startswith("C.V.") and _num(v) is not None:
                    m = re.search(r"\((\w)\)", c)
                    out.append((m.group(1) if m else "", _s(v)))
            return out
    if summary_row is not None and "C.V. (%)" in summary_cols:
        v = summary_row[summary_cols.index("C.V. (%)")]
        if _num(v) is not None:
            return [("", _s(v))]
    return []


def _effect_sentences(e: dict, char_phrase: str, means, cd, method) -> list[str]:
    label, p = e["label"], e["p"]
    stat = f"F({_s(e['df1'])}, {_s(e['df2'])}) = {_s(e['F'])}, {e['ptext']}"
    inter = " x " in label
    sig = p < 0.05
    how = "highly significantly" if p < 0.01 else "significantly"
    if inter:
        subject = f"The {label} interaction"
        first = (f"{subject} was {'highly significant' if p < 0.01 else 'significant'} for {char_phrase} ({stat})."
                 if sig else f"{subject} was not significant for {char_phrase} ({stat}).")
    else:
        subject = "Treatments" if label == "Treatments" else f"Levels of {label}"
        first = (f"{subject} differed {how} for {char_phrase} ({stat})." if sig
                 else f"{subject} did not differ significantly for {char_phrase} ({stat}).")
    out = [first]
    if not means or len(means) < 2 or (inter and not sig):
        return out
    top = max(means, key=lambda x: x[1])
    low = min(means, key=lambda x: x[1])
    if not sig:
        out.append(f"Numerically, {top[0]} had the highest mean ({top[2]}) and {low[0]} the lowest ({low[2]}); "
                   "these differences were not significant.")
        return out
    par = _at_par(means, top, cd)
    s = f"{top[0]} recorded the highest mean ({top[2]})"
    if par:
        s += ", statistically at par with " + _join([f"{m[0]} ({m[2]})" for m in par])
    if low is not top and (par is None or low not in par):
        s += f", while {low[0]} recorded the lowest ({low[2]})" if par else f" and {low[0]} the lowest ({low[2]})"
    out.append(s + ".")
    if cd is not None and method in (None, "lsd"):
        out.append(f"The critical difference at 5% was {cd[0]}.")
    return out


def _at_par(means, top, cd) -> list | None:
    """The means that do not differ from the highest one, highest first; None when nothing in the tables tells."""
    if all(m[3] for m in means):
        par = [m for m in means if m is not top and group_labels(m[3]) & group_labels(top[3])]
    elif cd is not None:
        par = [m for m in means if m is not top and abs(top[1] - m[1]) < cd[1]]
    else:
        return None
    return sorted(par, key=lambda m: -m[1])


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _design(title: str, effects: list[dict], anova_rows) -> tuple[str, bool]:
    """(design phrase, has replications)"""
    tl = title.lower()
    labels = [_s(r[0]).strip().lower() for r in anova_rows]
    reps = any(x.startswith("replication") for x in labels)
    if "latin" in tl:
        d = "Latin square design"
    elif "split-split" in tl:
        d = "split-split plot design"
    elif "split plot" in tl:
        d = "split plot design"
    elif "strip" in tl:
        d = "strip plot (split block) design"
    elif "factorial" in tl:
        crd = "in crd" in tl or ("in rbd" not in tl and not reps)
        d = ("factorial experiment in a completely randomized design (CRD)" if crd
             else "factorial experiment in a randomized block design (RBD)")
    elif "rbd" in tl or "randomized block" in tl:
        d = "randomized block design (RBD)"
    elif "crd" in tl or "completely" in tl:
        d = "completely randomized design (CRD)"
    else:
        d = "randomized block design (RBD)" if reps else "completely randomized design (CRD)"
    m = re.search(r"with (\d+) missing value", tl)
    if m:
        n = int(m.group(1))
        d += f"|{n} missing value{'s were' if n > 1 else ' was'} estimated by the missing plot technique"
    return d, reps


def _layout(anova_rows, effects, reps, unequal: bool = False) -> str:
    rows = {_s(r[0]).strip(): r for r in anova_rows}
    low = {k.lower(): v for k, v in rows.items()}
    r_df = next((v[1] for k, v in low.items() if k.startswith("replication")), None)
    nrep = f"{r_df + 1} replications" if isinstance(r_df, int) else None
    comb = low.get("treatment combinations")
    mains = [e for e in effects if " x " not in e["label"] and e["label"] != "Treatments"]
    tr = next((e for e in effects if e["label"] == "Treatments"), None)
    if comb is not None and mains:
        lv = " × ".join(f"{e['df1'] + 1} levels of {e['label']}" for e in mains)
        s = f"{comb[1] + 1} treatment combinations ({lv})"
    elif mains:
        s = _join([f"{e['label']} ({e['df1'] + 1} levels)" for e in mains]) + " as factors"
    elif tr is not None and isinstance(tr["df1"], int):
        s = f"{tr['df1'] + 1} treatments"
    else:
        s = "the treatments studied"
    tot = low.get("total")
    if nrep is None and not unequal and "rows" not in low and tot is not None and isinstance(tot[1], int):
        # no Replications row (CRD): replications = plots / treatments
        t = comb[1] + 1 if comb is not None and isinstance(comb[1], int) else (
            tr["df1"] + 1 if tr is not None and isinstance(tr["df1"], int) else None)
        if t and (tot[1] + 1) % t == 0:
            nrep = f"{(tot[1] + 1) // t} replications"
    if nrep:
        return f"{s} and {nrep}"
    rw = low.get("rows")
    if rw is not None and isinstance(rw[1], int):
        return f"{s}, arranged in a {rw[1] + 1} × {rw[1] + 1} square"
    if tot is not None and isinstance(tot[1], int):
        return f"{s} and unequal replication ({tot[1] + 1} plots)"
    return s


def _summary_table(groups) -> dict | None:
    return next((t for tb in groups.values() for h, t in tb
                 if h.startswith(("Summary across characters", "Summary of all characters"))
                 and t["columns"][0] == "Character"), None)


def _scope(tables, char, summary):
    """(ANOVA effects with their means and C.D., C.V.s) of one character."""
    anova = next(t for h, t in tables if t["columns"][:1] == ["Source of variation"] and h.endswith("ANOVA"))
    srow = next((r for r in summary["rows"] if _s(r[0]) == char), None) if summary and char else None
    scols = summary["columns"] if summary else []
    effects = []
    for e in _effects(anova):
        means = _means_for(tables, e["label"])
        if means is None and " x " in e["label"]:
            means, cd = _grid_means(tables, e["label"]), None       # a grid has no single C.D. for its cells
        else:
            cd = _cd_for(tables, e["label"], srow, scols)
        effects.append((e, means, cd))
    return anova, effects, _cvs(tables, srow, scols)


def summary(res: Any) -> list[dict] | None:
    """The card above the tables, one entry per character: is each effect significant, which mean is highest and
    which are at par with it, C.D. and C.V. Same rules and same displayed numbers as the write-up; None for an
    analysis that is not a design."""
    _, sections = _sections(res)
    groups = _group_tables(sections)
    scopes = [(c, tb) for c, tb in groups.items()
              if any(t["columns"][:1] == ["Source of variation"] and h.endswith("ANOVA") for h, t in tb)]
    method, table = _method(groups), _summary_table(groups)
    out = []
    for char, tables in scopes:
        _, effects, cvs = _scope(tables, char, table)
        rows = []
        for e, means, cd in effects:
            sig = e["p"] < 0.05
            row = {"effect": e["label"], "level": 1 if e["p"] < 0.01 else 5 if sig else 0, "p": e["ptext"]}
            if sig and means and len(means) > 1:
                top = max(means, key=lambda m: m[1])
                par = _at_par(means, top, cd)
                row["top"] = [top[0], top[2]]
                if par is not None:
                    row["par"] = [[m[0], m[2]] for m in par]
                if cd is not None and method in (None, "lsd"):
                    row["cd"] = cd[0]
            elif means and " x " not in e["label"]:
                row["means"] = True                     # the card may say that these means do not differ
            rows.append(row)
        if rows:
            out.append({"character": char, "effects": rows, "cv": [list(c) for c in cvs]})
    return out or None


def build(res: Any) -> dict:
    """The write-up: {'title', 'notice', 'blocks': [{'heading', 'paragraphs'}], 'text'}."""
    from . import writeup_methods  # it uses the helpers above
    own = writeup_methods.build(res)
    if own:
        return own
    title, sections = _sections(res)
    groups = _group_tables(sections)
    scopes = [(c, tb) for c, tb in groups.items()
              if any(t["columns"][:1] == ["Source of variation"] and h.endswith("ANOVA") for h, t in tb)]
    if not scopes:
        raise ValueError("The write-up is available for design analyses (CRD, RBD, Latin square, factorial, split, "
                         "strip, split-split, missing-plot, many-character and thesis set) and for Dunnett's test, contrasts, "
                         "dose trend, ANCOVA, repeated measures, alpha lattice, AMMI and GGE.")
    method = _method(groups)
    table = _summary_table(groups)

    blocks, first_effects, first_rows = [], None, None
    # the C.D. was the method of comparison even when every C.D. in the table reads NS
    any_cd = any("C.D. (5%)" in t["columns"] and t["columns"][0] in ("Comparison", "Character")
                 and any(_s(r[t["columns"].index("C.D. (5%)")]) == "NS" for r in t["rows"])
                 for tb in groups.values() for h, t in tb)
    pairwise_cd = any("C.D. (5%)" in t["columns"] and t["columns"][0] == "Pair" for tb in groups.values() for h, t in tb)
    unequal = any("Replications" in t["columns"] and t["columns"][0] in ("Treatment", "Treatments")
                  and len({r[t["columns"].index("Replications")] for r in t["rows"]}) > 1
                  for tb in groups.values() for h, t in tb)
    for char, tables in scopes:
        anova, scoped, cvs = _scope(tables, char, table)
        effects = [e for e, _, _ in scoped]
        if first_effects is None:
            first_effects, first_rows = effects, anova["rows"]
        phrase = char if char else "the character studied"
        paras = []
        sentences: list[str] = []
        for e, means, cd in scoped:
            any_cd = any_cd or cd is not None
            sentences += _effect_sentences(e, phrase, means, cd, method)
        if cvs:
            if len(cvs) == 1:
                sentences.append(f"The coefficient of variation was {cvs[0][1]}%.")
            else:
                sentences.append("The coefficients of variation were " + _join([f"{v}% for error ({k})" for k, v in cvs]) + ".")
        if not effects:
            sentences.append(f"No F test could be computed for {phrase}.")
        paras.append(" ".join(sentences))
        blocks.append({"heading": char or "Results", "paragraphs": paras})

    design, reps = _design(title, first_effects, first_rows)
    layout = _layout(first_rows, first_effects, reps, unequal)
    design, _, missing = design.partition("|")
    if method == "dmrt":
        test = "means were compared using Duncan's multiple range test (DMRT)"
    elif method == "tukey":
        test = "means were compared using Tukey's honestly significant difference (HSD) test"
    elif method == "lsd" or any_cd or pairwise_cd:
        what = ("the critical difference (C.D.)" if any_cd or not pairwise_cd else "pairwise critical differences (C.D.)")
        test = f"means were compared using {what} from the least significant difference (LSD) test"
    else:
        test = None
    any_cd = any_cd or pairwise_cd
    cite_panse = " (Panse and Sukhatme, 1985)" if method in (None, "lsd") and any_cd else ""
    compare = (f"{test[0].upper()}{test[1:]} at the 5% level of significance{cite_panse}." if test else
               "Effects were tested at the 5% level of significance; no multiple comparison test was applied to the means.")
    methods = (f"The experiment was laid out as a {design} with {layout}."
               f"{' ' + missing[0].upper() + missing[1:] + '.' if missing else ''} The data were subjected to analysis of "
               f"variance (Gomez and Gomez, 1984). {compare} {LEVELS}")
    refs = [REF_GOMEZ]
    if method in (None, "lsd") and any_cd:
        refs.append(REF_PANSE)
    if method == "dmrt":
        refs.append(REF_DUNCAN)
    if method == "tukey":
        refs.append(REF_TUKEY)
    return assemble(blocks, methods, refs)


def assemble(blocks: list[dict], methods: str, refs: list[str]) -> dict:
    """The parts every write-up shares: the software and its reference, the draft notice and the plain text."""
    methods += f" The data were analysed using SK Stat v{__version__} ({SITE})."
    refs = refs + [f"Kaushik, S. [Shubhankar], & Kaushik, S. [Shashank]. ({YEAR}). SK Stat (Version {__version__}) "
                f"[Computer software]. {SITE}"]

    out_blocks = [{"heading": "Results", "paragraphs": []}]
    if len(blocks) == 1 and blocks[0]["heading"] == "Results":
        out_blocks[0]["paragraphs"] = blocks[0]["paragraphs"]
    else:
        out_blocks = [{"heading": f"Results: {b['heading']}", "paragraphs": b["paragraphs"]} for b in blocks]
    out_blocks.append({"heading": "Statistical analysis (methods)", "paragraphs": [methods]})
    out_blocks.append({"heading": "References", "paragraphs": refs})
    text = DRAFT_NOTICE + "\n\n" + "\n\n".join(f"{b['heading']}\n" + "\n".join(b["paragraphs"]) if b["heading"] == "References"
                                               else f"{b['heading']}\n" + "\n\n".join(b["paragraphs"]) for b in out_blocks)
    text += "\n\n" + VERIFY
    return {"title": "Write-up (draft)", "notice": DRAFT_NOTICE, "blocks": out_blocks, "verify": VERIFY, "text": text}
