"""Two readings of the Fernández Huerta formula, ranked against the StoryWeaver levels.

Fernández Huerta (1959) is 206.84 - 0.60 P - 1.02 F, with P the syllables per 100 words.
The package reads F as words per sentence, like the Flesch formula it adapts. The 1959 text
defines F as sentences per 100 words (Fernández Vivanco and Sanfilippo 2025, p. 35).
This compares both readings on es-storyweaver, levels 1 to 4. Level 5 is left out until
issue #8 settles where it goes, and es-cuba-grades until issue #9 settles how verse is split.

Run: uv run python experiments/2026-12-09-fernandez-huerta-variant/run.py
Only the surface features are computed, so the age-of-acquisition norms are not needed.
Writes data/features-es-storyweaver.jsonl (cached) and results.json, and prints the table in README.md.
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
CORPUS = "es-storyweaver"
LEVELS = ["level1", "level2", "level3", "level4"]


def package(wps, spw):
    """The package's reading: F is words per sentence."""
    return 206.84 - 60 * spw - 1.02 * wps


def literal(wps, spw):
    """The 1959 reading: F is sentences per 100 words."""
    return 206.84 - 60 * spw - 1.02 * (100 / wps)


def features():
    path = HERE / "data" / f"features-{CORPUS}.jsonl"
    c = load(ROOT / "corpora" / CORPUS)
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
    c, rows = features()
    keep = [(d, r) for d, r in zip(c.docs, rows)
            if c.levels[d.level] in LEVELS and r.get("words_per_sentence") and r.get("syllables_per_word")]
    level = np.array([d.level for d, _ in keep])
    wps = np.array([r["words_per_sentence"] for _, r in keep])
    spw = np.array([r["syllables_per_word"] for _, r in keep])
    # The package's own feature must match the package reading recomputed here.
    assert all(math.isclose(r["fernandez_huerta"], package(r["words_per_sentence"], r["syllables_per_word"]))
               for _, r in keep)
    # Both scores read "higher is easier", so their sign is flipped to rank against the level.
    out = {
        "corpus": CORPUS,
        "levels": LEVELS,
        "n": {lv: int((level == c.levels.index(lv)).sum()) for lv in LEVELS},
        "spearman_with_level": {
            "package (words per sentence)": round(spearman(-package(wps, spw), level), 2),
            "literal 1959 (sentences per 100 words)": round(spearman(-literal(wps, spw), level), 2),
        },
    }
    (HERE / "results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"{CORPUS}, {len(keep)} stories, levels 1-4: " + ", ".join(f"{lv} {n}" for lv, n in out["n"].items()))
    print("| reading of F | Spearman with level |")
    print("|---|---|")
    for k, v in out["spearman_with_level"].items():
        print(f"| {k} | {v:.2f} |")


if __name__ == "__main__":
    main()
