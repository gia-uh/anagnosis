# Baselines and intervals the first report lacks

Three checks on the comparison in `reports/2026-10-21-scales-vs-formulas` (#15), on the four calibration corpora as they stand after #8 and #9:

1. Does the lexical scale beat the share of long words, a count with no norms and no fitting?
2. Do the scales still rank texts when only neighbouring levels are compared?
3. How far do the three Spanish formulas repeat each other?

## Run

```bash
uv run anagnosis fetch-norms    # once
uv run python experiments/2026-10-21-calibration-en/run.py   # once, to cache the English features
uv run python experiments/2026-10-21-calibration-es/run.py   # once, to cache the Spanish features
uv run python experiments/2026-12-30-baselines-and-intervals/run.py
```

The last one takes about two minutes. `results.json` has every number below.

## Method

- Lexical and syntactic are fitted out of fold as in `experiments/2026-10-21-scales-vs-formulas`, whose values they reproduce. Long-word share (words of more than six letters), text length in words and the formulas are not fitted. Every score is oriented so that higher means harder.
- **Bands.** Spearman with the level, computed only on the texts of two neighbouring levels, then of three. Two is the stricter test: it asks whether a score tells a level from the next one. Three is the closer to Nelson et al. (2012, p. 37), who cut their texts into bands of three grades; on their state test passages, correlations of 0.48 to 0.79 over all grades (p. 23) fall to between about 0.13 and 0.37 within a band (read off the chart on p. 38). A band needs three texts in each level.
- **Probability of ordering a pair**, for bands of two: the chance that a text of the higher level scores above one of the lower level, ties counting half. Chance is 0.50.
- Intervals are 95%, from 2000 resamples of whole books. Differences are paired. "Mean" averages the bands of a corpus with equal weight.
- **A band has no interval when one of its levels comes from a single book,** because level and book cannot be told apart there. This is the case of the sixth and seventh readers and of three of the four school years, so those two corpora have no interval for their means either. Bands with two to four books a level do have one, and it is likely too narrow.

## Results

Spanish numbers rerun on 2027-01-01 after #12 and #31 (ten repeated stories removed, the nouns of six fixed expressions with no age of acquisition); the numbers from before are in the git history.

### 1. Long-word share alone

Spearman with the level over the full range:

| | readers (17 books) | years (7) | StoryWeaver (1373) | Cuba (23) |
|---|---|---|---|---|
| lexical | 0.66 [0.41, 0.82] | 0.56 [0.19, 0.76] | 0.50 [0.46, 0.55] | 0.42 [-0.02, 0.76] |
| long-word share | 0.60 [0.35, 0.77] | 0.43 [0.06, 0.66] | 0.31 [0.26, 0.36] | 0.52 [0.16, 0.75] |
| lexical minus long-word share | +0.06 [0.01, 0.11] | +0.13 [0.04, 0.18] | +0.19 [0.14, 0.24] | -0.09 [-0.63, 0.44] |

### 2. Neighbouring levels

Mean over the bands of each corpus. The best formula is the one that does best over the full range: Flesch reading ease in English, Crawford in Spanish.

| | full range | bands of three | bands of two | probability of ordering a pair |
|---|---|---|---|---|
| **StoryWeaver** | | | | |
| lexical | 0.50 [0.46, 0.55] | 0.38 [0.35, 0.41] | 0.22 [0.19, 0.24] | 0.63 [0.61, 0.65] |
| syntactic | 0.43 [0.38, 0.48] | 0.33 [0.29, 0.37] | 0.20 [0.17, 0.24] | 0.63 [0.60, 0.65] |
| long-word share | 0.31 [0.26, 0.36] | 0.24 [0.20, 0.27] | 0.12 [0.09, 0.15] | 0.57 [0.55, 0.59] |
| Crawford | 0.37 [0.32, 0.42] | 0.28 [0.24, 0.32] | 0.15 [0.11, 0.18] | 0.59 [0.57, 0.61] |
| text length in words | 0.82 [0.79, 0.84] | 0.70 [0.68, 0.72] | 0.48 [0.45, 0.51] | 0.80 [0.78, 0.82] |
| **readers** | | | | |
| lexical | 0.66 [0.41, 0.82] | 0.41 | 0.25 | 0.66 |
| syntactic | 0.37 [0.06, 0.60] | 0.15 | 0.11 | 0.57 |
| long-word share | 0.60 [0.35, 0.77] | 0.36 | 0.25 | 0.66 |
| Flesch reading ease | 0.56 [0.26, 0.77] | 0.31 | 0.22 | 0.64 |
| text length in words | 0.35 [0.16, 0.50] | 0.19 | 0.12 | 0.58 |
| **years** | | | | |
| lexical | 0.56 [0.19, 0.76] | 0.46 | 0.46 | 0.81 |
| syntactic | 0.36 [-0.07, 0.71] | 0.28 | 0.34 | 0.72 |
| long-word share | 0.43 [0.06, 0.66] | 0.34 | 0.34 | 0.73 |
| Flesch reading ease | 0.51 [0.10, 0.76] | 0.42 | 0.41 | 0.77 |
| text length in words | 0.14 [-0.13, 0.35] | 0.17 | -0.01 | 0.50 |
| **Cuba** (not informative: 3 to 9 texts a grade, none in grade 7) | | | | |
| lexical | 0.42 [-0.02, 0.76] | 0.09 [-0.31, 0.47] | 0.10 [-0.21, 0.37] | 0.57 [0.39, 0.73] |
| long-word share | 0.52 [0.16, 0.75] | 0.27 [0.01, 0.52] | 0.12 [-0.18, 0.39] | 0.57 [0.35, 0.73] |

On StoryWeaver, lexical minus long-word share is +0.09 [0.07, 0.12] in bands of two and lexical minus Crawford +0.07 [0.03, 0.10]; lexical minus text length is -0.27 [-0.30, -0.23].

The lexical scale, band by band:

| StoryWeaver | Spearman | probability of ordering a pair |
|---|---|---|
| level 5 (the easiest) and 1 | 0.09 [-0.01, 0.17] | 0.57 [0.50, 0.63] |
| 1 and 2 | 0.27 [0.20, 0.33] | 0.65 [0.62, 0.69] |
| 2 and 3 | 0.36 [0.29, 0.43] | 0.71 [0.67, 0.76] |
| 3 and 4 | 0.15 [0.06, 0.24] | 0.59 [0.53, 0.64] |

| readers | books | Spearman | probability of ordering a pair |
|---|---|---|---|
| first and second | 2 and 3 | 0.63 [0.39, 0.83] | 0.92 [0.83, 0.99] |
| second and third | 3 and 4 | 0.25 [-0.35, 0.64] | 0.65 [0.26, 0.89] |
| third and fourth | 4 and 3 | 0.57 [0.20, 0.76] | 0.83 [0.63, 0.97] |
| fourth and fifth | 3 and 3 | -0.10 [-0.44, 0.19] | 0.44 [0.22, 0.62] |
| fifth and sixth | 3 and 1 | 0.48 | 0.82 |
| sixth and seventh | 1 and 1 | -0.34 | 0.31 |

### 3. The Spanish formulas

On StoryWeaver (1,373 stories):

| | Spearman | pairs of stories ordered the other way |
|---|---|---|
| Fernández Huerta and Szigriszt-Pazos | 1.00 | 0.6% |
| Fernández Huerta and Crawford | 0.75 | 20.1% |
| Szigriszt-Pazos and Crawford | 0.74 | 20.6% |

Fernández Huerta follows syllables per word (0.90, against 0.45 with words per sentence); Crawford follows words per sentence (0.90, against 0.48 with syllables per word).

## What it showed

1. **The lexical scale beats long-word share on three corpora,** by 0.06 to 0.19 with intervals above zero. Long words are one of its inputs, so the gain is what the other features and the fit add. On the Cuban texts long-word share alone reaches 0.52: lexical is not the only measure that ranks them, only the best of the scales and formulas compared in `experiments/2026-10-21-scales-vs-formulas`.
2. **The scales rank neighbouring levels worse than the full range,** as in Nelson et al. Lexical falls from 0.50 to 0.22 on StoryWeaver, from 0.66 to 0.25 on the readers and from 0.56 to 0.46 on the years. On StoryWeaver, given one story from each of two neighbouring levels, it orders them correctly 63% of the time.
3. **Its lead survives there on StoryWeaver; on the readers it is not seen.** On StoryWeaver it stays ahead of long-word share and of Crawford. On the readers its mean equals that of long-word share (0.25), with too few books for an interval, so its lead over the full range may come only from levels further apart.
4. **Text length tells neighbouring StoryWeaver levels apart better than anything else** (80% of pairs). Its levels are largely a length grade at every step, not only between the extremes.
5. **The English corpora cannot settle the question.** With one to four books a level, a band compares a few books, not two levels; the order reverses between the sixth and seventh readers, one book each.
6. **Fernández Huerta and Szigriszt-Pazos are one baseline, not two.** Crawford is a different one.

## After #27

On StoryWeaver the lead of the lexical scale over long-word share, +0.19 above, is 0.047 [-0.004, 0.097] once the number of words is held constant, so it can no longer be told from zero there. On the readers and the years it does not change (0.06 [0.01, 0.11] and 0.13 [0.04, 0.19]). See `experiments/2026-12-30-distinct-rare-words`.

## After #12 and #31 (2027-01-01)

Ten stories that were in the corpus twice were removed, and the nouns of six fixed expressions (#31) no longer get an age of acquisition. The points above stand, with one change of detail: between level 5, the easiest, and level 1 the lexical scale can no longer be told from chance (0.09 [-0.01, 0.17], before 0.10 [0.01, 0.18]). Its mean over neighbouring levels stays at 0.22.
