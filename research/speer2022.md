# Speer 2022: wordfreq, a library of word frequencies

**Link:** https://github.com/rspeer/wordfreq

**Read:** its documentation, in version 3.1.1. It is software, not a paper.

**Claim:** It gives the frequency of a word in over 40 languages, on the Zipf scale: 6 is once per thousand words, 3 is once per million.

**Method:** It combines several sources, and for each word drops the one with the highest and the one with the lowest frequency. For English and for Spanish the sources are seven: Wikipedia, subtitles, news, books, web pages, Twitter and Reddit.

**What we take:** The frequencies behind `rare_word_share`; the cut at Zipf 4 is ours. The sources are mostly written by and for adults, so a word that children know early can look rare. An unknown word gets 0 and counts as rare. Nothing in it is about reading difficulty.

**Cited by:** rare_word_share
