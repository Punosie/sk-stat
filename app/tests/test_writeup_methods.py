"""Write-ups of Dunnett, contrasts, dose trend, ANCOVA, repeated measures, alpha lattice, AMMI and GGE: every number is in
the tables, the claims follow from values recomputed here, and every work cited is listed (and the other way round)."""
import json
import re

import numpy as np
import pytest
from fastapi.testclient import TestClient
from modules import BY_ID
from opstat_engine import writeup
from scipy import stats
from server import app

NEW = ["dunnett", "contrasts", "trend", "ancova", "repeated", "lattice", "ammi", "gge"]
NUM = r"(?<![A-Za-z\d.])\d+(?:\.\d+)?(?:e[-+]\d+)?"


def fields(mid, **more):
    return {**{fd["name"]: str(fd.get("default", "")) for fd in BY_ID[mid]["fields"]}, **more}


def run(mid, **more):
    return BY_ID[mid]["run"](fields(mid, **more))


def results(res):
    return " ".join(p for b in writeup.build(res)["blocks"] if b["heading"].startswith("Results") for p in b["paragraphs"])


def methods(res):
    return next(b for b in writeup.build(res)["blocks"] if b["heading"].startswith("Statistical"))["paragraphs"][0]


def tsv(rows):
    return "\n".join("\t".join(map(str, r)) for r in rows)


def check(res):
    """Numbers and citations of one write-up."""
    w = writeup.build(res)
    text = re.sub(r"\d+ others|at 5%|less than 60%", "@", results(res))
    shown = {float(n) for s in res.sections if s["type"] == "table" for r in [s["columns"], *s["rows"]] for c in r
             for n in re.findall(NUM, str(c))}
    shown |= {float(n) for s in res.sections if s["type"] == "note" and "Trend" in (s["heading"] or "") for n in re.findall(NUM, s["text"])}
    shown |= {1.0}                                              # the df of a contrast
    assert not [n for n in re.findall(NUM, text) if float(n) not in shown], text
    assert "None" not in text and "nan" not in text and "  " not in text and "()" not in text, text
    said = " ".join(p for b in w["blocks"] if b["heading"] != "References" for p in b["paragraphs"])
    refs = w["blocks"][-1]["paragraphs"][:-1]
    for ref in refs:
        author, year = ref.split(",")[0], re.search(r"\((\d{4})\)", ref).group(1)
        assert re.search(rf"{author}[^.;]*?{year}", said.replace("et al.", "et al")), (author, year)
    for year in re.findall(r"\b((?:19|20)\d\d)\)", said):
        assert any(f"({year})" in r for r in refs), year
    assert "Draft text" in w["text"] and "Verify these results" in w["text"]
    # the form sent by the browser gives the same text
    assert writeup.build(json.loads(json.dumps(res.to_dict())))["text"] == w["text"]
    return results(res)


@pytest.mark.parametrize("mid", NEW)
def test_examples(mid):
    check(run(mid))


def test_dunnett_sides_and_control():
    data = tsv([["Treatment", "R1", "R2", "R3", "R4"], ["Check", 20.1, 21.0, 19.8, 20.5], ["Up", 25.2, 26.0, 24.7, 25.9],
                ["Same", 20.4, 20.9, 20.0, 20.6], ["Down", 15.1, 16.2, 14.8, 15.6]])
    text = check(run("dunnett", data=data, control="Check"))
    assert "Compared with the control Check (20.35), Up (25.45, adjusted p < 0.0001) recorded a significantly higher mean; Down (15.425" in text
    assert re.search(r"; Same \(20\.475, adjusted p = [\d.]+\) did not differ significantly from it\.", text)


def test_dunnett_factorial_covers_each_factor():
    rows = [r.split("\t") for r in fields("factorial")["data"].splitlines()]
    sheet = tsv([["Nitrogen", "Variety", "Rep", "Yield"]] + [
        [f"N{60 * (i // 3)}", f"V{i % 3 + 1}", f"R{j + 1}", y] for i, r in enumerate(rows) for j, y in enumerate(r)])
    for data, control in ((sheet, "N0 V1"), (fields("factorial")["data"], "T1")):
        res = run("dunnett", design="factorial", control=control, data=data, levels="2, 3", names="")
        text = check(res)
        assert " interaction was" in text and text.count("Compared with") == 3 and text.count("the level of the control") == 2
        assert "factorial experiment in a randomized block design (RBD) with 6 treatment combinations" in methods(res)
    assert "Compared with the control T1 (21)" in text


def test_contrast_direction_and_weights():
    vals = {"C": [10, 11, 12], "L": [14, 15, 17], "M": [20, 21, 21], "H": [30, 32, 31]}
    data = tsv([["Treatment", "R1", "R2", "R3"]] + [[k, *v] for k, v in vals.items()])
    res = run("contrasts", data=data, contrasts="Rest vs control: -3, 1, 1, 1\nLinear: -3, -1, 1, 3", names="")
    text = check(res)
    m = {k: np.mean(v) for k, v in vals.items()}
    assert f"the average mean of L, M and H was {np.mean([m['L'], m['M'], m['H']]) - m['C']:.4f} higher than the mean of C" in text
    d = (m["M"] + 3 * m["H"]) / 4 - (3 * m["C"] + m["L"]) / 4
    assert f"the weighted average mean of M and H was {round(d, 4):g} higher than the weighted average mean of C and L" in text
    assert "2 non-orthogonal contrasts" in methods(res) and "4 treatments and 3 replications" in methods(res)


def test_trend_turning_point_and_no_trend():
    y = lambda x: 20 + 0.3 * x - 0.0015 * x * x                                          # noqa: E731 - highest at 100
    e = [[.2, -.1, -.1], [-.1, .2, -.1], [-.1, -.1, .2], [.1, .1, -.2], [-.1, -.1, .2]]
    data = tsv([["Dose", "R1", "R2", "R3"]] + [[x, *(round(y(x) + v, 3) for v in r)] for x, r in zip((0, 40, 80, 120, 160), e)])
    text = check(run("trend", data=data, doses="", names=""))
    assert "described by the quadratic equation y = 20 + 0.3x − 0.0015x²" in text
    assert "The fitted curve has its highest point at a dose of 100." in text and "the cubic component was not significant" in text
    flat = tsv([["Dose", "R1", "R2", "R3"], [0, 10, 12, 11], [40, 12, 10, 11.5], [80, 11, 11, 10], [120, 10.5, 12, 11]])
    text = check(run("trend", data=flat, doses="", names="", design="crd"))
    assert "No linear, quadratic or cubic trend was found over doses from 0 to 120." in text and "equation" not in text


def test_ancova_non_significant_and_unequal_slopes():
    rng = np.random.default_rng(5)
    rows = [["Treatment", "Replication", "Stand", "Yield"]]
    flat = rows + [[t, r + 1, x := round(rng.uniform(30, 50), 1), round(5 + .4 * x + rng.normal(), 2)] for t in "ABC" for r in range(5)]
    text = check(run("ancova", data=tsv(flat), design="crd"))
    assert "treatments did not differ significantly for Yield" in text and "recorded the highest" not in text and "critical difference" not in text
    steep = rows + [[t, r + 1, x := 30 + 4 * r + i, round(b * x + rng.normal(0, .3), 2)] for i, (t, b) in enumerate(zip("ABC", (.1, .5, 1.))) for r in range(5)]
    assert "should be interpreted with caution" in check(run("ancova", data=tsv(steep), design="crd"))


def test_repeated_measures_uses_the_corrected_p_when_sphericity_fails():
    rng = np.random.default_rng(1)
    rows = [["Treatment", "Replication", "T1", "T2", "T3", "T4"]]
    for i, t in enumerate("ABC"):
        for r in range(8):
            walk = np.cumsum(rng.normal(0, [1, .2, .2, 6]))
            rows.append([t, r + 1, *(round(20 + i + 2 * j + v, 2) for j, v in enumerate(walk))])
    res = run("repeated", data=tsv(rows), design="crd")
    assert res.raw_rows("Mauchly's test of sphericity")[0][3] < 0.05
    text = check(res)
    assert text.count("Greenhouse-Geisser corrected p") == 2 and "rejected sphericity" in text and "Geisser, 1959" in methods(res)
    gg = res.raw_rows("Corrected p values")[1][3]
    assert ("interaction was not significant" in text) == (gg >= 0.05) and ("At T1," in text) == (gg < 0.05)
    short = [r for r in rows if r[:2] != ["C", 8]]                                           # unequal: no C.D. to quote
    text = check(run("repeated", data=tsv(short), design="crd"))
    assert "critical difference" not in text and "unequal replication (23 plots)" in methods(run("repeated", data=tsv(short), design="crd"))
    two = check(run("repeated", data=tsv([r[:4] for r in rows]), design="crd"))
    assert "Mauchly" not in two and "Greenhouse" not in two


@pytest.mark.parametrize("method", ["lsd", "tukey", "none"])
def test_lattice_follows_the_comparison_chosen(method):
    res = run("lattice", method=method)
    text = check(res)
    assert ("Tukey" in methods(res)) == (method == "tukey") and ("critical difference" in text) == (method != "tukey")
    if method != "none":
        letters = {
            r[0]: r[2] for s in res.sections if s["type"] == "table" and s["heading"].startswith("Mean comparison") for r in s["rows"]}
        par = [g for g in list(letters)[1:] if "a" in letters[g]]
        said = text.split("at par with ")[1].split(", while")[0]
        more = re.search(r"and (\d+) others", said)
        assert len(re.findall(r"G\d+ \(", said)) + (int(more.group(1)) if more else 0) == len(par)


def test_several_characters_have_their_own_paragraph():
    f = fields("lattice")
    rows = [r.split("\t") for r in f["data"].splitlines()]
    rng = np.random.default_rng(0)
    data = tsv([rows[0][:3] + ["Grain", "Grain yield"]] + [r[:3] + [r[3], round(rng.normal(50, 5), 2)] for r in rows[1:]])
    res = run("lattice", data=data)
    w = writeup.build(res)
    assert [b["heading"] for b in w["blocks"][:2]] == ["Results: Grain", "Results: Grain yield"]
    a, b = (x["paragraphs"][0] for x in w["blocks"][:2])
    assert "Genotypes differed highly significantly for Grain (F(" in a and "for Grain yield (F(" in b and "did not differ" in b
    assert results(run("lattice")).replace("the character studied", "Grain") == a


def test_ammi_and_gge_claims_match_the_scores():
    res = run("ammi")
    text, asv = check(res), res.raw("asv")
    assert f"G{int(np.argmin(asv)) + 1} had the lowest AMMI stability value ({round(min(asv), 4)})" in text
    rng = np.random.default_rng(6)
    flat = "\n\n".join(tsv([[f"{50 + e * 5 + g + v:.2f}" for v in rng.normal(0, 3, 3)] for g in range(5)]) for e in range(4))
    quiet = run("ammi", data=flat, names="")
    assert "interaction was not significant" in results(quiet) and "stability value" not in check(quiet) and "Purchase" not in methods(quiet)
    g = run("gge")
    text = check(g)
    for env, genotype in g.raw("winners").items():
        assert re.search(rf"{genotype} \(in [^)]*\b{env}\b", text)
    assert "significant" not in text


def test_p_just_below_5_percent_is_significant_although_shown_as_005():
    noise = np.array([[.3, -.5, .2], [-.6, .1, .5], [.4, .2, -.6], [-.1, .2, -.1]])
    lo, hi = 0.0, 3.0
    p = lambda k: stats.f_oneway(*(noise + 10 + k * np.arange(4)[:, None])).pvalue          # noqa: E731
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p(mid) > 0.049998 else (lo, mid)
    data = tsv([[repr(float(v)) for v in r] for r in (noise + 10 + hi * np.arange(4)[:, None]).T])     # CRD: a column per treatment
    r = TestClient(app).post("/api/writeup/crd", json={"fields": fields("crd", data=data, names="")})
    text = r.json()["text"]
    assert "p = 0.05)" in text and "Treatments differed significantly" in text


def test_the_page_offers_the_button_for_these_analyses():
    js = open("static/app.js", encoding="utf8").read()
    offered = set(re.findall(r"'(\w+)'", js.split("WRITEUP_MODS = new Set([")[1].split("]")[0]))
    assert set(NEW) <= offered
    client = TestClient(app)
    for mid in offered:
        assert client.post(f"/api/writeup/{mid}", json={"fields": fields(mid)}).status_code == 200, mid


# ---------------------------------------------------------------- code review of the write-ups
def test_a_variable_or_contrast_called_P_is_not_a_p_value():
    data = tsv([["N", "P", "K"], [4.1, 9.0, 5], [5.2, 8.1, 7], [6.0, 7.2, 4], [7.1, 6.3, 6], [8.3, 4.9, 5]])
    res = run("corr", data=data, names="N, P, K")
    t = next(s for s in res.sections if s["type"] == "table" and s["heading"].startswith("Correlation coefficients"))
    x = np.array([[4.1, 9.0], [5.2, 8.1], [6.0, 7.2], [7.1, 6.3], [8.3, 4.9]])
    assert t["rows"][0][t["columns"].index("P")] == pytest.approx(np.corrcoef(x.T)[0, 1], abs=5e-5)
    sheet = tsv([["Treatment", "R1", "R2", "R3"], ["n0p0", 10, 11, 12], ["n0p1", 14, 15, 17], ["n1p0", 20, 21, 21], ["n1p1", 30, 32, 31]])
    for name in ("P", "p"):
        res = run("contrasts", data=sheet, contrasts=f"N: -1, -1, 1, 1\n{name}: -1, 1, -1, 1", names="")
        assert [r[3] for r in next(s for s in res.sections if s.get("heading") == "Treatment means and coefficients")["rows"]] == [-1, -1, 1, 1]
        assert [r[4] for r in next(s for s in res.sections if s.get("heading") == "Treatment means and coefficients")["rows"]] == [-1, 1, -1, 1]
        assert "the average mean of n0p1 and n1p1 was" in check(res)


def test_ammi_without_replication_variation():
    rng = np.random.default_rng(3)
    blocks = []
    for e in range(4):
        m = rng.normal(0, 1, (5, 3))
        m -= m.mean(axis=0)                                          # every replication has the same total
        blocks.append(tsv([[repr(float(50 + 5 * e + g + v)) for v in r] for g, r in enumerate(m)]))
    text = results(run("ammi", data="\n\n".join(blocks), names=""))
    assert "None" not in text and "Environments could not be tested" in text and "the effect of genotypes was" in text


@pytest.mark.parametrize("mid", ["dunnett", "contrasts", "ancova", "lattice"])
def test_values_far_below_0_0001_give_the_same_claims(mid):
    f = fields(mid)
    rows = [r.split("\t") for r in f["data"].splitlines()]
    tiny = [rows[0]] + [r[:-k] + [f"{float(v) * 1e-6:.10e}" for v in r[-k:]] for k in [4 if mid in ("dunnett", "contrasts") else 1] for r in rows[1:]]
    names = lambda t: re.sub(r"\d+(\.\d+)?(e-\d+)?", "#", t)                                       # noqa: E731
    small = run(mid, data=tsv(tiny))
    assert names(results(small)) == names(results(run(mid)))
    check(small)


def test_a_later_character_with_missing_plots_is_described():
    sheet = tsv([["Treatment", "Replication", "Yield", "Height"]] + [
        [t, r + 1, 10 + 3 * i + [.2, -.3, .1, .4][r], "" if (i, r) == (1, 3) else 50 + 5 * i + [1, -1, 2, .5][r]]
        for i, t in enumerate(["Control", "B", "C"]) for r in range(4)])
    m = methods(run("dunnett", data=sheet, design="crd", control="Control"))
    assert "3 treatments and 4 replications" in m and "For Height: " in m and "unequal replication (11 plots)" in m


def test_group_labels_stay_apart_beyond_26_groups():
    from opstat_engine.compare import _letters_for, group_labels, letter_groups
    labels = _letters_for(170)
    assert len(labels) >= 170 and len(set(labels)) == len(labels) and labels[:3] == ["a", "b", "c"] and labels[25:27] == ["z", "A"]
    assert group_labels("".join(labels[40:120])) == set(labels[40:120])
    means = list(np.arange(150, 0, -1.0))
    tags = letter_groups(means, lambda _: 2.5)
    for i in range(150):
        for j in range(i + 1, 150):
            assert bool(group_labels(tags[i]) & group_labels(tags[j])) == (means[i] - means[j] < 2.5)
