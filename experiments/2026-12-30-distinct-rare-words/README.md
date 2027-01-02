# Rare words counted once, and what is left at equal text length

`rare_word_share` does not rank the Spanish texts (0.03 on StoryWeaver). It counts every occurrence of a word, and Chen and Meurers (2016, p. 88) find that mean word frequency tracks the grade only when each distinct word counts once. Does that fix it (#27)? The answer needs a control for text length, which turned out to matter for the scales too.

## Run

```bash
uv run anagnosis fetch-norms    # once
uv run python experiments/2026-10-21-calibration-en/run.py   # once, to cache the English features
uv run python experiments/2026-10-21-calibration-es/run.py   # once, to cache the Spanish features
uv run python experiments/2026-12-30-distinct-rare-words/run.py
```

The last one takes about a minute and a half the first time, while it caches the words of every text in `data/`, and about 25 seconds after that. `results.json` has every number below.

## Method

- **Three counts of the same words,** proper nouns excluded: every occurrence (the feature in the package), each distinct word once, and each distinct word once in samples of 20 words. The last one is the value expected over all random samples of 20 words of the text, computed exactly, so a long text and a short one are compared at the same size. The same three for mean frequency, the measure of Chen and Meurers, with the sign flipped so that higher means rarer.
- The score is Spearman with the level. **At equal length** is the partial Spearman, with the ranks of the number of words held constant. **By strata** is a second check: the mean Spearman inside 20 groups of texts of similar length.
- The scales are fitted out of fold as in `experiments/2026-12-30-feature-ablation`.
- Intervals are 95%, from 2000 resamples of whole books. Differences are paired.
- **The control can take away too much.** If the texts of a higher level are longer and also harder, holding length constant removes part of the real difficulty with it. The value alone and the value at equal length are best read as two ends.

## Results

Spanish numbers rerun on 2027-01-01 after #12 and #31 (ten repeated stories removed, the nouns of six fixed expressions with no age of acquisition); the numbers from before are in the git history.

### Counting each word once

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| share, every occurrence | 0.47 [0.26, 0.61] | 0.30 [0.05, 0.57] | 0.03 [-0.03, 0.08] | 0.02 [-0.41, 0.44] |
| share, every occurrence, at equal length | 0.43 [0.24, 0.56] | 0.29 [0.03, 0.57] | 0.03 [-0.02, 0.09] | 0.16 [-0.25, 0.47] |
| share, distinct words | 0.54 [0.32, 0.68] | 0.36 [0.04, 0.64] | 0.34 [0.29, 0.39] | 0.08 [-0.27, 0.45] |
| share, distinct words, at equal length | 0.49 [0.29, 0.62] | 0.35 [0.00, 0.64] | 0.06 [0.01, 0.12] | 0.02 [-0.33, 0.37] |
| share, distinct words in equal samples | 0.49 [0.27, 0.63] | 0.31 [0.03, 0.59] | 0.00 [-0.05, 0.05] | 0.02 [-0.41, 0.45] |
| share, distinct words in equal samples, at equal length | 0.45 [0.25, 0.58] | 0.31 [0.01, 0.59] | 0.03 [-0.02, 0.09] | 0.18 [-0.24, 0.49] |
| mean frequency, every occurrence | 0.43 [0.20, 0.59] | 0.23 [-0.02, 0.49] | -0.10 [-0.15, -0.04] | -0.05 [-0.48, 0.41] |
| mean frequency, every occurrence, at equal length | 0.40 [0.19, 0.54] | 0.23 [-0.02, 0.49] | 0.00 [-0.06, 0.05] | 0.20 [-0.23, 0.52] |
| mean frequency, distinct words | 0.57 [0.35, 0.72] | 0.35 [-0.07, 0.64] | 0.55 [0.51, 0.60] | 0.30 [-0.17, 0.67] |
| mean frequency, distinct words, at equal length | 0.51 [0.30, 0.66] | 0.32 [-0.14, 0.64] | 0.07 [0.01, 0.13] | 0.11 [-0.38, 0.54] |
| mean frequency, distinct words in equal samples | 0.45 [0.22, 0.62] | 0.27 [-0.07, 0.55] | -0.09 [-0.14, -0.03] | -0.06 [-0.49, 0.38] |
| mean frequency, distinct words in equal samples, at equal length | 0.43 [0.21, 0.58] | 0.26 [-0.11, 0.55] | 0.01 [-0.04, 0.07] | 0.16 [-0.25, 0.49] |

Distinct words minus every occurrence: 0.07 [0.04, 0.10] on the readers, 0.05 [0.03, 0.08] at equal length; 0.06 [-0.04, 0.13] on the years, 0.05 [-0.05, 0.12] at equal length; 0.31 [0.27, 0.34] on StoryWeaver, 0.026 [-0.005, 0.054] at equal length.

### The scales at equal length

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| lexical | 0.66 [0.41, 0.82] | 0.56 [0.19, 0.76] | 0.50 [0.46, 0.55] | 0.42 [-0.02, 0.76] |
| lexical, at equal length | 0.61 [0.37, 0.78] | 0.54 [0.18, 0.76] | 0.16 [0.10, 0.21] | 0.48 [0.03, 0.76] |
| lexical with distinct words | 0.66 [0.41, 0.82] | 0.55 [0.19, 0.76] | 0.50 [0.46, 0.55] | 0.46 [0.02, 0.77] |
| lexical with distinct words, at equal length | 0.61 [0.37, 0.78] | 0.54 [0.18, 0.76] | 0.15 [0.10, 0.21] | 0.49 [0.04, 0.78] |
| syntactic | 0.37 [0.06, 0.60] | 0.35 [-0.07, 0.71] | 0.43 [0.38, 0.48] | 0.08 [-0.36, 0.49] |
| syntactic, at equal length | 0.29 [-0.01, 0.53] | 0.33 [-0.09, 0.70] | -0.04 [-0.10, 0.03] | -0.06 [-0.51, 0.42] |
| long-word share | 0.60 [0.35, 0.77] | 0.43 [0.06, 0.66] | 0.31 [0.26, 0.36] | 0.52 [0.16, 0.75] |
| long-word share, at equal length | 0.55 [0.31, 0.72] | 0.41 [0.04, 0.66] | 0.11 [0.05, 0.16] | 0.47 [0.03, 0.75] |
| flesch_reading_ease | 0.56 [0.26, 0.77] | 0.51 [0.10, 0.76] |  |  |
| flesch_reading_ease, at equal length | 0.50 [0.21, 0.72] | 0.49 [0.07, 0.75] |  |  |
| crawford |  |  | 0.37 [0.32, 0.42] | 0.16 [-0.26, 0.53] |
| crawford, at equal length |  |  | -0.03 [-0.09, 0.03] | 0.03 [-0.50, 0.47] |

| StoryWeaver, lexical minus | alone | at equal length |
|---|---|---|
| long-word share | 0.193 [0.144, 0.242] | 0.048 [-0.001, 0.097] |
| crawford | 0.133 [0.083, 0.185] | 0.181 [0.117, 0.245] |

By strata, StoryWeaver gives 0.15 for lexical, -0.02 for syntactic, 0.10 for long-word share, -0.01 for crawford.

## What it showed

1. **Counting distinct words does not fix the feature in Spanish.** On StoryWeaver it rises from 0.03 to 0.34, but falls to 0.06 at equal length and to 0.00 in samples of equal size. In a longer text the common words repeat, so the share of rare words among the distinct ones goes up with length, and StoryWeaver's levels are mostly length: a median of 50 words in the easiest level and 1060 in the hardest. Other cuts, from Zipf 3 to 5, do the same.
2. **Mean frequency is the clearest warning.** Over distinct words it ranks StoryWeaver at 0.55, above the lexical scale, and 0.08 at equal length. In Chen and Meurers the texts also get longer with the grade, from 153 words on average in the first of five levels to 401 in the last (p. 87); we do not know how much of their result is length.
3. **In the English readers a small gain stays,** +0.05 at equal length, but the lexical scale does not improve with it: 0.66 either way. The feature stays as it is.
4. **The rare words of the Spanish stories are not hard words.** The ones found in most stories are *gritó*, *corrió*, *miró*, *sonrió*, *sentó*, *pájaro*, *grita*, *elefante*: story verbs in the past tense and animals. Of the 100 found in most stories, 70 are in the age-of-acquisition norms and 69 of those are learned before the age of seven; the median is 3.9 years, against 6.9 for all the norms. Frequency comes mostly from texts for adults, so in children's stories it marks as rare many words that are learned early.
5. **On StoryWeaver most of what the scales rank goes with length.** At equal length lexical falls from 0.50 to 0.15, still above zero, and syntactic to -0.04. Lexical stays ahead of Crawford, the best formula there, but its lead over long-word share can no longer be told from zero.
6. **In the English corpora the scales hold,** 0.61 and 0.54 for lexical, where the books were cut into passages of about 200 words, so length says little about the level.

## After #12 and #31 (2027-01-01)

Ten stories that were in the corpus twice were removed, and the nouns of six fixed expressions (#31) no longer get an age of acquisition. The points above stand. At equal length lexical is at 0.16 [0.10, 0.21] and its lead over long-word share at 0.048 [-0.001, 0.097], still not clearly above zero.
