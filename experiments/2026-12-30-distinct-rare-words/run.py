"""Does counting distinct words make rare_word_share rank the Spanish texts, and how much of what the scales rank is
text length?

Run: uv run python experiments/2026-12-30-distinct-rare-words/run.py
Reads the feature caches of experiments/2026-10-21-calibration-en and -es (run those first). Writes
data/words-<corpus>.jsonl (cached) and results.json.
"""
import json
import os
import zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from math import exp, lgamma
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")  # one thread per worker; must be set before numpy loads
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from wordfreq import zipf_frequency

from anagnosis import norms
from anagnosis.calibrate import fit
from anagnosis.corpora import load
from anagnosis.doc import segment
from anagnosis.extractors.vocabulary import RARE, _proper
from anagnosis.extractors.words import words

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CORPORA = {"en": ["en-school-readers", "en-school-years"], "es": ["es-storyweaver", "es-cuba-grades"]}
LEXICAL = ["aoa_mean", "aoa_p90", "aoa_late_share", "rare_word_share",
           "letters_per_word", "syllables_per_word", "long_word_share"]
SYNTACTIC = ["clauses_per_sentence", "mean_dependency_distance"]
# Each formula oriented so that a higher value means a harder text.
FORMULAS = {"en": {"flesch_kincaid_grade": 1, "flesch_reading_ease": -1},
            "es": {"fernandez_huerta": -1, "szigriszt_pazos": -1, "crawford": 1}}
SAMPLE = 20  # words; 95% of the StoryWeaver texts have at least 41
CUTS = (3.0, 3.5, 4.0, 4.5, 5.0)
TOP = 100  # the rare words found in most texts, to look up when they are learned
STRATA = 20  # groups of texts of similar length, for the second check
FOLDS = 5
STEPS = 1000  # as in experiments/2026-12-30-feature-ablation
BOOT = 2000
BLOCK = 100  # resamples per task; each block has its own seed, so the result does not depend on WORKERS
WORKERS = min(6, os.cpu_count() or 1)


def frequencies(task):
    """Every word of a text that is not a proper noun, in order, with its Zipf frequency and its lemma."""
    text, lang = task
    ws = [(t.text.lower(), t.lemma_.lower()) for s in segment(text, lang, []).sentences for t in words(s.span) if not _proper(t)]
    return [(w, zipf_frequency(w, lang), lemma) for w, lemma in ws]


def in_sample(total, count, n):
    """Probability that a word used `count` times appears in `n` words drawn at random from a text of `total`."""
    if total - count < n:
        return 1.0
    return 1 - exp(lgamma(total - count + 1) - lgamma(total - count - n + 1) - lgamma(total + 1) + lgamma(total - n + 1))


def measures(ws):
    """The versions of the feature, all oriented so that higher means rarer words."""
    if not ws:
        return {}
    zipf, count, n = dict(ws), Counter(w for w, _ in ws), min(SAMPLE, len(ws))
    p = {w: in_sample(len(ws), c, n) for w, c in count.items()}
    out = {"share, every occurrence": np.mean([z < RARE for _, z in ws]),
           "share, distinct words": np.mean([z < RARE for z in zipf.values()]),
           "share, distinct words in equal samples": sum(p[w] for w in p if zipf[w] < RARE) / sum(p.values()),
           "mean frequency, every occurrence": -np.mean([z for _, z in ws]),
           "mean frequency, distinct words": -np.mean(list(zipf.values())),
           "mean frequency, distinct words in equal samples": -sum(p[w] * zipf[w] for w in p) / sum(p.values())}
    return out | {f"share, distinct words, cut {c}": np.mean([z < c for z in zipf.values()]) for c in CUTS}


def ranks(x):
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    return ((upper - counts + 1 + upper) / 2)[inv]


def spearman(a, b):
    ok = ~(np.isnan(a) | np.isnan(b))
    a, b = ranks(a[ok]), ranks(b[ok])
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 1 and a.std() and b.std() else float("nan")


def unit(x):
    """Ranks, centred and scaled so that the product of two of them is their Spearman."""
    r = ranks(x)
    r = r - r.mean()
    size = np.sqrt(r @ r)
    return r / size if size else np.full(len(r), np.nan)


def with_level(scores, y, length):
    """For each score, its Spearman with the level, alone and with the ranks of text length held constant."""
    shared, out = (unit(y), unit(length)), []
    for x in scores:
        ok = ~np.isnan(x)
        ry, rl = shared if ok.all() else (unit(y[ok]), unit(length[ok]))
        rx = unit(x[ok])
        xy, xl, yl = rx @ ry, rx @ rl, ry @ rl
        rest = (1 - xl ** 2) * (1 - yl ** 2)
        out.append((xy, (xy - xl * yl) / rest ** 0.5 if rest > 1e-12 else np.nan))
    return np.array(out)


def within_strata(x, y, length):
    """The second check: mean Spearman inside groups of texts of similar length, weighted by their size."""
    group = np.digitize(length, np.quantile(length, np.linspace(0, 1, STRATA + 1)[1:-1]))
    found = [(spearman(x[group == g], y[group == g]), int((group == g).sum())) for g in range(STRATA)]
    found = [(r, n) for r, n in found if n > 9 and not np.isnan(r)]
    return sum(r * n for r, n in found) / sum(n for _, n in found) if found else None


def fit_fold(task):
    X, corpus, level, fold, n_levels, k = task
    m = fit(X[fold != k], corpus[fold != k], level[fold != k], n_levels, [1] * X.shape[1], steps=STEPS)
    return (np.where(np.isnan(X[fold == k]), m.mean, X[fold == k]) - m.mean) @ m.weights


def resample(task):
    seed, scores, y, length, members = task
    rng, out = np.random.default_rng(seed), []
    for _ in range(BLOCK):
        i = np.concatenate([members[b] for b in rng.integers(len(members), size=len(members))])
        out.append(with_level([s[i] for s in scores], y[i], length[i]))
    return np.array(out)


def read(name, lang, pool):
    c = load(ROOT / "corpora" / name)
    with open(ROOT / "experiments" / f"2026-10-21-calibration-{lang}" / "data" / f"features-{name}.jsonl", encoding="utf-8") as f:
        rows = {r["id"]: r for r in map(json.loads, f)}
    path = HERE / "data" / f"words-{name}.jsonl"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        found = list(pool.map(frequencies, [(d.text, lang) for d in c.docs], chunksize=8))
        path.write_text("".join(json.dumps(ws, ensure_ascii=False) + "\n" for ws in found), encoding="utf-8")
    with open(path, encoding="utf-8") as f:
        found = [json.loads(line) for line in f]
    lemma = {w: l for ws in found for w, _, l in ws}
    return c, [rows[d.id] for d in c.docs], [[(w, z) for w, z, _ in ws] for ws in found], lemma


def commonest_rare_words(all_ws, lemma, lang):
    """The rare words found in most texts, and the age at which the norms say they are learned."""
    count = Counter(w for ws in all_ws for w in {w for w, z in ws if z < RARE})
    top, aoa = [w for w, _ in count.most_common(TOP)], norms.load(lang)
    ages = [a for a in (aoa.get(lemma[w], aoa.get(w)) for w in top) if a is not None]
    return {"words": top[:30], "of": len(top), "in_norms": len(ages), "median_age": round(float(np.median(ages)), 2),
            "learned_before_7": sum(a < 7 for a in ages), "median_age_of_the_norms": round(float(np.median(list(aoa.values()))), 2)}


def matrix(rows, names):
    return np.array([[np.nan if r.get(k) is None else r[k] for k in names] for r in rows], float)


def cell(value, draws):
    return {"value": round(float(value), 4) + 0.0, "ci95": [round(float(q), 4) + 0.0 for q in np.nanpercentile(draws, [2.5, 97.5])]}


def main():
    out = {"sample": SAMPLE, "steps": STEPS, "corpora": {}}
    with ProcessPoolExecutor(WORKERS) as pool:
        for lang, names in CORPORA.items():
            data = {n: read(n, lang, pool) for n in names}
            corpus = np.array([n for n, (c, *_) in data.items() for _ in c.docs])
            level = np.array([d.level for c, *_ in data.values() for d in c.docs])
            book = np.array([f"{n}/{d.group or d.id}" for n, (c, *_) in data.items() for d in c.docs])
            length = np.array([len(d.text.split()) for c, *_ in data.values() for d in c.docs], float)
            rows = [r for _, rs, *_ in data.values() for r in rs]
            found = [measures(ws) for _, _, all_ws, _ in data.values() for ws in all_ws]
            score = {k: np.array([m.get(k, np.nan) for m in found], float) for k in max(found, key=len)}
            current = matrix(rows, ["rare_word_share"])[:, 0]
            assert np.allclose(score["share, every occurrence"], current, equal_nan=True), "not the package's feature"

            fold = np.array([zlib.crc32(b.encode()) % FOLDS for b in book])
            n_levels, X = {n: len(c.levels) for n, (c, *_) in data.items()}, matrix(rows, LEXICAL)
            swapped = X.copy()
            swapped[:, LEXICAL.index("rare_word_share")] = score["share, distinct words"]
            scales = {"lexical": X, "lexical with distinct words": swapped, "syntactic": matrix(rows, SYNTACTIC)}
            fitted = iter(pool.map(fit_fold, [(M, corpus, level, fold, n_levels, k) for M in scales.values() for k in range(FOLDS)]))
            for name in scales:
                score[name] = np.empty(len(level))
                for k in range(FOLDS):
                    score[name][fold == k] = next(fitted)
            score["long-word share"] = matrix(rows, ["long_word_share"])[:, 0]
            for f, sign in FORMULAS[lang].items():
                score[f] = sign * matrix(rows, [f])[:, 0]

            for name, (c, _, all_ws, lemma) in data.items():
                at = np.flatnonzero(corpus == name)
                y, n_words, b = level[at].astype(float), length[at], book[at]
                members = [np.flatnonzero(b == u) for u in np.unique(b)]
                s = {k: v[at] for k, v in score.items()}
                draws = np.concatenate(list(pool.map(resample, [(seed, list(s.values()), y, n_words, members)
                                                                for seed in range(BOOT // BLOCK)])))
                drawn = {k: draws[:, j].T for j, k in enumerate(s)}
                value = dict(zip(s, with_level(s.values(), y, n_words)))
                best = max(FORMULAS[lang], key=lambda f: value[f][0])
                pairs = [("share, distinct words", "share, every occurrence"), ("lexical", "long-word share"), ("lexical", best)]
                out["corpora"][name] = {
                    "texts": len(at), "books": len(members), "best_formula": best,
                    "median_words_by_level": {str(l): float(np.median(n_words[y == i])) for i, l in enumerate(c.levels) if (y == i).any()},
                    "length_with_level": round(spearman(n_words, y), 4),
                    "scores": {k: {"alone": cell(value[k][0], drawn[k][0]), "equal_length": cell(value[k][1], drawn[k][1]),
                                   "within_strata": None if (w := within_strata(s[k], y, n_words)) is None else round(w, 4)}
                               for k in s},
                    "differences": {f"{p} minus {q}": {
                        kind: cell(value[p][i] - value[q][i], drawn[p][i] - drawn[q][i])
                        for i, kind in enumerate(("alone", "equal_length"))} for p, q in pairs},
                    "commonest_rare_words": commonest_rare_words(all_ws, lemma, lang)}
    (HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
