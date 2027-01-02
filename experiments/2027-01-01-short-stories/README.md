# StoryWeaver stories shorter than their level

StoryWeaver publishes a range of words for each reading level, and many stories of the corpus fall short of it (#12). Is text being lost in the translation or when the corpus is built? And 27 stories listed as Spanish are not, or not only, in Spanish: how much do they change the results?

**Nothing seems to be lost:** the English originals are as short. **The 27 stories change little.** Both are noted in `corpora/es-storyweaver/corpus.yaml`, and the corpus keeps its levels and its stories.

## Run

```bash
uv run anagnosis fetch-norms    # once
uv run python experiments/2026-10-21-calibration-es/run.py   # once, to cache the Spanish features
uv run python experiments/2027-01-01-short-stories/run.py
```

The last one takes a few seconds. The first time it downloads the English originals to `data/` (1.7 MB). `results.json` has every number below.

## Method

- **Minimum:** the lower end of the published range, in words (https://storyweaver.org.in/reading-levels). The two easiest levels have none.
- **Pairs:** stories whose English text is in [global-asp/pb-source](https://github.com/global-asp/pb-source), matched by title. A title with two originals is left out.
- **The 27 stories** are listed in `corpus.yaml` under `not_spanish`. Both scales are fitted again without them, out of fold as in `experiments/2026-12-30-feature-ablation`, and scored with Spearman.

## Results

| level | stories | minimum | under it | pairs | Spanish / English words, median | pairs under it, Spanish | pairs under it, English |
|---|---|---|---|---|---|---|---|
| 5 (the easiest) | 96 | | | 1 | 1.06 | | |
| 1 | 449 | | | 23 | 0.97 | | |
| 2 | 398 | 250 | 171 | 24 | 1.01 | 6 | 8 |
| 3 | 249 | 600 | 117 | 13 | 0.98 | 4 | 4 |
| 4 | 181 | 1500 | 129 | 5 | 1.03 | 3 | 3 |

| StoryWeaver | stories | alone | at equal text length | at equal sentence length |
|---|---|---|---|---|
| lexical, every story | 1373 | 0.505 | 0.155 | 0.450 |
| lexical, without the 27 | 1346 | 0.521 | 0.159 | 0.467 |
| syntactic, every story | 1373 | 0.435 | -0.036 | 0.329 |
| syntactic, without the 27 | 1346 | 0.443 | -0.054 | 0.356 |

## What it showed

1. **The short stories come short from the source.** Where both texts exist, the Spanish one has about as many words as the English one, and the originals miss the minimum about as often.
2. **The evidence is thin where it matters most.** In level 4, where 129 of 181 stories fall short, there are only 5 pairs.
3. **The level is what the publisher says, not what the range says.** The corpus keeps it. A level here is a weak label, as `experiments/2026-10-21-calibration-es` already found.
4. **The stories not in Spanish lower both scales a little,** by 0.02 and 0.01. They were in the corpus from the start and stay in it, so that the results can be compared.
