"""Why are StoryWeaver stories shorter than their level says, and what do the stories not in Spanish change?

Run: uv run python experiments/2027-01-01-short-stories/run.py
Reads the feature cache of experiments/2026-10-21-calibration-es (run that first). Downloads the English originals once
to data/ (1.7 MB). Writes results.json.
"""
import importlib.util
import json
import re
import sys
import tarfile
import urllib.request
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
# The fits and the partial Spearman are the ones of the ablation; it also sets one thread per worker before numpy loads.
spec = importlib.util.spec_from_file_location("ablation", ROOT / "experiments" / "2026-12-30-feature-ablation" / "run.py")
ablation = sys.modules["ablation"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ablation)

import numpy as np
import yaml

from anagnosis.corpora import load

ORIGINALS = "https://github.com/global-asp/pb-source/archive/9ea530dfb0011dd1cbaf42e6ffe74aa3ef5733ed.tar.gz"
CACHE = HERE / "data" / "pb-source.tar.gz"
MINIMUM = {"level2": 250, "level3": 600, "level4": 1500}  # words; https://storyweaver.org.in/reading-levels


def title(name):
    """A story's file or id without its number: both sites build the rest from the English title."""
    return re.sub(r"^\d+[-_]", "", name).lower().strip("-")


def english():
    """Words of each English story, by title, without the heading and the licence."""
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_bytes(urllib.request.urlopen(ORIGINALS, timeout=60).read())
    out = defaultdict(list)
    with tarfile.open(CACHE) as tar:  # read in place, never unpacked
        for m in tar:
            if not re.search(r"/en/[^/]+\.md$", m.name) or m.name.endswith("README.md"):
                continue
            text = tar.extractfile(m).read().decode("utf-8", "ignore")
            body = text.split("\n", 1)[1] if text.startswith("# ") else text
            pages = (p.strip() for p in re.split(r"(?m)^##\s*$", body))
            out[title(Path(m.name).stem)].append(sum(len(p.split()) for p in pages if not p.startswith("* License")))
    return {t: n[0] for t, n in out.items() if len(n) == 1}  # two originals with one title cannot be told apart


def lengths(docs, levels):
    originals, out = english(), {}
    for n, level in enumerate(levels):
        words = {d.id.split("/")[-1]: len(d.text.split()) for d in docs if d.level == n}
        pairs = [(w, originals[title(i)]) for i, w in words.items() if title(i) in originals]
        low = MINIMUM.get(level, 0)
        out[level] = {"stories": len(words), "minimum": low, "under_minimum": sum(w < low for w in words.values()),
                      "pairs": len(pairs), "median_ratio_spanish_to_english": round(median(s / e for s, e in pairs), 2),
                      "pairs_under_minimum": {"spanish": sum(s < low for s, _ in pairs), "english": sum(e < low for _, e in pairs)}}
    return out


def scales(pool, data, keep):
    """Both scales on StoryWeaver, fitted out of fold on the texts to keep: alone, at equal text length, at equal sentence length."""
    X, corpus, level, _, controls, fold, levels = data
    n_levels, story, out = {n: len(ls) for n, ls in levels.items()}, corpus[keep] == "es-storyweaver", {"stories": 0}
    out["stories"] = int(story.sum())
    for scale, features in ablation.SCALES.items():
        M, score = np.column_stack([X[f] for f in features])[keep], np.empty(keep.sum())
        tasks = [(M, corpus[keep], level[keep], fold[keep], n_levels, k) for k in range(ablation.FOLDS)]
        for k, held_out in enumerate(pool.map(ablation.fit_one, tasks)):
            score[fold[keep] == k] = held_out
        row = ablation.with_level([score[story]], level[keep][story].astype(float), controls[:, keep][:, story])[0]
        out[scale] = {n: round(float(v), 3) for n, v in zip(("alone", "equal_text_length", "equal_sentence_length"), row)}
    return out


def main():
    folder = ROOT / "corpora" / "es-storyweaver"
    corpus = load(folder)
    noted = yaml.safe_load((folder / "corpus.yaml").read_text(encoding="utf-8"))["notes"]["not_spanish"]
    noted = {f"es-storyweaver/{i}" for ids in noted.values() for i in ids}
    data = ablation.read("es")
    spanish = np.array([b not in noted for b in data[3]])
    with ProcessPoolExecutor(ablation.WORKERS) as pool:
        out = {"lengths": lengths(corpus.docs, corpus.levels),
               "scales": {"every story": scales(pool, data, np.ones(len(spanish), bool)),
                          "without the stories not in Spanish": scales(pool, data, spanish)}}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
