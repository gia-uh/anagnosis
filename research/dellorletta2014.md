# Dell'Orletta et al. 2014: readability of sentences

**Link:** https://aclanthology.org/W14-1820/

**Read:** the original, whole text.

**Claim:** Judging the difficulty of one sentence takes more features than judging a document, about 30 against about 14, and syntactic features matter in both (pp. 166, 170).

**Method:** Italian newspaper articles against articles written for adults with little schooling or mild intellectual disabilities (p. 165). For documents, 319 of each kind, a fifth of them for testing (p. 168). Features enter a maximum entropy model one at a time, which gives a ranking.

**What we take:** The ranks for documents (table 1, p. 166): sentence length 1, word length 2, chains of subordinate clauses 5, longest dependency 6, mean dependency length 8. It is the only study we have found that tests dependency length on texts of two difficulties. It separates two kinds of newspaper, not school grades, and a rank in a model is not a correlation with difficulty.

**Cited by:** letters_per_word, clauses_per_sentence, mean_dependency_distance
