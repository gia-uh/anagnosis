"""Null subjects in the Spanish corpora: how often the main clause leaves its 3rd-person subject out,
and whether that adds anything to sentence length, story length and dependency distance.

The count is null_subject_share (src/anagnosis/lang/es.py), read from the parse of es_core_news_sm with
rules for its frequent errors. The parse alone (rules=False) is reported as the baseline. hand-check.jsonl
holds the sentences checked by hand for the precision in README.md; this script does not read it.

Run: uv run python experiments/2026-12-26-null-subjects/run.py
Only the surface and syntax features are computed, so the age-of-acquisition norms are not needed.
Writes data/rows-<corpus>.jsonl (cached), data/removed-by-rules.json (a sample to check by hand) and results.json.
"""
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

from anagnosis.corpora import load
from anagnosis.doc import segment
from anagnosis.extractors import Surface, Syntax
from anagnosis.features import table
from anagnosis.lang.es import main_clause_subject

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CORPORA = ["es-storyweaver", "es-cuba-grades"]
BOOT = 2000
CONTROLS = ["words_per_sentence", "words", "mean_dependency_distance"]


def rows(name):
    path = HERE / "data" / f"rows-{name}.jsonl"
    c = load(ROOT / "corpora" / name)
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for d in c.docs:
                doc = segment(d.text, c.lang, [])
                row = table(doc, [Surface(), Syntax()], "document")[0]
                kinds = [(main_clause_subject(s.span, rules=False), main_clause_subject(s.span), s.span.text)
                         for s in doc.sentences]
                f.write(json.dumps({
                    "id": d.id, "level": d.level, "group": d.group or d.id,
                    "words": sum(not t.is_punct and not t.is_space for s in doc.sentences for t in s.span),
                    "null_subject_share": row["null_subject_share"],
                    "parse_only_share": (sum(a == "null" for a, _, _ in kinds) / n
                                         if (n := sum(a is not None for a, _, _ in kinds)) else None),
                    **{k: row[k] for k in CONTROLS if k in row},
                    "kinds": [[a, b] for a, b, _ in kinds],
                    "removed": [t.replace("\n", " ").strip() for a, b, t in kinds if a == "null" and b != "null"],
                }, ensure_ascii=False) + "\n")
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def ranks(x):
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    return ((upper - counts + 1 + upper) / 2)[inv]


def spearman(a, b):
    return float(np.corrcoef(ranks(a), ranks(b))[0, 1])


def partial(a, b, z):
    """Rank correlation of a and b after removing the linear effect of z's rank from both ranks."""
    a, b, z = ranks(a), ranks(b), ranks(z)
    ra, rb = a - np.polyval(np.polyfit(z, a, 1), z), b - np.polyval(np.polyfit(z, b, 1), z)
    return float(np.corrcoef(ra, rb)[0, 1])


def interval(stat, groups, rng):
    """95% bootstrap interval of stat(idx), resampling whole books."""
    books = np.unique(groups)
    members = {g: np.flatnonzero(groups == g) for g in books}
    vals = [stat(np.concatenate([members[g] for g in rng.choice(books, len(books))])) for _ in range(BOOT)]
    return [round(float(np.nanpercentile(vals, 2.5)), 3), round(float(np.nanpercentile(vals, 97.5)), 3)]


def with_ci(stat, groups, rng):
    return {"value": round(stat(np.arange(len(groups))), 3), "ci95": interval(stat, groups, rng)}


def main():
    out, removed = {}, []
    for name in CORPORA:
        rng = np.random.default_rng(17)
        rs = [r for r in rows(name) if r["null_subject_share"] is not None]
        removed += [(name, t) for r in rows(name) for t in r["removed"]]
        x = np.array([r["null_subject_share"] for r in rs])
        base = np.array([r["parse_only_share"] for r in rs])
        lv = np.array([r["level"] for r in rs], float)
        g = np.array([r["group"] for r in rs])
        ctl = {k: np.array([r[k] for r in rs], float) for k in CONTROLS}
        moves = Counter(f"{a}->{b}" for r in rows(name) for a, b in r["kinds"] if a != b)
        out[name] = {
            "texts": len(rs),
            "main_clauses": sum(b is not None for r in rows(name) for _, b in r["kinds"]),
            "mean_share": {"rules": round(float(x.mean()), 3), "parse only": round(float(base.mean()), 3)},
            "spearman_with_level": {
                "rules": with_ci(lambda i: spearman(x[i], lv[i]), g, rng),
                "parse only": with_ci(lambda i: spearman(base[i], lv[i]), g, rng),
            },
            "partial_with_level": {k: with_ci(lambda i, z=z: partial(x[i], lv[i], z[i]), g, rng) for k, z in ctl.items()},
            "spearman_with": {k: round(spearman(x, z), 3) for k, z in ctl.items()},
            "controls_with_level": {k: round(spearman(z, lv), 3) for k, z in ctl.items()},
            "rule_changes": dict(sorted(moves.items())),
        }
        print(f"{name}: {len(rs)} texts, share {x.mean():.2f} (parse only {base.mean():.2f}), "
              f"Spearman with level {out[name]['spearman_with_level']['rules']['value']:+.2f}")
    random.seed(26)
    (HERE / "data" / "removed-by-rules.json").write_text(
        json.dumps(random.sample(removed, 30), ensure_ascii=False, indent=0), encoding="utf-8")
    (HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
