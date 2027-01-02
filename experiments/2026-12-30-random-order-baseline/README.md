# Dependency distance against random orders of the same sentence

The syntactic scale is, in practice, mean dependency distance, and that grows with sentence length (#16). Futrell et al. (2015) compare each sentence with random orders of its own dependency tree. Does that comparison give a measure of syntax that ranks graded texts and is not sentence length again?

**No.** The ratio of observed to random distance is a length measure too, with the sign turned round. Compared with sentences of exactly the same size, neither the distance nor the ratio ranks the English texts, and the little that is left on StoryWeaver goes with text length. No feature is added to the package.

## Run

```bash
uv run anagnosis fetch-norms    # once
uv run python experiments/2026-10-21-calibration-en/run.py   # once, to cache the English features
uv run python experiments/2026-10-21-calibration-es/run.py   # once, to cache the Spanish features
uv run python experiments/2026-12-30-random-order-baseline/run.py
```

The last one takes about a minute and a half the first time, while it caches the parsed trees in `data/`, and about half a minute after that. `results.json` has every number below.

## Method

- **Random orders:** each head and its dependents are put in random order, from the root down, so that every phrase stays together (Futrell et al., p. 10337). They draw 100 orders per sentence. Here the mean over all of them is computed exactly, with theorem 1 of Alemany-Puig and Ferrer-i-Cancho (2022, p. 494). Every run checks the formula against the full list of orders of 200 small trees.
- **Ratio:** the observed distances of a text over the expected ones, both added up over its sentences. Below 1, words sit closer to their heads than in a random order.
- **Distance** is the feature in the package, computed again from the same trees (Spearman 0.99 or more between the two; they differ where a word hangs from a punctuation mark).
- The score is Spearman with the level. **At equal length** is the partial Spearman, with the ranks of the number of words, of the mean words per sentence, or of both held constant.
- **Same size** is the stricter check, because two texts with the same mean can mix short and long sentences differently. Each sentence is compared only with those of its corpus that have exactly as many words, in standard deviations, and a text gets the mean of its sentences. Sentences under 4 words, or with fewer than 10 of their size, are left out.
- Intervals are 95%, from 2000 resamples of whole books. The English corpora have 17 and 7 books, so theirs are likely too narrow.

## Results

Spanish numbers rerun on 2027-01-01 after #12, without ten repeated stories; the numbers from before are in the git history.

### With the level

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| distance, alone | 0.41 [0.11, 0.62] | 0.40 [-0.03, 0.73] | 0.44 [0.39, 0.48] | 0.09 [-0.34, 0.49] |
| distance, equal text length | 0.33 [0.05, 0.56] | 0.38 [-0.05, 0.72] | -0.04 [-0.11, 0.03] | -0.05 [-0.49, 0.42] |
| distance, equal words per sentence | 0.08 [-0.05, 0.24] | 0.10 [-0.18, 0.57] | 0.33 [0.28, 0.39] | 0.09 [-0.37, 0.45] |
| distance, both equal | 0.06 [-0.06, 0.20] | 0.10 [-0.19, 0.55] | 0.03 [-0.04, 0.09] | 0.06 [-0.36, 0.42] |
| ratio, alone | -0.37 [-0.54, -0.14] | -0.41 [-0.71, -0.01] | -0.32 [-0.37, -0.27] | -0.35 [-0.68, 0.06] |
| ratio, equal text length | -0.30 [-0.45, -0.09] | -0.38 [-0.71, 0.01] | 0.06 [0.00, 0.12] | -0.21 [-0.59, 0.22] |
| ratio, equal words per sentence | -0.14 [-0.22, -0.06] | -0.15 [-0.51, 0.03] | -0.13 [-0.18, -0.08] | -0.37 [-0.75, 0.14] |
| ratio, both equal | -0.11 [-0.18, -0.04] | -0.16 [-0.51, 0.01] | -0.01 [-0.06, 0.05] | -0.26 [-0.67, 0.25] |
| words per sentence, alone | 0.44 [0.14, 0.67] | 0.41 [-0.06, 0.76] | 0.31 [0.25, 0.36] | 0.05 [-0.36, 0.45] |

Distance minus words per sentence, alone: -0.03 [-0.10, 0.03] on the readers, -0.01 [-0.15, 0.24] on the years, 0.13 [0.09, 0.17] on StoryWeaver.

### Against sentences of the same size

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| distance | -0.07 [-0.15, 0.02] | 0.05 [-0.15, 0.27] | 0.11 [0.06, 0.16] | -0.19 [-0.61, 0.30] |
| distance, equal text length | -0.07 [-0.14, 0.01] | 0.06 [-0.15, 0.27] | 0.04 [-0.01, 0.10] | -0.11 [-0.56, 0.39] |
| expected | -0.05 [-0.19, 0.12] | 0.12 [-0.15, 0.41] | 0.05 [0.00, 0.11] | 0.27 [-0.19, 0.65] |
| expected, equal text length | -0.08 [-0.20, 0.08] | 0.12 [-0.14, 0.41] | 0.03 [-0.03, 0.08] | 0.14 [-0.25, 0.52] |
| ratio | -0.03 [-0.11, 0.06] | -0.01 [-0.10, 0.12] | 0.09 [0.04, 0.14] | -0.23 [-0.67, 0.26] |
| ratio, equal text length | -0.02 [-0.10, 0.06] | 0.00 [-0.09, 0.13] | 0.03 [-0.02, 0.09] | -0.11 [-0.59, 0.33] |

### Other versions tried

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| expected distance, alone | 0.48 [0.15, 0.71] | 0.45 [0.01, 0.79] | 0.45 [0.40, 0.50] | 0.30 [-0.10, 0.64] |
| expected distance, both equal | 0.17 [-0.02, 0.35] | 0.22 [-0.17, 0.68] | 0.03 [-0.02, 0.09] | 0.49 [-0.14, 0.82] |
| excess, alone | -0.46 [-0.67, -0.15] | -0.44 [-0.77, 0.00] | -0.38 [-0.43, -0.33] | -0.34 [-0.68, 0.07] |
| excess, both equal | -0.14 [-0.26, -0.03] | -0.19 [-0.62, 0.10] | -0.02 [-0.08, 0.03] | -0.36 [-0.76, 0.27] |
| ratio, sentences of 12 words or more, alone | -0.29 [-0.41, -0.11] | -0.32 [-0.52, 0.01] | -0.03 [-0.10, 0.03] | -0.31 [-0.70, 0.15] |
| ratio, sentences of 12 words or more, both equal | -0.09 [-0.16, -0.02] | -0.17 [-0.39, 0.05] | 0.00 [-0.07, 0.06] | -0.22 [-0.67, 0.31] |

Expected distance describes the shape of the tree, without the order. Excess is observed minus expected, per link.

### What the measure looks like

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| sentences | 9540 | 4863 | 81792 | 358 |
| shorter than 12 words | 43% | 58% | 79% | 30% |
| ratio, 4 and 5 words | 0.90 | 0.88 | 0.93 | 0.95 |
| ratio, 8 to 11 words | 0.74 | 0.73 | 0.80 | 0.81 |
| ratio, 16 to 24 words | 0.63 | 0.62 | 0.67 | 0.67 |
| ratio ~ words per sentence | -0.62 | -0.79 | -0.81 | -0.48 |
| distance ~ words per sentence | 0.83 | 0.87 | 0.77 | 0.83 |
| ratio, reliability at equal size | 0.26 | 0.20 | 0.49 | 0.79 |

Reliability is the Spearman between the odd and the even sentences of each text, corrected to the whole text (Spearman-Brown).

## What it showed

1. **The ratio falls as sentences get longer,** from about 0.9 at 4 and 5 words to 0.62 to 0.67 at 16 to 24. Futrell et al. find the same: real distance grows more slowly with length than random distance (pp. 10337-10338). So dividing by the random distance does not remove length, it turns the sign round, and harder texts get lower ratios.
2. **At the same sentence size no signal is found in English,** for the distance, the shape of the tree or the ratio. On StoryWeaver the distance keeps 0.11 and the ratio 0.09, and both fall to an interval around zero at equal text length.
3. **With only the means held equal, the readers keep a ratio of -0.11** [-0.18, -0.04]. It does not survive the stricter check, so it most likely comes from how short and long sentences are mixed, not from word order.
4. **In English, counting words per sentence ranks the texts as well as dependency distance.** On StoryWeaver the distance is ahead, but at equal text length neither ranks the levels upwards.
5. **The effect of Futrell et al. is here.** At 12 words the observed distance is 69% of the random one on the readers and 76% on StoryWeaver; their figure 3 gives 73% for English and 69% for Spanish. The sums themselves are not comparable: other texts, other annotation, and trees checked by hand.
6. **This does not show that syntax does not matter to readers.** The measure is unstable on texts this short, above all in English, its trees come from an automatic parser, and 79% of the StoryWeaver sentences have fewer than 12 words, the shortest length with a clear effect in all of their languages (p. 10338). What it shows is that these corpora cannot tell the syntactic scale from length. Texts that change one thing at a time, judged by readers, could: the contrast bank of #16.
7. **The Cuban texts settle nothing:** 23 texts, and only 56% of their sentences have enough others of their size.

## After #12 and #31 (2027-01-01)

Ten stories that were in the corpus twice were removed. No StoryWeaver value in the tables of scores moves by more than 0.01, and the points above stand.

## Sources

Futrell et al. (2015) has two corrections. The [first](https://pmc.ncbi.nlm.nih.gov/articles/PMC4593129) replaces figures 2 and 3, which were wrongly labelled; the values quoted here are the same in the corrected figure. The [second](https://pmc.ncbi.nlm.nih.gov/articles/PMC4655573) adds five missing references, among them Liu (2008), who had already compared 20 languages with random trees of the same length. We have not been able to read Liu (2008) in the original.
