"""Three checks on the fitted scales: long-word share alone, bands of neighbouring levels, and how far the
Spanish formulas repeat each other.

Run: uv run python experiments/2026-12-30-baselines-and-intervals/run.py
Reads the feature caches of experiments/2026-10-21-calibration-en and -es (run those first) and writes
results.json. The scales are fitted out of fold exactly as in experiments/2026-10-21-scales-vs-formulas.
"""
import json
import os
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from anagnosis.calibrate import fit
from anagnosis.corpora import load

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CORPORA = {"en": ["en-school-readers", "en-school-years"], "es": ["es-storyweaver", "es-cuba-grades"]}
FITTED = {
    "lexical": ["aoa_mean", "aoa_p90", "aoa_late_share", "rare_word_share",
                "letters_per_word", "syllables_per_word", "long_word_share"],
    "syntactic": ["clauses_per_sentence", "mean_dependency_distance"],
}
# Each formula oriented so that a higher value means a harder text.
FORMULAS = {"en": {"flesch_kincaid_grade": 1, "flesch_reading_ease": -1},
            "es": {"fernandez_huerta": -1, "szigriszt_pazos": -1, "crawford": 1}}
FOLDS = 5
BOOT = 2000
BLOCK = 100  # resamples per task; each block has its own seed, so the result does not depend on WORKERS
WORKERS = min(6, os.cpu_count() or 1)
MIN_TEXTS = 3  # per level, for a band to be computed
MIN_BOOKS = 2  # per level, for a band to get an interval: with one book, level and book cannot be told apart


def matrix(rows, names):
    return np.array([[np.nan if r.get(k) is None else r[k] for k in names] for r in rows], float)


def ranks(x):
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    return ((upper - counts + 1 + upper) / 2)[inv]


def spearman(a, b):
    ok = ~(np.isnan(a) | np.isnan(b))
    a, b = ranks(a[ok]), ranks(b[ok])
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 1 and a.std() and b.std() else float("nan")


def ordered(v, y):
    """Probability that a text of the higher of two levels scores above one of the lower; a tie counts half."""
    ok = ~np.isnan(v)
    v, y = v[ok], y[ok]
    if not len(y):
        return float("nan")
    high = y == y.max()
    n, m = int(high.sum()), int((~high).sum())
    return float((ranks(v)[high].sum() - n * (n + 1) / 2) / (n * m)) if n and m else float("nan")


def held_out(lang):
    """Every score of every text, the fitted ones out of fold, with its corpus, level and book."""
    data = {}
    for name in CORPORA[lang]:
        c = load(ROOT / "corpora" / name)
        cache = ROOT / "experiments" / f"2026-10-21-calibration-{lang}" / "data" / f"features-{name}.jsonl"
        with open(cache, encoding="utf-8") as f:
            rows = {r["id"]: r for r in map(json.loads, f)}
        data[name] = (c, [rows[d.id] for d in c.docs])
    corpus = np.array([n for n, (c, _) in data.items() for _ in c.docs])
    level = np.array([d.level for c, _ in data.values() for d in c.docs])
    book = np.array([f"{n}/{d.group or d.id}" for n, (c, _) in data.items() for d in c.docs])
    rows = [r for _, rs in data.values() for r in rs]
    n_levels = {n: len(c.levels) for n, (c, _) in data.items()}
    fold = np.array([zlib.crc32(b.encode()) % FOLDS for b in book])
    score = {}
    for name, feats in FITTED.items():
        X, s = matrix(rows, feats), np.zeros(len(rows))
        for k in range(FOLDS):
            m = fit(X[fold != k], corpus[fold != k], level[fold != k], n_levels, [1] * len(feats))
            s[fold == k] = [m.score(x) for x in np.where(np.isnan(X[fold == k]), m.mean, X[fold == k])]
        score[name] = s
    score["long-word share"] = matrix(rows, ["long_word_share"])[:, 0]
    score["text length"] = np.array([len(d.text.split()) for c, _ in data.values() for d in c.docs], float)
    for f, sign in FORMULAS[lang].items():
        score[f] = sign * matrix(rows, [f])[:, 0]
    return {n: c.levels for n, (c, _) in data.items()}, corpus, level, book, rows, score


def bands(level, book, width):
    """First level of each band of `width` neighbouring levels with enough texts, and its fewest books in a level."""
    out = {}
    for lo in range(level.max() - width + 2):
        inside = [level == l for l in range(lo, lo + width)]
        if min(i.sum() for i in inside) >= MIN_TEXTS:
            out[lo] = min(len(set(book[i])) for i in inside)
    return out


def statistics(score, level, best, found):
    """Every statistic of one corpus (or of one resample of it), in one dict, so that differences are paired."""
    y, out = level.astype(float), {}
    for k, v in score.items():
        out["full", k] = spearman(v, y)
        for width, los in found.items():
            for lo in los:
                i = (level >= lo) & (level < lo + width)
                out[f"band{width}", k, lo] = spearman(v[i], y[i])
                if width == 2:
                    out["ordered", k, lo] = ordered(v[i], y[i])
            out[f"band{width}", k, "mean"] = np.mean([out[f"band{width}", k, lo] for lo in los])
        out["ordered", k, "mean"] = np.mean([out["ordered", k, lo] for lo in found[2]])
    for other in ("long-word share", "text length", best):
        out["full", f"lexical minus {other}"] = out["full", "lexical"] - out["full", other]
        for width in found:
            out[f"band{width}", f"lexical minus {other}", "mean"] = (
                out[f"band{width}", "lexical", "mean"] - out[f"band{width}", other, "mean"])
    return out


def resample(task):
    """The statistics of one block of resamples of whole books."""
    seed, score, level, members, best, found = task
    rng, out = np.random.default_rng(seed), []
    for _ in range(BLOCK):
        i = np.concatenate([members[b] for b in rng.integers(len(members), size=len(members))])
        out.append(list(statistics({s: x[i] for s, x in score.items()}, level[i], best, found).values()))
    return out


def corpus_results(levels, level, book, score, formulas, pool):
    best = max(formulas, key=lambda f: spearman(score[f], level.astype(float)))
    found = {w: bands(level, book, w) for w in (2, 3)}
    value = statistics(score, level, best, found)
    members = [np.flatnonzero(book == b) for b in np.unique(book)]
    tasks = [(seed, score, level, members, best, found) for seed in range(BOOT // BLOCK)]
    draws = dict(zip(value, np.concatenate(list(pool.map(resample, tasks))).T))

    def cell(k):
        books = MIN_BOOKS
        if k[0] != "full":
            in_bands = found[3 if k[0] == "band3" else 2]
            books = min(in_bands.values()) if k[2] == "mean" else in_bands[k[2]]
        ci = [round(float(q), 4) for q in np.nanpercentile(draws[k], [2.5, 97.5])] if books >= MIN_BOOKS else None
        return {"value": round(float(value[k]), 4), "ci95": ci}

    out = {"texts": len(level), "books": len(members), "best_formula": best,
           "per_level": {levels[l]: {"texts": int((level == l).sum()), "books": len(set(book[level == l]))}
                         for l in range(len(levels))},
           "full_range": {k[1]: cell(k) for k in value if k[0] == "full"}}
    for kind, title in (("band2", "bands_of_two"), ("band3", "bands_of_three"), ("ordered", "probability_ordered")):
        width = 3 if kind == "band3" else 2
        out[title] = {}
        for k in value:
            if k[0] == kind:
                name = "mean" if k[2] == "mean" else f"{levels[k[2]]}-{levels[k[2] + width - 1]}"
                out[title].setdefault(k[1], {})[name] = cell(k)
    return out


def formula_overlap(rows):
    names = [*FORMULAS["es"], "words_per_sentence", "syllables_per_word"]
    M = matrix(rows, names) * [*FORMULAS["es"].values(), 1, 1]
    M = M[~np.isnan(M).any(axis=1)]
    i, j = np.triu_indices(len(M), 1)
    out = {"texts": len(M), "spearman": {}, "pairs_reversed": {}}
    for a in range(len(FORMULAS["es"])):
        for b in range(a + 1, len(names)):
            key = f"{names[a]} ~ {names[b]}"
            out["spearman"][key] = round(spearman(M[:, a], M[:, b]), 4)
            if b < len(FORMULAS["es"]):
                da, db = np.sign(M[i, a] - M[j, a]), np.sign(M[i, b] - M[j, b])
                out["pairs_reversed"][key] = round(float((da * db < 0).sum() / (da * db != 0).sum()), 4)
    return out


def main():
    out = {"corpora": {}, "spanish_formulas": {}}
    with ProcessPoolExecutor(WORKERS) as pool:
        for lang, (levels, corpus, level, book, rows, score) in zip(CORPORA, pool.map(held_out, CORPORA)):
            for n in CORPORA[lang]:
                at = np.flatnonzero(corpus == n)
                out["corpora"][n] = corpus_results(levels[n], level[at], book[at],
                                                   {k: v[at] for k, v in score.items()}, FORMULAS[lang], pool)
                if lang == "es":
                    out["spanish_formulas"][n] = formula_overlap([rows[i] for i in at])
    (HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
