# Futrell, Mahowald and Gibson 2015: dependency length in 37 languages

**Link:** https://doi.org/10.1073/pnas.1502134112

**Read:** the original, whole text, and its two corrections (figures 2 and 3 were mislabelled; five references were missing, among them Liu 2008).

**Claim:** In 37 languages, words that depend on each other are closer than chance would put them (p. 10337).

**Method:** Each sentence of a parsed corpus against 100 random orders of its own dependency tree. All 37 languages are shorter than the free random orders; against random orders with a fixed pattern, all but Telugu, a small corpus (pp. 10337-10338). Punctuation and the root are not counted (pp. 10339-10340).

**What we take:** The idea of comparing a sentence with random orders of itself, to take its length out of the measure. We tried it in `experiments/2026-12-30-random-order-baseline` and added no feature: the ratio follows sentence length with the sign reversed. The paper is about languages, not about difficulty. That long dependencies cost the reader more is something it takes from other studies (p. 10336).

**Cited by:** no feature
