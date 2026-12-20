"""The thesis write-up is templated from the result's own tables: every number it quotes must appear in the
tables as displayed, the wording must follow p, and the treatments it names must be the right ones."""
import re

import pytest
from modules import BY_ID
from opstat_engine import __version__, writeup


def run(mid, **fields):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    return m["run"](f)


def displayed(res):
    """Every table cell as the table shows it, plus the numeric pieces inside strings ('< 0.0001', '12.3 ± 0.4')."""
    cells = set()
    for s in res.sections:
        if s["type"] == "table":
            for row in s["rows"]:
                for c in row:
                    cells.add(str(c))
                    cells.update(re.findall(r"\d+(?:\.\d+)?", str(c)))
    return cells


def results_text(w):
    return " ".join(p for b in w["blocks"] if b["heading"].startswith("Results") for p in b["paragraphs"])


def numbers_quoted(text):
    text = text.replace("at 5%", "")                 # the significance level is not a table value
    text = re.sub(r"\([a-c]\)", "", text)
    return re.findall(r"\d+(?:\.\d+)?", text)


@pytest.mark.parametrize("mid", ["rbd", "crd", "lsd", "factorial", "split", "strip", "splitsplit", "missrbd",
                                 "misslsd", "multichar", "thesis"])
def test_every_quoted_number_is_in_the_tables(mid):
    res = run(mid)
    w = writeup.build(res)
    shown = displayed(res)
    missing = [n for n in numbers_quoted(results_text(w)) if n not in shown]
    assert not missing, f"{mid}: {missing} not in the tables"
    assert "Draft text" in w["text"] and "Verify these results" in w["text"]
    assert f"SK Stat v{__version__} (https://sk-stat.vercel.app)" in w["text"]
    assert "Gomez, K. A., & Gomez, A. A. (1984)" in w["text"]


def test_rbd_example_names_the_right_treatments_and_methods():
    res = run("rbd")
    w = writeup.build(res)
    text = results_text(w)
    means = {r[0]: r[2] for r in res.raw_rows("Treatment means")}
    top, low = max(means, key=means.get), min(means, key=means.get)
    anova = {r[0]: r for r in res.raw_rows("ANOVA")}
    assert float(anova["Treatments"][5]) < 0.01 and "differed highly significantly" in text
    assert f"{top} recorded the highest mean ({round(means[top], 4)})" in text
    assert f"{low} the lowest ({round(means[low], 4)})" in text
    f = anova["Treatments"][4]
    assert f"F(4, 8) = {round(f, 4)}" in text and "p < 0.0001" in text
    cd = res.raw_rows("SE and C.D.")[0][3]
    assert f"critical difference at 5% was {round(cd, 4)}" in text
    cv = res.raw_rows("General")[0][1]
    assert f"coefficient of variation was {round(cv, 4)}%" in text
    methods = next(b for b in w["blocks"] if b["heading"].startswith("Statistical analysis"))["paragraphs"][0]
    assert "randomized block design (RBD) with 5 treatments and 3 replications" in methods
    assert "least significant difference (LSD)" in methods and "5% level" in methods


@pytest.mark.parametrize("method,phrase,ref", [("dmrt", "Duncan's multiple range test", "Duncan, D. B. (1955)"),
                                                ("tukey", "Tukey's honestly significant difference", "Tukey, J. W. (1949)"),
                                                ("lsd", "critical difference", "Panse, V. G.")])
def test_methods_and_references_follow_the_test_used(method, phrase, ref):
    w = writeup.build(run("rbd", method=method))
    methods = next(b for b in w["blocks"] if b["heading"].startswith("Statistical analysis"))["paragraphs"][0]
    refs = "\n".join(next(b for b in w["blocks"] if b["heading"] == "References")["paragraphs"])
    assert phrase in methods and ref in refs


def test_at_par_follows_the_grouping_letters():
    res = run("thesis")
    w = writeup.build(res)
    for b in w["blocks"]:
        if not b["heading"].startswith("Results"):
            continue
        ch = b["heading"].split(": ", 1)[1]
        grp = {r[0]: str(r[-1]) for r in next(s for s in res.sections if s["type"] == "table"
                                              and s["heading"].endswith(f"{ch}: mean comparison — LSD / C.D.")) ["rows"]}
        top = next(iter(grp))                    # rows come sorted from the highest mean
        par = [t for t in grp if t != top and set(grp[t]) & set(grp[top])]
        text = b["paragraphs"][0]
        assert f"{top} recorded the highest mean" in text
        assert ("statistically at par with" in text) == bool(par)
        for t in par:
            assert f"{t} (" in text.split("at par with")[1].split("while")[0].split(".")[0] + "."


def test_non_significant_result_makes_no_significance_claim():
    # a Latin square whose treatments do not differ (p = 0.2697); the module's own example now differs (p = 0.0007)
    res = run("lsd", data="10\t12\t14\t11\n13\t15\t10\t12\n15\t11\t12\t14\n12\t13\t15\t10")
    text = results_text(writeup.build(res))
    assert "did not differ significantly" in text
    assert "recorded the highest" not in text and "at par" not in text
    assert not re.search(r"highest[^.]*significantly", text.replace("did not differ significantly", ""))
    assert "Numerically, B had the highest mean (13.5)" in text
    res = run("multichar")                       # Grain: p = 0.1265, Straw: p = 0.0055
    w = writeup.build(res)
    grain = next(b for b in w["blocks"] if b["heading"].endswith("Grain"))["paragraphs"][0]
    straw = next(b for b in w["blocks"] if b["heading"].endswith("Straw"))["paragraphs"][0]
    assert "did not differ significantly for Grain" in grain and "recorded the highest" not in grain
    assert "differed highly significantly for Straw" in straw and "recorded the highest" in straw


def test_factorial_has_a_sentence_per_effect_and_the_right_layout():
    res = run("factorial")
    w = writeup.build(res)
    text = results_text(w)
    assert "Levels of Nitrogen differed highly significantly" in text
    assert "Levels of Variety differed highly significantly" in text
    assert "The Nitrogen x Variety interaction was significant" in text and "p = 0.0102" in text
    methods = next(b for b in w["blocks"] if b["heading"].startswith("Statistical analysis"))["paragraphs"][0]
    assert "6 treatment combinations (2 levels of Nitrogen × 3 levels of Variety) and 3 replications" in methods


def test_significance_threshold_wording():
    res = run("split")
    text = results_text(writeup.build(res))
    assert "Levels of Irrigation did not differ significantly" in text      # p = 0.0691
    assert "The Irrigation x Nitrogen interaction was significant" in text  # p = 0.0295 (not 'highly')
    assert "Levels of Nitrogen differed highly significantly" in text


def test_write_up_api(client):
    f = {fd["name"]: str(fd.get("default", "")) for fd in BY_ID["rbd"]["fields"]}
    r = client.post("/api/writeup/rbd", json={"fields": f})
    assert r.status_code == 200
    j = r.json()
    assert j["text"].startswith("Draft text") and [b["heading"] for b in j["blocks"]][0] == "Results"
    r = client.post("/api/writeup/t1", json={"fields": {k: str(v.get("default", "")) for k, v in
                                                        ((x["name"], x) for x in BY_ID["t1"]["fields"])}})
    assert r.status_code == 400 and "design analyses" in r.json()["detail"]
    assert client.post("/api/writeup/nope", json={"fields": {}}).status_code == 404
