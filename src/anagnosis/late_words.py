"""The words of a text that are learned latest: what the age-of-acquisition features see, word by word."""
from __future__ import annotations

import re
from collections import Counter

from .doc import Doc
from .extractors.vocabulary import rated_words
from .lang import FIXED_EXPRESSION

CONTEXT = 30  # characters shown on each side of a word
SHOWN = 10  # words outside the norms that the table names


def _context(text: str, start: int, end: int, first: int, last: int) -> str:
    """The word with what surrounds it, inside its sentence, on one line."""
    before, after = text[max(first, start - CONTEXT):start], text[end:min(last, end + CONTEXT)]
    if start - CONTEXT > first:
        before = "…" + re.sub(r"^\S*\s+", "", before)
    if end + CONTEXT < last:
        after = re.sub(r"\s+\S*$", "", after) + "…"
    return " ".join((before + text[start:end] + after).split())


def late_words(doc: Doc, top: int) -> dict:
    """The `top` words with the highest age, and the content words the norms do not have.

    A word is the entry of the norms that gave the age, usually the lemma. Its place is its first occurrence.
    """
    fixed = FIXED_EXPRESSION.get(doc.lang, lambda t: False)
    found, missing, total = {}, Counter(), 0
    for p in doc.paragraphs:
        for s in p.sentences:
            for t, word, age in rated_words(s.span, doc.lang):
                total += 1
                if age is None:
                    missing[t.text.lower()] += 1
                    continue
                if word not in found:
                    start = p.start + t.idx
                    end = start + len(t.text)
                    found[word] = {"word": word, "age": age, "count": 0, "in_fixed_expression": 0, "start": start, "end": end,
                                   "line": doc.source.count("\n", 0, start) + 1,
                                   "context": _context(doc.masked, start, end, s.start, s.end)}
                found[word]["count"] += 1
                found[word]["in_fixed_expression"] += fixed(t)
    latest = sorted(found.values(), key=lambda w: (-w["age"], -w["count"], w["start"]))
    return {"words": latest[:top], "content_words": total, "not_in_norms": dict(missing.most_common())}


def render(result: dict) -> str:
    lines = []
    if result["words"]:
        width = max(4, *(len(w["word"]) for w in result["words"]))
        lines.append(f"  age  times  {'word':<{width}}    line  where")
        for w in result["words"]:
            mark = "*" if w["in_fixed_expression"] else " "
            lines.append(f"{w['age']:5.1f}  {w['count']:5}  {w['word']:<{width}} {mark}  {w['line']:4}  {w['context']}")
        if any(w["in_fixed_expression"] for w in result["words"]):
            lines.append("* part of a fixed expression, such as \"sin embargo\": the age is that of the word alone")
    missing = result["not_in_norms"]
    if missing:
        n, names = sum(missing.values()), list(missing)
        more = f" and {len(names) - SHOWN} more" if len(names) > SHOWN else ""
        lines.append(f"{n} of {result['content_words']} content words are not in the norms, so they may be hard or easy: "
                     f"{', '.join(names[:SHOWN])}{more}")
    return "\n".join(lines)
