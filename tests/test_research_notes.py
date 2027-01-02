"""research/ holds one note per source, named after its key in references.bib."""
import re
from pathlib import Path

import pytest

from anagnosis import cards
from anagnosis.extractors import ALL

RESEARCH = Path(__file__).parent.parent / "research"
NOTES = {p.stem: p.read_text(encoding="utf-8") for p in sorted(RESEARCH.glob("*.md"))}
PARTS = ["Link", "Read", "Claim", "Method", "What we take", "Cited by"]


def citing() -> dict[str, set[str]]:
    """The features that cite each key, as their source or as evidence on their card."""
    out: dict[str, set[str]] = {}
    for f in (f for e in ALL for f in e.features):
        for key in f.source.split(";"):
            out.setdefault(key, set()).add(f.name)
    for name, card in cards.texts().items():
        for e in card["evidence"]:
            out.setdefault(e["key"], set()).add(name)
    out.pop("anagnosis", None)  # our own definitions
    return out


def test_every_cited_key_has_a_note():
    assert set(citing()) <= set(NOTES), set(citing()) - set(NOTES)


def test_every_note_is_in_the_bibliography():
    keys = set(re.findall(r"@\w+\{([^,]+),", (RESEARCH / "references.bib").read_text(encoding="utf-8")))
    assert set(NOTES) <= keys, set(NOTES) - keys


@pytest.mark.parametrize("key", NOTES)
def test_a_note_has_its_parts_and_names_the_features_that_cite_it(key):
    parts = re.findall(r"^\*\*([^*]+):\*\* (.+)$", NOTES[key], re.M)
    assert [name for name, _ in parts] == PARTS
    cited_by = dict(parts)["Cited by"]
    assert (set() if cited_by == "no feature" else set(cited_by.split(", "))) == citing().get(key, set())
