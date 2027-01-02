# Two readings of the Fernández Huerta formula

Fernández Huerta (1959) is 206.84 - 0.60 P - 1.02 F, with P the syllables per 100 words; higher is easier. The package reads F as words per sentence, like the Flesch formula it adapts. The 1959 text defines F as sentences per 100 words (Fernández Vivanco and Sanfilippo 2025, p. 35). This experiment ranks both readings against the labels of the two Spanish corpora, to document which one `fernandez_huerta` uses and why.

Corpora: `es-storyweaver`, every level (1,373 stories, level 5 first as the easiest), and `es-cuba-grades` (23 texts, verse parsed by stanza). Only the surface features are computed, so the age-of-acquisition norms are not needed.

First run on 2026-12-09 on StoryWeaver levels 1 to 4 only (package 0.37, literal 0.08), while #8 and #9 were open; extended on 2026-12-26 once both were merged, and rerun on 2027-01-01 after #12, without ten repeated stories (package 0.32 instead of 0.31).

## Run

```bash
uv run python experiments/2026-12-09-fernandez-huerta-variant/run.py
```

## Results

Rank correlation (Spearman) with the level, with the sign flipped so that positive means the formula agrees with the level:

| reading of F | StoryWeaver | Cuba |
|---|---|---|
| package (words per sentence) | 0.32 | 0.11 |
| literal 1959 (sentences per 100 words) | 0.05 | 0.05 |

Texts per level: StoryWeaver 96, 449, 398, 249 and 181 (level 5, then 1 to 4); Cuba 5, 3, 3, 9, 0 and 3 (grades 3 to 8).

## What it showed

The package's reading ranks the StoryWeaver levels clearly better than the literal one. On the Cuban texts neither reading ranks the grades, like every sentence measure once verse is parsed by stanza (see `experiments/2026-10-21-calibration-es`). Read literally, more and shorter sentences lower the score, so a text with short sentences comes out harder. The package keeps the words-per-sentence reading, and its definition says so.
