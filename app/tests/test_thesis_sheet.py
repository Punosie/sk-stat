"""The thesis-set analyses read the one-row-per-plot sheet: every result table must equal the table from the
block-per-character / block-per-environment input (same engine, same numbers)."""
import numpy as np
import pytest
from helpers import tsv
from modules import BY_ID, SAMPLE_ENV, SAMPLE_TRAITS
from opstat_engine.common import parse_blocks

TOL = 1e-12


def run(mid, **fields):
    m = BY_ID[mid]
    f = {fd["name"]: str(fd.get("default", "")) for fd in m["fields"]}
    f.update(fields)
    return m["run"](f)


def tables(res):
    return [s for s in res.sections if s["type"] == "table"]


def assert_same(a, b):
    ta, tb = tables(a), tables(b)
    assert len(ta) == len(tb) and ta
    for x, y in zip(ta, tb):
        assert x["_columns"] == y["_columns"]
        assert len(x["_raw"]) == len(y["_raw"])
        for ra, rb in zip(x["_raw"], y["_raw"]):
            assert len(ra) == len(rb)
            for u, v in zip(ra, rb):
                if isinstance(u, (int, float, np.floating)) and isinstance(v, (int, float, np.floating)) \
                        and not isinstance(u, bool):
                    assert u == pytest.approx(v, abs=TOL, rel=TOL, nan_ok=True), (x["heading"], ra, rb)
                else:
                    assert u == v, (x["heading"], ra, rb)


CHARS = ["Plant height", "Tillers", "Yield"]
GENOS = [f"G{i + 1}" for i in range(6)]


def trait_sheet():
    blocks = parse_blocks(SAMPLE_TRAITS)
    rows = [["Genotype", "Replication"] + CHARS]
    for g in range(6):
        for k in range(3):
            rows.append([GENOS[g], k + 1] + [b[g][k] for b in blocks])
    return tsv(rows)


def env_sheet(order=("Genotype", "Environment")):
    blocks = parse_blocks(SAMPLE_ENV)
    envs = ["E1", "E2", "E3"]
    if order[0] == "Genotype":
        rows = [["Genotype", "Environment", "Replication", "Yield"]]
        rows += [[GENOS[g] if g < 5 else "G6", envs[e], k + 1, blocks[e][g][k]]
                 for g in range(5) for e in range(3) for k in range(3)]
    else:
        rows = [["Location", "Genotype", "Replication", "Yield"]]
        rows += [[envs[e], f"G{g + 1}", k + 1, blocks[e][g][k]] for e in range(3) for g in range(5) for k in range(3)]
    return tsv(rows)


@pytest.mark.parametrize("mid", ["genparam", "gcorr", "path", "d2"])
def test_character_analyses_sheet_equals_blocks(mid):
    extra = {"genotypes": ", ".join(GENOS)} if mid == "d2" else {}
    a = run(mid, data=trait_sheet(), names="", **extra)
    b = run(mid, data=SAMPLE_TRAITS, names=", ".join(CHARS), **extra)
    assert_same(a, b)
    if mid == "path":
        assert_same(run(mid, data=trait_sheet(), level="p"), run(mid, data=SAMPLE_TRAITS, names=", ".join(CHARS), level="p"))


@pytest.mark.parametrize("order", [("Genotype", "Environment"), ("Location", "Genotype")])
@pytest.mark.parametrize("mid", ["pooled", "stability"])
def test_environment_analyses_sheet_equals_blocks(mid, order):
    blocks_text = "\n\n".join("\n".join("\t".join(str(v) for v in row) for row in b[:5])
                               for b in parse_blocks(SAMPLE_ENV))
    names = ", ".join(f"G{i + 1}" for i in range(5))
    a = run(mid, data=env_sheet(order), names="")
    b = run(mid, data=blocks_text, names=names)
    assert_same(a, b)


def test_blocks_with_row_labels_still_work():
    labelled = "\n\n".join("\n".join(f"{GENOS[i]}\t" + "\t".join(str(v) for v in row) for i, row in enumerate(b))
                           for b in parse_blocks(SAMPLE_TRAITS))
    a = run("genparam", data=labelled, names=", ".join(CHARS))
    b = run("genparam", data=SAMPLE_TRAITS, names=", ".join(CHARS))
    assert_same(a, b)


def test_sheet_errors_are_clear():
    bad = tsv([["Genotype", "Replication", "A", "B"], ["x", 1, 1, 2], ["x", 2, 2, 3], ["y", 1, 3, 4]])
    with pytest.raises(ValueError, match="every genotype needs every replication|no value"):
        run("genparam", data=bad + "\ny\t2\t\t5", names="")
    with pytest.raises(ValueError, match="two factor columns"):
        run("pooled", data=trait_sheet())


def test_thesis_set_runs_every_part_and_matches_stand_alone():
    res = run("thesis", data=trait_sheet(), dependent="")
    heads = [s["heading"] for s in tables(res)]
    for part in ("1. ANOVA", "2. Genetic parameters", "3. Correlations", "4. Path analysis (genotypic)",
                 "4. Path analysis (phenotypic)"):
        assert any(h.startswith(part) for h in heads), part
    stand = run("genparam", data=SAMPLE_TRAITS, names=", ".join(CHARS))
    assert_same_table(res, "2. Genetic parameters — Variability", stand, "Variability")
    path = run("path", data=SAMPLE_TRAITS, names=", ".join(CHARS))
    assert_same_table(res, "4. Path analysis (genotypic) — Summary", path, "Summary")
    assert res.tabs == CHARS
    assert any("verify" in s.get("text", "").lower() for s in res.sections if s["type"] == "note")


def test_thesis_set_dependent_character_can_be_chosen():
    res = run("thesis", data=trait_sheet(), dependent="Tillers")
    stand = run("path", data="\n\n".join(_block(i) for i in (0, 2, 1)), names="Plant height, Yield, Tillers")
    assert_same_table(res, "4. Path analysis (genotypic) — Summary", stand, "Summary")


def _block(i):
    return "\n".join("\t".join(str(v) for v in row) for row in parse_blocks(SAMPLE_TRAITS)[i])


def assert_same_table(a, ha, b, hb):
    x = next(s for s in tables(a) if ha.lower() in s["heading"].lower())
    y = next(s for s in tables(b) if hb.lower() in s["heading"].lower())
    assert x["_columns"] == y["_columns"] and len(x["_raw"]) == len(y["_raw"])
    for ra, rb in zip(x["_raw"], y["_raw"]):
        for u, v in zip(ra, rb):
            if isinstance(u, (int, float, np.floating)) and not isinstance(u, bool):
                assert u == pytest.approx(v, abs=TOL, rel=TOL, nan_ok=True)
            else:
                assert u == v


def test_summary_across_characters_matches_per_character_anova():
    from scipy import stats
    res = run("multichar", data=trait_sheet().replace("Genotype", "Treatment"), t="6", r="3", k="3", design="rbd")
    summ = next(s for s in tables(res) if s["heading"].startswith("Summary across characters"))
    assert summ["_columns"][:2] == ["Character", "Mean ± SE(m)"]
    for row in summ["_raw"]:
        ch = row[0]
        anova = res.raw_rows(f"{ch}: ANOVA")
        trt = next(r for r in anova if r[0] == "Treatments")
        err = next(r for r in anova if r[0] == "Error")
        mse, dfe = err[3], err[1]
        vals = np.array(parse_blocks(SAMPLE_TRAITS)[CHARS.index(ch)])
        gm = float(vals.mean())
        sem = (mse / 3) ** 0.5
        assert row[1] == f"{gm:.4f} ± {sem:.4f}"
        assert row[2] == pytest.approx(stats.t.ppf(0.975, dfe) * (2 * mse / 3) ** 0.5, abs=1e-9)
        assert row[3] == pytest.approx(mse ** 0.5 / gm * 100, abs=1e-9)
        assert row[4] == pytest.approx(trt[4], abs=1e-12)
        assert row[5] == pytest.approx(trt[5], abs=1e-12)
        assert row[5] == pytest.approx(stats.f.sf(trt[4], 5, dfe), abs=5e-5)
