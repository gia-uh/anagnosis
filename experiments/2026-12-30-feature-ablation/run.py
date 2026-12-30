"""What each scored feature adds: its weight, how well it ranks texts alone, and what its scale loses without it.

Run: uv run python experiments/2026-12-30-feature-ablation/run.py
Reads the feature caches of experiments/2026-10-21-calibration-en and -es (run those first). Writes results.json
and src/anagnosis/card_values.json, the numbers that `anagnosis features NAME` prints.
"""
import json
import os
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")  # one thread per worker; must be set before numpy loads
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np

from anagnosis.calibrate import fit
from anagnosis.corpora import load

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CARD_VALUES = ROOT / "src" / "anagnosis" / "card_values.json"
CORPORA = {"en": ["en-school-readers", "en-school-years"], "es": ["es-storyweaver", "es-cuba-grades"]}
AOA = ["aoa_mean", "aoa_p90", "aoa_late_share"]
LENGTH = ["letters_per_word", "syllables_per_word", "long_word_share"]
SCALES = {"lexical": [*AOA, "rare_word_share", *LENGTH],
          "syntactic": ["clauses_per_sentence", "mean_dependency_distance"]}
# Features that measure nearly the same thing cover for each other when only one is left out.
GROUPS = {"lexical": {"age of acquisition": AOA, "word length": LENGTH,
                      "word length and rare words": [*LENGTH, "rare_word_share"]}, "syntactic": {}}
FOLDS = 5
STEPS = 1000  # a third of the package default; the README says how far the results move
BOOT = 2000
BLOCK = 100  # resamples per task; each block has its own seed, so the result does not depend on WORKERS
WORKERS = min(6, os.cpu_count() or 1)


def ranks(x):
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    return ((upper - counts + 1 + upper) / 2)[inv]


def unit(x):
    """Ranks, centred and scaled so that the product of two of them is their Spearman."""
    r = ranks(x)
    r = r - r.mean()
    size = np.sqrt(r @ r)
    return r / size if size else np.full(len(r), np.nan)


def with_level(scores, y, controls):
    """For each score, its Spearman with the level: alone, and with the ranks of each control held constant in turn."""
    shared, out = [unit(v) for v in (y, *controls)], []
    for x in scores:
        ok = ~np.isnan(x)
        ry, *held = shared if ok.all() else [unit(v[ok]) for v in (y, *controls)]
        rx = unit(x[ok])
        xy, row = rx @ ry, []
        for rl in held:
            xl, yl = rx @ rl, ry @ rl
            rest = (1 - xl ** 2) * (1 - yl ** 2)
            row.append((xy - xl * yl) / rest ** 0.5 if rest > 1e-12 else np.nan)
        out.append((xy, *row))
    return np.array(out)


def read(lang):
    values, corpus, level, book, length, per_sentence, levels = [], [], [], [], [], [], {}
    for name in CORPORA[lang]:
        c = load(ROOT / "corpora" / name)
        cache = ROOT / "experiments" / f"2026-10-21-calibration-{lang}" / "data" / f"features-{name}.jsonl"
        with open(cache, encoding="utf-8") as f:
            rows = {r["id"]: r for r in map(json.loads, f)}
        levels[name] = c.levels
        for d in c.docs:
            values.append(rows[d.id])
            corpus.append(name)
            level.append(d.level)
            length.append(len(d.text.split()))
            per_sentence.append(rows[d.id]["words_per_sentence"])
            book.append(f"{name}/{d.group or d.id}")
    X = {f: np.array([np.nan if r.get(f) is None else r[f] for r in values], float) for fs in SCALES.values() for f in fs}
    fold = np.array([zlib.crc32(b.encode()) % FOLDS for b in book])
    return X, np.array(corpus), np.array(level), np.array(book), np.array([length, per_sentence], float), fold, levels


def variants(scale):
    """Every subset of a scale's features to fit, by name; the empty name is the whole scale."""
    out = {"": SCALES[scale], **{f: [g for g in SCALES[scale] if g != f] for f in SCALES[scale]}}
    return out | {name: [g for g in SCALES[scale] if g not in left_out] for name, left_out in GROUPS[scale].items()}


def fit_one(task):
    """Scores of the texts of one fold, fitted on the others; with fold None, the weights of a fit on every text."""
    X, corpus, level, fold, n_levels, k = task
    train = fold != k if k is not None else np.ones(len(fold), bool)
    m = fit(X[train], corpus[train], level[train], n_levels, [1] * X.shape[1], steps=STEPS)
    if k is None:
        return m.weights * m.std
    return (np.where(np.isnan(X[~train]), m.mean, X[~train]) - m.mean) @ m.weights


def resample(task):
    """The statistics of every score in one block of resamples of whole books."""
    seed, scores, y, controls, members = task
    rng, out = np.random.default_rng(seed), []
    for _ in range(BLOCK):
        i = np.concatenate([members[b] for b in rng.integers(len(members), size=len(members))])
        out.append(with_level([s[i] for s in scores], y[i], controls[:, i]))
    return np.array(out)


def cell(value, draws):
    return {"value": round(float(value), 4) + 0.0, "ci95": [round(float(q), 4) + 0.0 for q in np.nanpercentile(draws, [2.5, 97.5])]}


def main():
    features = {f: {"scale": s, "weight": {}, "corpora": {}} for s, fs in SCALES.items() for f in fs}
    out = {"steps": STEPS, "scales": {s: {} for s in SCALES},
           "scales_at_equal_sentence_length": {s: {} for s in SCALES}, "without_group": {}, "features": features}
    with ProcessPoolExecutor(WORKERS) as pool:
        for lang in CORPORA:
            X, corpus, level, book, controls, fold, levels = read(lang)
            n_levels = {n: len(ls) for n, ls in levels.items()}
            names = [(s, v) for s in SCALES for v in variants(s)]
            tasks = [(np.column_stack([X[f] for f in variants(s)[v]]), corpus, level, fold, n_levels, k)
                     for s, v in names for k in [*range(FOLDS), *([None] if v == "" else [])]]
            fitted, score = iter(pool.map(fit_one, tasks)), {}
            for s, v in names:
                score[s, v] = np.empty(len(level))
                for k in range(FOLDS):
                    score[s, v][fold == k] = next(fitted)
                if v == "":
                    for f, w in zip(SCALES[s], next(fitted)):
                        features[f]["weight"][lang] = round(float(w), 4)
            score |= {("alone", f): X[f] for f in features}
            keys = list(score)
            for name in CORPORA[lang]:
                at = np.flatnonzero(corpus == name)
                y, held, b = level[at].astype(float), controls[:, at], book[at]
                scores = [score[k][at] for k in keys]
                members = [np.flatnonzero(b == u) for u in np.unique(b)]
                draws = np.concatenate(list(pool.map(resample, [(seed, scores, y, held, members) for seed in range(BOOT // BLOCK)])))
                values = with_level(scores, y, held)
                value, drawn = dict(zip(keys, values[:, 0])), dict(zip(keys, draws[:, :, 0].T))
                at_equal = {kind: {k: cell(values[i, j], draws[:, i, j]) for i, k in enumerate(keys)}
                            for j, kind in enumerate(("length", "sentence_length"), start=1)}
                for s in SCALES:
                    out["scales"][s][name] = cell(value[s, ""], drawn[s, ""])
                    out["scales_at_equal_sentence_length"][s][name] = at_equal["sentence_length"][s, ""]
                    change = {v: cell(value[s, v] - value[s, ""], drawn[s, v] - drawn[s, ""]) for v in variants(s) if v}
                    for v, c in change.items():
                        if v in GROUPS[s]:
                            out["without_group"].setdefault(v, {})[name] = c
                            continue
                        medians = {str(label): round(float(np.nanmedian(X[v][at][y == l])), 3)
                                   for l, label in enumerate(levels[name]) if (y == l).any()}
                        features[v]["corpora"][name] = {"alone": cell(value["alone", v], drawn["alone", v]),
                                                        "alone_at_equal_length": at_equal["length"]["alone", v],
                                                        "alone_at_equal_sentence_length": at_equal["sentence_length"]["alone", v],
                                                        "scale_change_without_it": c, "median_by_level": medians}
    (HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    card = {"experiment": f"experiments/{HERE.name}", "features": features}
    CARD_VALUES.write_text(json.dumps(card, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
