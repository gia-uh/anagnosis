# Orthogonality of the lexical and syntactic dimensions

The first English calibration (`experiments/2026-10-21-calibration-en`) left the lexical and syntactic scores correlated at 0.55, above the 0.5 the design allows. The design names two remedies: residualize one dimension on the other, or change what feeds them. This experiment measures both, in English and Spanish, before `anagnosis.calibrate.DIMENSIONS` changes.

## Run

```bash
uv run python experiments/2026-10-21-calibration-en/run.py   # once, to cache the English features
uv run python experiments/2026-10-21-calibration-es/run.py   # once, to cache the Spanish features
uv run python experiments/2026-10-21-orthogonality/run.py en
uv run python experiments/2026-10-21-orthogonality/run.py es
```

About two minutes per language. `results-en.json` and `results-es.json` have every number below.

## Method

- Same corpora, features, sign constraints and 5-fold split by whole book as the calibration experiments.
- Every number is out of fold: each fold fits both dimensions on the other four folds and scores the held-out one. The calibration experiments reported the correlation of the full-data fit (0.55 in English); out of fold the same baseline gives 0.51.
- Variants:
  - **baseline**: the dimensions of the calibration experiments.
  - **lexical without word length**: lexical drops letters per word, syllables per word and long-word share, keeping age of acquisition and rare words.
  - **syntactic without sentence length**: syntactic drops words per sentence and tree depth, keeping clauses per sentence and dependency distance.
  - **both dropped**: the two together.
  - **residualized**: syntactic minus its linear fit on lexical, the slope taken from the training folds.
- **Within level** is the correlation after subtracting each (corpus, level) mean from both scores: what the two dimensions share beyond the label they are both fitted to.

## Results

Spanish numbers rerun on 2026-12-10 after #8, with StoryWeaver's level 5 ordered first, as the easiest, on 2026-12-13 after #9, with the Cuban poems parsed by stanza instead of by line, and on 2027-01-01 after #12 and #31 (ten repeated stories removed, the nouns of six fixed expressions with no age of acquisition); the numbers from before are in the git history.

Correlation of the two scores, and their rank correlation (Spearman) with the label. English columns are readers / years; Spanish are StoryWeaver / Cuban grades.

| English | lexical~syntactic | within level | lexical | syntactic |
|---|---|---|---|---|
| baseline | 0.51 | 0.34 | 0.66 / 0.56 | 0.44 / 0.41 |
| lexical without word length | 0.51 | 0.34 | 0.66 / 0.56 | 0.44 / 0.41 |
| syntactic without sentence length | **0.38** | 0.21 | 0.66 / 0.56 | 0.37 / 0.36 |
| both dropped | 0.40 | 0.23 | 0.66 / 0.56 | 0.37 / 0.36 |
| residualized | -0.03 | -0.13 | 0.66 / 0.56 | 0.05 / 0.17 |

| Spanish | lexical~syntactic | within level | lexical | syntactic |
|---|---|---|---|---|
| baseline | 0.35 | 0.23 | 0.50 / 0.42 | 0.43 / 0.08 |
| lexical without word length | 0.37 | 0.24 | 0.50 / 0.40 | 0.43 / 0.08 |
| syntactic without sentence length | **0.35** | 0.22 | 0.50 / 0.42 | 0.43 / 0.08 |
| both dropped | 0.37 | 0.24 | 0.50 / 0.40 | 0.43 / 0.08 |
| residualized | -0.01 | -0.14 | 0.50 / 0.42 | 0.26 / -0.03 |

## What it showed

1. **The shared signal comes from sentence length, not word length.** Dropping words per sentence and tree depth from syntax brings English from 0.51 to 0.38 and the within-level correlation from 0.34 to 0.21. Dropping word length from lexical changes nothing in English, because word length correlates 0.7 to 0.8 with age of acquisition and the fit already leaned on the latter; in Spanish it raises the correlation and costs the Cuban texts 0.06.
2. **The cost is 0.07 of syntactic ranking in English and nothing in Spanish.** Clauses per sentence and dependency distance rank the English readers at 0.37 instead of 0.44, and the Spanish corpora slightly better than before. The lexical side is untouched in both.
3. **Residualizing empties the syntactic dimension.** Its correlation with the label falls to 0.05 on the English readers: on these corpora, almost everything syntax says about level, vocabulary already says. A residualized score would be orthogonal by construction and close to useless for ranking, so it is not adopted. It stays the remedy for a pair of dimensions that cannot be separated by their features.
4. **Part of the remaining 0.38 is real.** Within a level it falls to 0.21, so about half of what the two scores share is that books for older readers are harder on both counts, which orthogonal dimensions should still show.

## After #8 (2026-12-10)

The points above were written with StoryWeaver's level 5 ordered last. With it first, English is unchanged and in Spanish:

1. **Dropping sentence length changes nothing in Spanish** (0.34 before and after), because the Spanish fit already gives sentence length and tree depth no weight (`experiments/2026-10-21-calibration-es`). Dropping word length still raises the correlation, to 0.36, and now costs the Cuban texts 0.02.
2. **The syntactic ranking still costs nothing in Spanish:** 0.43 / 0.42 with and without sentence length.
3. **Residualizing still empties the syntactic dimension,** from 0.43 to 0.27 on StoryWeaver.
4. The Spanish correlation stays below 0.5, at 0.34, and 0.21 within a level. The decision below does not change.

## After #9 (2026-12-13)

The Cuban poems were parsed one line at a time, so each line of verse counted as a sentence. With each stanza parsed whole:

1. **The correlation between the dimensions barely moves:** 0.35 in Spanish, 0.22 within a level.
2. **Syntactic ranks the Cuban texts at 0.08 in every variant,** so in Spanish "costs nothing" now rests on StoryWeaver alone. The decision below does not change.

## After #12 and #31 (2027-01-01)

Ten stories that were in the corpus twice were removed, and the nouns of six fixed expressions (#31) no longer get an age of acquisition. The correlation between the dimensions stays at 0.35, 0.23 within a level. The decision below does not change.

## Decision

`DIMENSIONS["syntactic"]` becomes clauses per sentence and mean dependency distance. Sentence length and tree depth are still measured and reported as features; they no longer feed the syntactic score. The calibration experiments pin the old lists, so they still reproduce their own numbers.
