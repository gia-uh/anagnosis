"""Two readings of the Fernández Huerta formula, ranked against the Spanish corpus labels.

Fernández Huerta (1959) is 206.84 - 0.60 P - 1.02 F, with P the syllables per 100 words.
The package reads F as words per sentence, like the Flesch formula it adapts. The 1959 text
defines F as sentences per 100 words (Fernández Vivanco and Sanfilippo 2025, p. 35).
This compares both readings on es-storyweaver (every level, level 5 first as the easiest,
after #8) and es-cuba-grades (verse parsed by stanza, after #9).

Run: uv run python experiments/2026-12-09-fernandez-huerta-variant/run.py
Only the surface features are computed, so the age-of-acquisition norms are not needed.
Writes data/features-<corpus>.jsonl (cached) and results.json, and prints the table in README.md.
"""
import json
import math
from pathlib import Path

import numpy as np

from anagnosis.calibrate import spearman
from anagnosis.corpora import load
from anagnosis.doc import segment
from anagnosis.extractors import Surface
from anagnosis.features import table

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CORPORA = ["es-storyweaver", "es-cuba-grades"]


def package(wps, spw):
    """The package's reading: F is words per sentence."""
    return 206.84 - 60 * spw - 1.02 * wps


def literal(wps, spw):
    """The 1959 reading: F is sentences per 100 words."""
    return 206.84 - 60 * spw - 1.02 * (100 / wps)


def features(name):
    path = HERE / "data" / f"features-{name}.jsonl"
    c = load(ROOT / "corpora" / name)
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for d in c.docs:
                row = table(segment(d.text, c.lang, []), [Surface()], "document")[0]
                f.write(json.dumps({"id": d.id, **row}) + "\n")
    with open(path, encoding="utf-8") as f:
        rows = {r["id"]: r for r in map(json.loads, f)}
    return c, [rows[d.id] for d in c.docs]


def main():
    out = {}
    for name in CORPORA:
        c, rows = features(name)
        keep = [(d, r) for d, r in zip(c.docs, rows) if r.get("words_per_sentence") and r.get("syllables_per_word")]
        level = np.array([d.level for d, _ in keep])
        wps = np.array([r["words_per_sentence"] for _, r in keep])
        spw = np.array([r["syllables_per_word"] for _, r in keep])
        # The package's own feature must match the package reading recomputed here.
        assert all(math.isclose(r["fernandez_huerta"], package(r["words_per_sentence"], r["syllables_per_word"]))
                   for _, r in keep)
        # Both scores read "higher is easier", so their sign is flipped to rank against the level.
        out[name] = {
            "levels": c.levels,
            "n": {lv: int((level == i).sum()) for i, lv in enumerate(c.levels)},
            "spearman_with_level": {
                "package (words per sentence)": round(spearman(-package(wps, spw), level), 2),
                "literal 1959 (sentences per 100 words)": round(spearman(-literal(wps, spw), level), 2),
            },
        }
        print(f"{name}, {len(keep)} texts: " + ", ".join(f"{lv} {n}" for lv, n in out[name]["n"].items()))
    (HERE / "results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("| reading of F | " + " | ".join(CORPORA) + " |")
    print("|---|" + "---|" * len(CORPORA))
    for k in out[CORPORA[0]]["spearman_with_level"]:
        print(f"| {k} | " + " | ".join(f"{out[n]['spearman_with_level'][k]:.2f}" for n in CORPORA) + " |")


if __name__ == "__main__":
    main()
