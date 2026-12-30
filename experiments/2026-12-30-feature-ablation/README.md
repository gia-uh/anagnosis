# What each scored feature adds

For each of the nine features in the two scales (#13): its weight, how well it ranks texts on its own, and what its scale loses without it. These are the numbers on the feature cards, `anagnosis features NAME`.

## Run

```bash
uv run anagnosis fetch-norms    # once
uv run python experiments/2026-10-21-calibration-en/run.py   # once, to cache the English features
uv run python experiments/2026-10-21-calibration-es/run.py   # once, to cache the Spanish features
uv run python experiments/2026-12-30-feature-ablation/run.py
```

The last one takes about a minute. `results.json` has every number below; the same run writes `src/anagnosis/card_values.json`, and a test checks that the two agree.

## Method

- The scales are fitted out of fold as in `experiments/2026-10-21-scales-vs-formulas`, and give the same values. The score is Spearman with the level.
- **Left out one at a time:** the scale is fitted again without the feature, and the change in Spearman is reported. A negative change is a loss.
- **Left out by group:** the same with all the features that measure nearly the same thing. One at a time they cover for each other, so a small loss does not mean that a feature is useless.
- **Alone:** the raw feature, with no fit.
- Weights come from a fit on every text of the language, per standard deviation of the feature.
- Intervals are 95%, from 2000 resamples of whole books. Differences are paired. The English corpora have 17 and 7 books, so theirs are likely too narrow.
- The fit takes 1000 steps instead of the default 3000. With 3000, 3 of the 483 numbers change at two decimals, all but one by less than 0.007; the exception is one end of a Cuban interval, by 0.02.

## Results

### Left out by group

Change in the lexical scale, whose values are 0.66, 0.56, 0.50 and 0.42:

| without | readers (17 books) | years (7) | StoryWeaver (1373) | Cuba (23) |
|---|---|---|---|---|
| age of acquisition | -0.048 [-0.104, -0.002] | -0.100 [-0.152, -0.018] | -0.194 [-0.243, -0.145] | 0.098 [-0.472, 0.645] |
| word length | -0.004 [-0.021, 0.013] | 0.008 [-0.038, 0.078] | -0.001 [-0.006, 0.005] | -0.027 [-0.123, 0.027] |
| word length and rare words | -0.004 [-0.021, 0.014] | 0.008 [-0.038, 0.078] | -0.001 [-0.006, 0.005] | -0.027 [-0.123, 0.027] |

### Left out one at a time

| | weight, English | weight, Spanish | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|---|---|
| aoa_mean | 0.46 | 0.17 | -0.006 | -0.005 | -0.003 | 0.036 |
| aoa_p90 | 0.82 | 0.86 | 0.001 | -0.012 | -0.017 | -0.049 |
| aoa_late_share | 0.00 | 0.00 | 0.000 | 0.000 | 0.000 | 0.000 |
| rare_word_share | 0.00 | 0.00 | 0.001 | 0.000 | 0.000 | 0.000 |
| letters_per_word | 0.00 | 0.00 | 0.000 | 0.000 | 0.000 | 0.000 |
| syllables_per_word | 0.20 | 0.08 | 0.002 | -0.003 | -0.001 | -0.007 |
| long_word_share | 0.30 | 0.00 | -0.002 | 0.006 | 0.000 | 0.006 |
| clauses_per_sentence | 0.00 | 0.00 | 0.005 | 0.000 | 0.000 | 0.000 |
| mean_dependency_distance | 0.78 | 0.90 | -0.070 | -0.081 | -0.082 | -0.013 |

Of these changes, only two have an interval that excludes zero, both without mean_dependency_distance: readers -0.070 [-0.128, -0.004] and StoryWeaver -0.082 [-0.121, -0.042]. The syntactic scale is 0.37, 0.35, 0.43 and 0.08.

### Alone

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
AL| aoa_mean | 0.46 | 0.17 | -0.006 | -0.005 | -0.003 | 0.036 |
| aoa_p90 | 0.82 | 0.86 | 0.001 | -0.012 | -0.017 | -0.049 |
| aoa_late_share | 0.00 | 0.00 | 0.000 | 0.000 | 0.000 | 0.000 |
| rare_word_share | 0.00 | 0.00 | 0.001 | 0.000 | 0.000 | 0.000 |
| letters_per_word | 0.00 | 0.00 | 0.000 | 0.000 | 0.000 | 0.000 |
| syllables_per_word | 0.20 | 0.08 | 0.002 | -0.003 | -0.001 | -0.007 |
| long_word_share | 0.30 | 0.00 | -0.002 | 0.006 | 0.000 | 0.006 |
| clauses_per_sentence | 0.00 | 0.00 | 0.005 | 0.000 | 0.000 | 0.000 |
| mean_dependency_distance | 0.78 | 0.90 | -0.070 | -0.081 | -0.082 | -0.013 |

## What it showed

1. **The lexical scale is, in practice, age of acquisition.** Fitted on those three features alone it does as well as with all seven; without them it loses 0.05 to 0.19 on the three larger corpora. aoa_mean or aoa_p90 alone comes within 0.02 of the whole scale there.
2. **The syntactic scale is, in practice, mean dependency distance,** which alone does at least as well as the fitted scale. It also grows with sentence length (Spearman 0.78 to 0.86 with words per sentence), which is #16.
3. **Four features have weight 0 in both languages:** aoa_late_share, rare_word_share, letters_per_word and clauses_per_sentence. In Spanish long_word_share does too. They stay in the scales for now: taking them out changes what the scales are, and that is a separate decision.
4. **Weight 0 is not the same as no signal.** All of them rank some corpus alone. The fit drops them because a neighbour already carries what they know.
5. **rare_word_share does not rank the Spanish texts:** 0.03 on StoryWeaver, with an interval around zero. It counts every occurrence of a word. Chen and Meurers (2016) find in English that mean frequency tracks the level only when each distinct word counts once. Whether that explains the Spanish result is not tested here.
6. **The Cuban texts settle nothing about the ablation:** with 23 texts, the interval without age of acquisition runs from -0.47 to 0.64. Alone, only letters_per_word (0.55) and long_word_share (0.52) rank them with an interval above zero, and both have weight 0 in Spanish, where the fit follows StoryWeaver's 1373 texts.

## At equal text length (added after #27)

`experiments/2026-12-30-distinct-rare-words` found that most of what the scales rank on StoryWeaver goes with text length. The same run now also gives each feature alone with the ranks of the number of words held constant (partial Spearman), and the cards show it. The numbers above did not change.

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| aoa_mean | 0.61 [0.38, 0.77] | 0.53 [0.14, 0.76] | 0.16 [0.10, 0.22] | 0.58 [0.23, 0.80] |
| aoa_p90 | 0.59 [0.37, 0.75] | 0.54 [0.16, 0.75] | 0.15 [0.09, 0.20] | 0.45 [-0.01, 0.75] |
| aoa_late_share | 0.59 [0.37, 0.73] | 0.55 [0.23, 0.72] | 0.10 [0.04, 0.17] | 0.30 [-0.25, 0.70] |
| rare_word_share | 0.43 [0.24, 0.56] | 0.29 [0.03, 0.57] | 0.04 [-0.02, 0.09] | 0.16 [-0.25, 0.47] |
| letters_per_word | 0.50 [0.29, 0.66] | 0.35 [-0.10, 0.65] | 0.11 [0.06, 0.17] | 0.53 [0.10, 0.78] |
| syllables_per_word | 0.52 [0.28, 0.69] | 0.41 [0.04, 0.66] | 0.10 [0.04, 0.16] | 0.13 [-0.32, 0.51] |
| long_word_share | 0.55 [0.31, 0.72] | 0.41 [0.04, 0.66] | 0.11 [0.05, 0.16] | 0.47 [0.03, 0.75] |
| clauses_per_sentence | 0.26 [-0.02, 0.51] | 0.33 [-0.10, 0.70] | -0.04 [-0.10, 0.03] | -0.08 [-0.52, 0.38] |
| mean_dependency_distance | 0.33 [0.05, 0.56] | 0.38 [-0.05, 0.72] | -0.04 [-0.11, 0.03] | 0.01 [-0.47, 0.47] |

On StoryWeaver the age-of-acquisition and word-length features keep 0.10 to 0.16, and the two syntactic ones do not rank the levels. In English every feature keeps most of its value.

## At equal sentence length (added after #16)

`experiments/2026-12-30-random-order-baseline` found that mean dependency distance cannot be told from sentence length in these corpora. The same run now also gives each feature alone with the ranks of the words per sentence held constant (partial Spearman), and the cards show it. The numbers above did not change.

| | readers | years | StoryWeaver | Cuba |
|---|---|---|---|---|
| aoa_mean | 0.55 [0.35, 0.69] | 0.45 [0.08, 0.68] | 0.44 [0.39, 0.49] | 0.42 [0.01, 0.75] |
| aoa_p90 | 0.53 [0.32, 0.67] | 0.46 [0.13, 0.65] | 0.45 [0.40, 0.50] | 0.41 [-0.07, 0.76] |
| aoa_late_share | 0.53 [0.32, 0.66] | 0.46 [0.20, 0.62] | 0.45 [0.40, 0.49] | 0.24 [-0.32, 0.66] |
| rare_word_share | 0.37 [0.15, 0.50] | 0.24 [0.04, 0.48] | 0.06 [0.01, 0.12] | 0.04 [-0.41, 0.50] |
| letters_per_word | 0.42 [0.21, 0.56] | 0.26 [-0.12, 0.56] | 0.27 [0.22, 0.32] | 0.60 [0.26, 0.82] |
| syllables_per_word | 0.45 [0.25, 0.60] | 0.34 [0.01, 0.56] | 0.27 [0.22, 0.32] | 0.12 [-0.34, 0.52] |
| long_word_share | 0.48 [0.27, 0.64] | 0.34 [0.01, 0.57] | 0.27 [0.22, 0.32] | 0.54 [0.20, 0.78] |
| clauses_per_sentence | -0.04 [-0.17, 0.12] | 0.01 [-0.32, 0.58] | 0.21 [0.15, 0.26] | 0.00 [-0.46, 0.47] |
| mean_dependency_distance | 0.08 [-0.05, 0.24] | 0.10 [-0.17, 0.56] | 0.34 [0.29, 0.40] | 0.16 [-0.33, 0.54] |
| lexical scale | 0.55 [0.34, 0.70] | 0.47 [0.11, 0.68] | 0.45 [0.41, 0.50] | 0.42 [-0.05, 0.76] |
| syntactic scale | 0.02 [-0.16, 0.21] | 0.00 [-0.19, 0.28] | 0.33 [0.28, 0.39] | 0.06 [-0.40, 0.45] |

In English the lexical features keep most of their value, and the two syntactic ones do not rank the levels. On StoryWeaver the syntactic ones keep 0.21 and 0.34 here, but nothing at equal text length: its longer stories also have longer sentences.
