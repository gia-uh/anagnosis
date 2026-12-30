import json

import pytest

from anagnosis.cli import main
from anagnosis.doc import segment
from anagnosis.extractors import ALL
from anagnosis.features import table
from anagnosis.late_words import late_words, render

TEXT = "# Título\n\nLa niña lee un *libro*. El perro come pan.\n\nLa jurisprudencia interpreta la norma. La norma ayuda.\n"


def test_words_come_latest_first_with_their_place(tiny_norms):
    r = late_words(segment(TEXT, "es"), 3)
    assert [(w["word"], w["age"], w["count"]) for w in r["words"]] == [("jurisprudencia", 11.0, 1), ("interpretar", 9.5, 1), ("norma", 8.0, 2)]
    assert [TEXT[w["start"]:w["end"]] for w in r["words"]] == ["jurisprudencia", "interpreta", "norma"]
    assert {w["line"] for w in r["words"]} == {5}
    assert r["words"][0]["context"] == "La jurisprudencia interpreta la norma."


def test_a_long_context_is_cut_and_loses_its_markup(tiny_norms):
    text = "Ayer por la tarde, después de la lluvia, el perro **comió** pan en la cocina de la casa grande del pueblo."
    context = next(w for w in late_words(segment(text, "es"), 10)["words"] if w["word"] == "perro")["context"]
    assert context == "…después de la lluvia, el perro comió pan en la cocina…"


def test_the_words_are_the_ones_the_features_count(tiny_norms):
    doc = segment(TEXT, "es")
    r, row = late_words(doc, 100), table(doc, ALL, "document")[0]
    n = sum(w["count"] for w in r["words"])
    assert sum(w["age"] * w["count"] for w in r["words"]) / n == pytest.approx(row["aoa_mean"])
    assert n / r["content_words"] == pytest.approx(row["aoa_coverage"])
    assert n + sum(r["not_in_norms"].values()) == r["content_words"]


def test_a_fixed_expression_is_marked_not_removed(tiny_norms, tmp_path):
    from anagnosis import norms
    with open(tmp_path / "aoa-es.tsv", "a", encoding="utf-8") as f:
        f.write("embargo\t10.2\n")
    norms.load.cache_clear()
    alone, inside = (late_words(segment(t, "es"), 10) for t in ("El juez ordenó el embargo.", "El perro, sin embargo, come pan."))
    assert [w["in_fixed_expression"] for w in alone["words"] if w["word"] == "embargo"] == [0]
    assert [w["in_fixed_expression"] for w in inside["words"] if w["word"] == "embargo"] == [1]
    assert "embargo *" in render(inside) and "fixed expression" in render(inside)
    assert "fixed expression" not in render(alone)


def test_words_outside_the_norms_are_named(tiny_norms):
    r = late_words(segment("El perro duerme.", "es"), 10)
    assert r["not_in_norms"] == {"duerme": 1}
    assert "1 of 2 content words are not in the norms" in render(r) and "duerme" in render(r)


def test_command_prints_a_table_or_one_object_per_file(tiny_norms, tmp_path, capsys):
    f = tmp_path / "t.md"
    f.write_text(TEXT, encoding="utf-8")
    assert main(["words", str(f), str(f), "--lang", "es", "--top", "1"]) == 0
    out = capsys.readouterr().out
    assert out.count(str(f)) == 2 and out.count("11.0") == 2 and "interpretar" not in out
    assert main(["words", str(f), "--lang", "es", "--format", "jsonl"]) == 0
    r = json.loads(capsys.readouterr().out)
    assert r["file"] == str(f) and r["words"][0]["word"] == "jurisprudencia"


def test_english(tiny_norms):
    r = late_words(segment("The dog eats bread. The statute is old.", "en"), 1)
    assert r["words"][0]["word"] == "statute"


def test_errors(tiny_norms, tmp_path, capsys):
    empty = tmp_path / "empty.md"
    empty.write_text("# Solo un título\n", encoding="utf-8")
    assert main(["words", str(empty), "--lang", "es"]) == 1
    assert main(["words", str(tmp_path / "nope.md"), "--lang", "es"]) == 2
    with pytest.raises(SystemExit):
        main(["words", str(empty), "--lang", "es", "--top", "0"])
