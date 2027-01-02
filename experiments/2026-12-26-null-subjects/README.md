# Null subjects in the Spanish corpora

No scored feature looks across sentences. In Spanish the subject can be left out ("Juan le dio la pelota a Pedro. Después la perdió." [Juan gave Pedro the ball. Then (he) lost it.]), and the reader has to find it in an earlier sentence. Fernández Vivanco and Sanfilippo (2025, pp. 50-51) list ellipsis and anaphora among the variables that no Spanish formula measures. This experiment is the first step of #17, with no readers involved: count the main clauses that leave their subject out, in the two Spanish corpora, and check whether the count adds anything to sentence length, story length and dependency distance.

## What is counted

`null_subject_share` (`src/anagnosis/lang/es.py`, registered in the syntax family, Spanish only): the share of finite main clauses whose subject is 3rd person and not written. In the 1st and 2nd persons the verb ending says who it is; the 3rd person is where more than one character can fit, which is the hard case #17 is about. Weather verbs and existential *haber*, which take no referential subject, never count as null.

The feature is measured and reported by `anagnosis features`, not scored: it is not in `DIMENSIONS`.

## The parser and its rules

The project parses with spaCy's small Spanish model, `es_core_news_sm`, and improves its output with rules rather than with a larger model. Read from the parse alone, the count is noisy: of 40 sentences it flagged, drawn at random from StoryWeaver, 22 had a real 3rd-person null subject and 2 were doubtful, a precision of 0.55 to 0.60. The errors of that sample gave five rules:

| rule | the model's error | example |
|---|---|---|
| person from the verb ending | 1st and 2nd persons tagged as 3rd | "No estoy contenta", "Te distraes" |
| the copula or auxiliary is the verb | the predicate tagged as the finite verb | "No estoy contenta" |
| an imperative with an attached clitic is not a null subject | imperatives read as 3rd person | "Déjame buscar mi caja" |
| a nominal right before the verb is a subject | written subjects left unattached | "Todos lo vieron", "El vio" without its accent |
| *ser* with no referent | clefts, "así es", time phrases | "así es cómo…", "Hoy es el día…" |

A fresh random sample of 40 sentences flagged with the rules had 29 real null subjects, a precision of 0.73. Then 30 sentences the rules had removed were checked: 24 rightly removed, 6 wrongly, from two causes fixed afterwards (one-syllable preterites such as "vio" read as 1st person, and question words taken for a subject). Under the final rules 39 of the fresh 40 are still flagged, 28 of them real (0.72); a new sample of the final rules has not been checked.

What the rules cannot fix: subjects written after the verb ("Dice Bhaiya"), imperatives with no written accent ("Haz una lista", "recuerda"), impersonal *parecer* ("Parece que…"), and sentences cut by the segmentation. Every checked sentence, with its verdict and the reason for each error, is in `hand-check.jsonl`. They were checked by one reader, the one who wrote the rules.

## Run

```bash
uv run python experiments/2026-12-26-null-subjects/run.py
```

Only the surface and syntax features are computed, so the age-of-acquisition norms are not needed. About three minutes. `results.json` has every number below; `data/removed-by-rules.json` is a fresh sample of what the rules remove, to check by hand.

## Results

Rerun on 2027-01-01 after #12, without ten repeated stories; the numbers from before are in the git history.

Spearman with the label, with 95% intervals that resample whole books (2000 resamples). "Partial" removes the rank of the control from both the share and the label.

| | StoryWeaver (1,356 stories) | Cuba (23 texts) |
|---|---|---|
| mean share, rules | 0.20 | 0.17 |
| mean share, parse alone | 0.22 | 0.19 |
| share with level, rules | 0.23 [0.18, 0.29] | -0.14 [-0.56, 0.33] |
| share with level, parse alone | 0.21 [0.16, 0.26] | -0.06 [-0.49, 0.39] |
| partial, controlling for words per sentence | 0.21 [0.16, 0.27] | -0.13 [-0.58, 0.33] |
| partial, controlling for story length in words | 0.02 [-0.04, 0.08] | -0.24 [-0.65, 0.23] |
| partial, controlling for mean dependency distance | 0.19 [0.13, 0.24] | -0.14 [-0.60, 0.35] |

On StoryWeaver the share itself correlates 0.11 with words per sentence, 0.27 with story length and 0.16 with dependency distance; those three rank the levels at 0.29, 0.81 and 0.43. Seventeen stories have no finite main clause and are left out.

## What it showed

1. **Higher StoryWeaver levels leave the 3rd-person subject out more often** (0.24), and that is neither sentence length (0.22 once it is controlled for) nor dependency distance (0.19), the feature that carries the whole Spanish syntactic fit (`experiments/2026-10-21-calibration-es`). The count measures something the current scales do not.
2. **On these labels it adds nothing beyond story length:** controlling for length leaves 0.03, with an interval around zero. StoryWeaver levels are mostly length (0.81), and longer stories may simply tell more about the same characters, where Spanish drops the subject easily.
3. **The Cuban texts say nothing:** 23 texts, intervals from about -0.6 to 0.3.
4. **The rules raise precision from about 0.6 to 0.7 and barely move the correlations** (0.21 to 0.24), so the signal does not come from the errors they fix.
5. **The count is a proxy.** It does not know whether the character changed or how many candidates fit, which is what #17 expects to make reading harder. That needs readers: the reading study proposed in #17, alongside the annotation pilot of #3.

## After #12 and #31 (2027-01-01)

Ten stories that were in the corpus twice were removed. Every number on StoryWeaver moves by 0.01 or less, and the points above and the decision below stand: at equal story length the share keeps 0.02 [-0.04, 0.08].

## Decision

`null_subject_share` stays a measured feature, outside `DIMENSIONS`. It enters a scale only if a corpus with reading ages, or the reading study, shows that it tracks comprehension beyond length.
