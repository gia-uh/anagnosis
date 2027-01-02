"""Spanish rules: syllables, and null subjects on top of the small spaCy model."""
import re

_STRONG = set("aeoáéóíú")  # accented i/u form a hiatus, so they count as strong
_VOWELS = re.compile(r"[aeiouáéíóúü]+")


def syllables(word: str) -> int:
    """Count syllables by vowel nuclei.

    A run of vowels is one nucleus (a diphthong or triphthong) except where two
    strong vowels meet, which is a hiatus. The u of que/qui/gue/gui is silent, and
    a final y after a vowel is part of the nucleus (rey, muy); y elsewhere is a
    consonant, and the word "y" alone is one syllable.
    """
    w = word.lower()
    if w == "y":
        return 1
    w = re.sub(r"(?<=[qg])u(?=[eiéí])", "", w)
    w = re.sub(r"y$", "i", w).replace("y", "")
    n = 0
    for run in _VOWELS.findall(w):
        n += 1 + sum(a in _STRONG and b in _STRONG for a, b in zip(run, run[1:]))
    return max(n, 1)


# Words that the norms rate alone but that these texts use inside an expression with a meaning of its own:
# "embargo" is rated as a seizure, not as part of "sin embargo". Each with the words that can come before it.
# They get no age (#31).
_FIXED = {"embargo": {"sin"}, "través": {"a"}, "repente": {"de"}, "supuesto": {"por"}, "siquiera": {"ni"}, "cabo": {"a", "al"}}


def fixed_expression(t) -> bool:
    return t.i > 0 and t.nbor(-1).lower_ in _FIXED.get(t.lower_, ())


# Null subjects. A finite main clause with no overt subject is read from the parse of
# es_core_news_sm, the project's model. The small model misses some overt subjects and
# tags some 1st and 2nd persons as 3rd, so a few rules correct its most frequent errors;
# experiments/2026-12-26-null-subjects measures their precision by hand.
_SUBJ = {"nsubj", "nsubj:pass", "csubj", "csubj:pass"}
# Verbs that take no referential subject: weather, and existential haber.
_IMPERSONAL = {"llover", "nevar", "granizar", "tronar", "amanecer", "anochecer", "atardecer", "haber"}
# Nouns that head a time phrase without a preposition ("Esa noche durmió", "Hoy es el día").
_TIME = {"día", "noche", "tarde", "mañana", "vez", "año", "semana", "momento", "rato", "hora", "mes", "tiempo",
         "verano", "invierno", "otoño", "primavera", "domingo", "lunes", "martes", "miércoles", "jueves",
         "viernes", "sábado"}
_CLITIC = {"me", "te", "se", "nos", "lo", "la", "los", "las", "le", "les"}
# 3rd-person strong preterites, which end in an unstressed -o like a 1st-person present.
_STRONG_PRETERITE = ("hizo", "tuvo", "pudo", "puso", "quiso", "supo", "vino", "dijo", "trajo", "hubo", "anduvo",
                     "cupo", "dujo")
# 3rd-person preterites of one syllable, written without an accent.
_SHORT_PRETERITE = {"vio", "dio", "rio", "crio", "guio", "lio", "fio", "frio", "pio"}
# A stressed vowel written before an attached clitic: an imperative ("Déjame", "cómelo").
_ENCLITIC = re.compile(r"[áéíóú].*(me|te|se|nos|lo|la|los|las|le|les)$")


def _finite(t) -> bool:
    return "Fin" in t.morph.get("VerbForm")


def _main_verb(root, rules: bool):
    """The finite verb of the main clause. With rules, a finite copula or auxiliary of the root comes first, since
    the small model sometimes tags the predicate itself as the verb ("No estoy contenta")."""
    if not rules and root.pos_ in ("VERB", "AUX") and _finite(root):
        return root
    for c in root.children:
        if c.dep_ in ("cop", "aux", "aux:pass") and _finite(c):
            return c
    return root if root.pos_ in ("VERB", "AUX") and _finite(root) else None


def _person(verb) -> str | None:
    """Grammatical person read from the ending; the model's tag when the ending says nothing."""
    w = verb.text.lower()
    if w.endswith("mos"):
        return "1"
    if w.endswith(("ste", "steis", "is")) or (w.endswith("s") and w != "es"):
        return "2"
    if w.endswith("oy") or (w.endswith("o") and not w.endswith(_STRONG_PRETERITE) and w not in _SHORT_PRETERITE):
        return "1"
    if (w.endswith(("é", "í")) and w not in ("esté", "dé", "sé")) or w in ("vi", "fui", "di"):
        return "1"
    p = verb.morph.get("Person")
    return p[0] if p else None


def _imperative(root, span) -> bool:
    first = next((t for t in span if not t.is_punct and not t.is_space), None)
    return first is not None and first.i == root.i and bool(_ENCLITIC.search(root.text.lower()))


def _subject_before(verb, span) -> bool:
    """A nominal right before the verb (past clitics, "no" and adverbs), not introduced by a preposition, not a
    time phrase and not a question word, that the model left unattached as subject ("Todos lo vieron", "El vio"
    without its accent)."""
    doc, i = span.doc, verb.i - 1
    while i >= span.start and (doc[i].lower_ in _CLITIC or doc[i].lower_ == "no" or doc[i].pos_ == "ADV"):
        i -= 1
    if i < span.start or doc[i].is_punct:
        return False
    t = doc[i]
    while (span.start <= t.head.i < verb.i and t.head.i != t.i and t.head.lower_ not in _CLITIC):
        t = t.head
    if any(c.dep_ == "case" and c.i < t.i for c in t.children) or (t.i > span.start and doc[t.i - 1].pos_ == "ADP"):
        return False
    if "Int" in t.morph.get("PronType") or t.lower_ in ("qué", "quién", "quiénes", "cuál", "dónde", "cómo", "cuándo"):
        return False  # a question word: when it is the subject the model attaches it as one
    return t.pos_ in ("NOUN", "PROPN", "PRON", "DET") and t.lower_ not in _CLITIC and t.lemma_.lower() not in _TIME


def _impersonal_ser(root, verb) -> bool:
    """ser with no referent: "así es", clefts ("es donde", "así es cómo") and time ("era tiempo de", "hoy es el día")."""
    if verb.lemma_ != "ser":
        return False
    return (root.pos_ == "ADV" or any(c.dep_ == "ccomp" for c in list(root.children) + list(verb.children))
            or (root.pos_ == "NOUN" and root.lemma_.lower() in _TIME))


def main_clause_subject(span, rules: bool = True) -> str | None:
    """How the main clause of a sentence carries its subject.

    None when the sentence has no finite main clause; "overt" when a subject is written; "null" for a
    3rd-person subject left out, the case where a reader may have more than one candidate; "other" for
    1st and 2nd persons, imperatives and verbs with no referential subject. rules=False reads the parse
    alone, as the experiment's baseline.
    """
    if sum(not t.is_punct and not t.is_space for t in span) < 2:
        return None
    root = span.root
    if rules and _imperative(root, span):
        return "other"
    verb = _main_verb(root, rules)
    if verb is None:
        return None
    if any(c.dep_ in _SUBJ for c in root.children) or (rules and _subject_before(verb, span)):
        return "overt"
    person = _person(verb) if rules else (verb.morph.get("Person") or [None])[0]
    if person != "3" or root.lemma_ in _IMPERSONAL or verb.lemma_ in _IMPERSONAL:
        return "other"
    return "other" if rules and _impersonal_ser(root, verb) else "null"
