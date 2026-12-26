# Two readings of the Fernández Huerta formula

Fernández Huerta (1959) is 206.84 - 0.60 P - 1.02 F, with P the syllables per 100 words; higher is easier. The package reads F as words per sentence, like the Flesch formula it adapts. The 1959 text defines F as sentences per 100 words (Fernández Vivanco and Sanfilippo 2025, p. 35). This experiment ranks both readings against the StoryWeaver levels, to document which one `fernandez_huerta` uses and why.

Corpus: `es-storyweaver`, levels 1 to 4 (1,287 stories). Level 5 is left out until #8 settles where it goes, and `es-cuba-grades` until #9 settles how verse is split. Only the surface features are computed, so the age-of-acquisition norms are not needed.

## Run

```bash
uv run python experiments/2026-12-09-fernandez-huerta-variant/run.py
```

## Results

Rank correlation (Spearman) with the level, with the sign flipped so that positive means the formula agrees with the level:

| reading of F | Spearman with level |
|---|---|
| package (words per sentence) | 0.37 |
| literal 1959 (sentences per 100 words) | 0.08 |

Stories per level: 457, 398, 250 and 182.

## What it showed

The package's reading ranks the StoryWeaver levels clearly better than the literal one. Read literally, more and shorter sentences lower the score, so a text with short sentences comes out harder. The package keeps the words-per-sentence reading, and its definition says so.
