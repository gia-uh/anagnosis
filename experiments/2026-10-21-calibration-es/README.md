# First joint calibration: Spanish corpora

The same method as `2026-10-21-calibration-en` on the two Spanish corpora: `es-storyweaver` (1,373 stories, StoryWeaver's five levels with level 5, Emergent Readers, the easiest; 1,279 of them translations) and `es-cuba-grades` (23 public-domain texts, earliest Cuban school grade 3–8, with ages).

## Run

```bash
uv run anagnosis fetch-norms    # once
uv run python experiments/2026-10-21-calibration-es/run.py
```

A text without a `group` is its own group in the 5-fold split.

## Results

Rerun on 2026-12-10 after #8, with StoryWeaver's level 5 ordered first, as the easiest, on 2026-12-13 after #9, with the Cuban poems parsed by stanza instead of by line, and on 2027-01-01 after #12 and #31 (ten repeated stories removed, the nouns of six fixed expressions with no age of acquisition); the numbers from before are in the git history.

Rank correlation (Spearman) with the label, out of fold:

| | StoryWeaver | Cuba |
|---|---|---|
| lexical, held out | 0.50 | 0.42 |
| lexical, other corpus only | 0.41 | 0.41 |
| syntactic, held out | 0.43 | 0.08 |
| syntactic, other corpus only | 0.36 | 0.13 |
| Fernández Huerta (sign flipped) | 0.32 | 0.11 |
| Szigriszt-Pazos (sign flipped) | 0.31 | 0.13 |
| Crawford | 0.37 | 0.16 |
| text length in words, not a feature | 0.82 | 0.33 |

Age from the lexical dimension on the Cuban texts, out of fold: 1.38 years off on average, against 1.30 for a constant age. Correlation of the two dimension scores: 0.36.

Weights per standard deviation. Lexical: aoa_p90 0.84, aoa_mean 0.20, syllables_per_word 0.08, the rest 0. Syntactic: mean_dependency_distance 0.91, the rest 0.

## What it showed

1. **StoryWeaver's levels are mostly about length.** The number of words in a story ranks the levels better (0.50) than any measure of difficulty: higher levels are mostly longer stories. The lexical dimension still beats the classic formulas on it (0.34 against 0.30), but the corpus is a weak label for reading difficulty, and 93% of it is translated.
2. **The Cuban texts point the right way but are too few to conclude.** With 23 texts, a rank correlation of 0.46 has a 95% interval of roughly 0.03 to 0.75. They are also a strange sample: Martí's poems are read from 3rd grade to 8th.
3. **Age anchoring fails again,** for the same reason as in English: too few texts with ages and too little spread.
4. **The two dimensions are below the 0.5 the design allows (0.30),** unlike in English (0.55).
5. **What Spanish needs is our own corpus.** Neither open source gives a reading age for native children with enough texts to fit. The annotation protocol (`docs/annotation/`) and the MINED textbooks, if the permission arrives, are the two ways to get it.

## After #8 (2026-12-10)

The points above were written with level 5 ordered last. With it first:

1. **StoryWeaver's levels are even more about length:** story length ranks them at 0.82 instead of 0.50. The lexical dimension's lead over the classic formulas grows, 0.50 against 0.37 for Crawford, now the best formula on this corpus.
2. **The Cuban texts still say little.** Lexical falls from 0.46 to 0.39 because the fit is shared with StoryWeaver; syntactic rises from 0.35 to 0.42. With 23 texts both intervals still span most of the scale.
3. **Age anchoring still fails:** 1.41 years off against 1.30 for a constant.
4. **The two dimensions stay below 0.5,** at 0.35.
5. Unchanged.

## After #9 (2026-12-13)

The Cuban poems were parsed one line at a time, so each line of verse counted as a sentence, and grades 3 and 4 hold only poems. With each stanza parsed whole:

1. **The sentence measures stop ranking the Cuban grades.** Syntactic falls from 0.42 to 0.08 and the formulas from 0.41-0.43 to 0.11-0.16: their short "sentences" in the low grades were what made them look right.
2. **The lexical dimension holds,** 0.42 instead of 0.39, and is now the only score that ranks the Cuban texts. With 23 texts that is still far from a conclusion.
3. **StoryWeaver held out does not change.** Fitted on the Cuban texts alone, the syntactic dimension now ranks it at 0.35 instead of 0.43.
4. Age anchoring still fails (1.37 years off against 1.30) and the two dimensions stay below 0.5 (0.36).

## After #12 and #31 (2027-01-01)

Ten stories that were in the corpus twice were removed, and the nouns of six fixed expressions (#31) no longer get an age of acquisition. No conclusion changes: no number in the table moves by more than 0.01, and age anchoring still fails (1.38 years off against 1.30). Within the lexical scale a little weight goes from aoa_p90 (0.86 to 0.84) to aoa_mean (0.17 to 0.20).

Many stories are shorter than the range StoryWeaver publishes for their level, and 27 are not, or not only, in Spanish. Both are in the corpus as the publisher has them: see `experiments/2027-01-01-short-stories`.
