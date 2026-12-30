"""Is a sentence's dependency distance long for its own tree? Observed distance against random orders of the same tree.

Run: uv run python experiments/2026-12-30-random-order-baseline/run.py
Reads the feature caches of experiments/2026-10-21-calibration-en and -es (run those first). Writes
data/trees-<corpus>.jsonl (cached) and results.json.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations, product
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")  # one thread per worker; must be set before numpy loads
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np

from anagnosis.corpora import load
from anagnosis.doc import segment

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CORPORA = {"en-school-readers": "en", "en-school-years": "en", "es-storyweaver": "es", "es-cuba-grades": "es"}
LONG = 12  # words; the shortest sentence with a clear effect in all of Futrell et al.'s languages
SHORTEST = 4  # words; below this a tree has almost no other order to compare with
ENOUGH = 10  # sentences of one length needed to compare a sentence with the others of its length
BOOT = 2000
BLOCK = 100  # resamples per task; each block has its own seed, so the result does not depend on WORKERS
WORKERS = min(6, os.cpu_count() or 1)


def trees(task):
    """The heads of every sentence of a text, punctuation left out; the root is its own head."""
    text, lang = task
    out = []
    for s in segment(text, lang, []).sentences:
        toks = [t for t in s.span if not t.is_punct and not t.is_space]
        if not toks:
            continue
        index, heads = {t.i: n for n, t in enumerate(toks)}, []
        for n, t in enumerate(toks):
            h = t.head
            while h.i not in index and h.head.i != h.i:  # a word that hangs from punctuation goes to the next word up
                h = h.head
            heads.append(n if t.head.i == t.i else index.get(h.i, -1))
        roots = [n for n, h in enumerate(heads) if h == n] or [heads.index(-1)]
        out.append([roots[0] if h == -1 or (h == n and n != roots[0]) else h for n, h in enumerate(heads)])
        out[-1][roots[0]] = roots[0]
    return out


def observed(heads):
    return sum(abs(n - h) for n, h in enumerate(heads))


def children(heads):
    kids = [[] for _ in heads]
    for n, h in enumerate(heads):
        if h != n:
            kids[h].append(n)
    return kids


def expected(heads):
    """Mean sum of distances over every projective order of the tree (Alemany-Puig and Ferrer-i-Cancho 2022, theorem 1)."""
    kids = children(heads)
    order = [next(n for n, h in enumerate(heads) if h == n)]
    for n in order:
        order.extend(kids[n])
    size = [1] * len(heads)
    for n in reversed(order):
        size[n] += sum(size[k] for k in kids[n])
    return (sum(size[n] * (2 * len(kids[n]) + 1) for n in order) - 1) / 6


def orders(kids, n):
    """Every projective order of the subtree of a word, for the check below."""
    for subs in product(*[list(orders(kids, k)) for k in kids[n]]):
        for parts in permutations([[n], *subs]):
            yield [w for part in parts for w in part]


def check(rng, n_trees=200):
    """The formula against the mean over every order, on small random trees."""
    for _ in range(n_trees):
        heads = [0] + [int(rng.integers(n)) for n in range(1, rng.integers(2, 8))]
        sums = []
        for o in orders(children(heads), 0):
            at = {w: i for i, w in enumerate(o)}
            sums.append(sum(abs(at[n] - at[h]) for n, h in enumerate(heads)))
        assert abs(np.mean(sums) - expected(heads)) < 1e-9, heads
    return n_trees


def ranks(x):
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    return ((upper - counts + 1 + upper) / 2)[inv]


def correlations(x, others):
    """Spearman matrix of x and the others, over the texts where x exists; None if one of them does not vary."""
    ranked, values = others
    ok = ~np.isnan(x)
    R = np.array([ranks(x[ok]), *(ranked if ok.all() else [ranks(v[ok]) for v in values])])
    return None if R.std(axis=1).min() == 0 else np.corrcoef(R)


def spearman(x, y):
    C = correlations(x, ([ranks(y)], [y]))
    return np.nan if C is None else float(C[0, 1])


def partial(C, held):
    """From a Spearman matrix, that of the first two variables with the ranks of the ones in `held` constant."""
    C = C[np.ix_([0, 1, *held], [0, 1, *held])]
    if np.linalg.cond(C) > 1e10:
        return np.nan
    P = np.linalg.inv(C)
    return float(-P[0, 1] / (P[0, 0] * P[1, 1]) ** 0.5)


def statistics(s, y, words, wps):
    """Every number that gets an interval, in a fixed order."""
    others, out = ([ranks(v) for v in (y, words, wps)], (y, words, wps)), {}
    whole = {"alone": [], "equal_text": [2], "equal_sentence": [3], "both": [2, 3]}
    sized = {"same_size": [], "same_size_equal_text": [2]}
    for name, key, kinds in [*((n, n, whole) for n in ("distance", "expected", "ratio", "excess", "ratio, long sentences")),
                             *((n, f"{n}, same size", sized) for n in ("distance", "expected", "ratio")),
                             ("words per sentence", None, {"alone": [], "equal_text": [2]})]:
        C = correlations(wps if key is None else s[key], others)
        out |= {(name, kind): np.nan if C is None else partial(C, held) for kind, held in kinds.items()}
    out["distance minus words per sentence", "alone"] = out["distance", "alone"] - out["words per sentence", "alone"]
    return out


def resample(task):
    seed, s, y, words, wps, members = task
    rng, out = np.random.default_rng(seed), []
    for _ in range(BLOCK):
        i = np.concatenate([members[b] for b in rng.integers(len(members), size=len(members))])
        out.append(list(statistics({k: v[i] for k, v in s.items()}, y[i], words[i], wps[i]).values()))
    return out


def by_text(text, values, n_texts, how):
    """One value per text from the values of its sentences; nan where it has none."""
    n = np.bincount(text, minlength=n_texts)
    total = np.bincount(text, values, n_texts)
    return np.divide(total, n if how == "mean" else 1, out=np.full(n_texts, np.nan), where=n > 0)


def against_same_size(values, size):
    """Each sentence against the others of the corpus with exactly as many words, in standard deviations."""
    z = np.full(len(values), np.nan)
    for n in np.unique(size[size >= SHORTEST]):
        i = size == n
        if i.sum() >= ENOUGH and values[i].std() > 0:
            z[i] = (values[i] - values[i].mean()) / values[i].std()
    return z


def read(name, lang, pool):
    c = load(ROOT / "corpora" / name)
    with open(ROOT / "experiments" / f"2026-10-21-calibration-{lang}" / "data" / f"features-{name}.jsonl", encoding="utf-8") as f:
        rows = {r["id"]: r for r in map(json.loads, f)}
    path = HERE / "data" / f"trees-{name}.jsonl"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        found = list(pool.map(trees, [(d.text, lang) for d in c.docs], chunksize=8))
        path.write_text("".join(json.dumps(t) + "\n" for t in found), encoding="utf-8")
    with open(path, encoding="utf-8") as f:
        return c, [rows[d.id] for d in c.docs], [json.loads(line) for line in f]


def main():
    out = {"trees_checked": check(np.random.default_rng(0)), "corpora": {}}
    with ProcessPoolExecutor(WORKERS) as pool:
        for name, lang in CORPORA.items():
            c, rows, found = read(name, lang, pool)
            n_texts = len(found)
            sentences = [(t, h) for t, hs in enumerate(found) for h in hs if len(h) > 1]
            text = np.array([t for t, _ in sentences])
            size = np.array([len(h) for _, h in sentences])
            obs = np.array([observed(h) for _, h in sentences], float)
            exp = np.array([expected(h) for _, h in sentences])
            links = size - 1

            def pooled(top, bottom, keep=np.ones(len(size), bool)):
                a, b = (by_text(text[keep], v[keep].astype(float), n_texts, "sum") for v in (top, bottom))
                return a / b

            s = {"distance": pooled(obs, links), "expected": pooled(exp, links), "ratio": pooled(obs, exp),
                 "excess": pooled(obs - exp, links), "ratio, long sentences": pooled(obs, exp, size >= LONG)}
            z = {k: against_same_size(v, size) for k, v in
                 {"distance": obs / links, "expected": exp / links, "ratio": obs / exp}.items()}
            half = np.concatenate([np.arange(n) % 2 for n in np.bincount(text, minlength=n_texts)])
            agreement = {}
            for k, v in z.items():
                ok = ~np.isnan(v)
                s[f"{k}, same size"] = by_text(text[ok], v[ok], n_texts, "mean")
                a, b = (by_text(text[ok & (half == h)], v[ok & (half == h)], n_texts, "mean") for h in (0, 1))
                both = ~np.isnan(a) & ~np.isnan(b)
                r = spearman(a[both], b[both])
                agreement[k] = {"between_halves": round(r, 4), "whole_text": round(2 * r / (1 + r), 4)}

            y = np.array([d.level for d in c.docs], float)
            words = np.array([len(d.text.split()) for d in c.docs], float)
            wps = np.array([r["words_per_sentence"] for r in rows], float)
            package = np.array([np.nan if r["mean_dependency_distance"] is None else r["mean_dependency_distance"] for r in rows], float)
            both = ~np.isnan(package) & ~np.isnan(s["distance"])
            book = np.array([d.group or d.id for d in c.docs])
            members = [np.flatnonzero(book == b) for b in np.unique(book)]
            value = statistics(s, y, words, wps)
            draws = np.array([d for block in pool.map(resample, [(seed, s, y, words, wps, members) for seed in range(BOOT // BLOCK)])
                              for d in block])
            scores = {}
            for j, ((k, kind), v) in enumerate(value.items()):
                scores.setdefault(k, {})[kind] = {"value": round(v, 4) + 0.0, "ci95": [
                    round(float(q), 4) + 0.0 for q in np.nanpercentile(draws[:, j], [2.5, 97.5])]}
            at = size == LONG
            out["corpora"][name] = {
                "texts": n_texts, "books": len(members), "sentences": sum(map(len, found)),
                "share_shorter_than_12_words": round(float(np.mean(size < LONG)), 4),
                "share_compared_with_their_size": round(float(np.mean(~np.isnan(z["ratio"]))), 4),
                "distance_with_the_package_feature": round(spearman(s["distance"][both], package[both]), 4),
                "with_words_per_sentence": {k: round(spearman(s[k], wps), 4) for k in ("distance", "expected", "ratio", "excess")},
                "at_12_words": {"sentences": int(at.sum()), "observed": round(float(obs[at].mean()), 2),
                                "expected": round(float(exp[at].mean()), 2), "ratio": round(float(obs[at].sum() / exp[at].sum()), 4)},
                "ratio_by_sentence_size": {f"{lo}-{hi}": round(float(obs[i].sum() / exp[i].sum()), 4)
                                           for lo, hi in ((2, 3), (4, 5), (6, 7), (8, 11), (12, 15), (16, 24))
                                           if (i := (size >= lo) & (size <= hi)).any()},
                "agreement_same_size": agreement, "scores": scores}
    (HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
