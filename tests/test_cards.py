import json
import re
from pathlib import Path

from anagnosis import cards
from anagnosis.calibrate import DIMENSIONS
from anagnosis.cli import main

ROOT = Path(__file__).parent.parent
SCORED = {f: scale for scale, fs in DIMENSIONS.items() for f in fs}


def test_every_scored_feature_has_a_card_and_nothing_else_does():
    assert set(cards.texts()) == set(SCORED)
    assert {f: v["scale"] for f, v in cards.values()["features"].items()} == SCORED


def test_every_card_cites_evidence_that_is_in_the_bibliography():
    keys = set(re.findall(r"@\w+\{([^,]+),", (ROOT / "research" / "references.bib").read_text(encoding="utf-8")))
    for name, card in cards.texts().items():
        assert card["origin"] and card["missing"] and card["evidence"], name
        for e in card["evidence"]:
            assert e["key"] in keys and e["page"] and e["language"] and e["finding"], (name, e["key"])


def test_the_numbers_are_the_ones_the_experiment_reports():
    results = ROOT / cards.values()["experiment"] / "results.json"
    assert cards.values()["features"] == json.loads(results.read_text(encoding="utf-8"))["features"]


def test_a_card_shows_evidence_gaps_and_numbers(capsys):
    assert main(["features", "rare_word_share"]) == 0
    out = capsys.readouterr().out
    assert "Source: speer2022" in out and "(chen2016, p. 88)" in out and "What is missing:" in out
    assert re.search(r"es-storyweaver +0\.03 \[-0\.03, 0\.08\] +0\.03 \[-0\.02, 0\.09\] +0\.06 \[0\.01, 0\.11\]", out)
    assert re.search(r"without it.*es-storyweaver +0\.000 \[0\.000, 0\.000\]", out, re.S)
    assert "A weight of 0 means" in out and "-0.000" not in out


def test_no_card_is_wider_than_its_limit(capsys):
    for name in SCORED:
        assert main(["features", name]) == 0
    assert max(map(len, capsys.readouterr().out.splitlines())) <= cards.WIDTH


def test_a_feature_with_weight_has_no_note_about_zero(capsys):
    assert main(["features", "aoa_p90"]) == 0
    assert "A weight of 0 means" not in capsys.readouterr().out


def test_a_feature_outside_the_scales_says_so(capsys):
    assert main(["features", "mtld"]) == 0
    out = capsys.readouterr().out
    assert "mccarthy2010" in out and "Measured, not scored" in out


def test_an_unknown_feature_exits_2(capsys):
    assert main(["features", "nope"]) == 2
    assert "nope" in capsys.readouterr().err
