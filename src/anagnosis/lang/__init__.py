"""Per-language rules, keyed by ISO 639-1 code."""
from . import en, es

SYLLABLES = {"es": es.syllables, "en": en.syllables}
FIXED_EXPRESSION = {"es": es.fixed_expression}  # none listed for English
