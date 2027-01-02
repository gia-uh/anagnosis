# Fernández Vivanco and Sanfilippo 2025: review of Spanish readability formulas

**Link:** https://doi.org/10.14198/ELUA.29266

**Read:** the original, whole text.

**Claim:** The Spanish formulas repeat the same few counts. Three variables, word length in letters, word length in syllables and sentence length in words, are enough to compute nine of them (p. 48). The authors propose qualitative variables from plain language and text simplification (pp. 50-51).

**Method:** A review of the formulas published for Spanish from 1956 to 2024, with the variables of each one (table 19, p. 49). It measures no texts.

**What we take:** How Fernández Huerta defined his formula, with sentences per 100 words where Flesch has words per sentence (p. 35); we compare both in `experiments/2026-12-09-fernandez-huerta-variant`. Also what we know of López Rodríguez (1981), who tested variables with cloze tests on pupils aged 12 and 13 (p. 37), and of Moro, Cabero and Rodríguez Diéguez (1992) (p. 38). Two cautions. It says that formulas with the same variables put texts in the same order (p. 48), but on StoryWeaver Crawford reverses one pair in five against Fernández Huerta (`experiments/2026-12-30-baselines-and-intervals`). And it gives Flesch-Kincaid a scale from 0 to 100 (p. 32), while `flesch_kincaid_grade` is a school grade.

**Cited by:** letters_per_word, syllables_per_word, long_word_share, fernandez_huerta, rare_word_share
