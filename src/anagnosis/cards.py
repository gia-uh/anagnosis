"""Feature cards: where a scored feature comes from, what backs it, and what it adds to its scale.

The words are in cards.toml, written by hand. The numbers are in card_values.json, written by the experiment that
measured them, so a card never carries a number typed by a person.
"""
from __future__ import annotations

import json
import textwrap
import tomllib
from functools import cache
from pathlib import Path

from .features import Feature

HERE = Path(__file__).parent
WIDTH = 100


@cache
def texts() -> dict:
    return tomllib.loads((HERE / "cards.toml").read_text(encoding="utf-8"))


@cache
def values() -> dict:
    return json.loads((HERE / "card_values.json").read_text(encoding="utf-8"))


def _wrap(text: str, first: str = "", rest: str | None = None) -> str:
    return textwrap.fill(text, WIDTH, initial_indent=first, subsequent_indent=first if rest is None else rest)


def _interval(cell: dict, digits: int) -> str:
    # adding 0.0 turns a rounded -0.0 into 0.0
    v, lo, hi = (f"{round(x, digits) + 0.0:.{digits}f}" for x in (cell["value"], *cell["ci95"]))
    return f"{v} [{lo}, {hi}]"


def _numbers(name: str) -> list[str]:
    v = values()["features"][name]
    weights = ", ".join(f"{lang} {w:.2f}" for lang, w in v["weight"].items())
    lines = [f"Scale: {v['scale']}. Weight per standard deviation: {weights}."]
    if not any(v["weight"].values()):
        lines.append(_wrap("A weight of 0 means that the fit found nothing in it that the other features of the scale do "
                           "not already give. It may still rank the texts alone, as shown below."))
    lines += ["", f"{'Spearman with level':<22}{'alone [95%]':<22}{'at equal text length':<22}{'at equal sentence length'}"]
    for corpus, c in v["corpora"].items():
        lines.append(f"  {corpus:<20}{_interval(c['alone'], 2):<22}{_interval(c['alone_at_equal_length'], 2):<22}"
                     f"{_interval(c['alone_at_equal_sentence_length'], 2)}")
    lines.append(_wrap("At equal text length: with the number of words held constant. At equal sentence length: with the words "
                       "per sentence held constant. What a column loses against the value alone goes with that length, as "
                       "most of it does with text length in es-storyweaver."))
    lines += ["", "Change in the scale without it [95%]"]
    lines += [f"  {corpus:<20}{_interval(c['scale_change_without_it'], 3)}" for corpus, c in v["corpora"].items()]
    lines += ["", "Median by level, easiest first"]
    for corpus, c in v["corpora"].items():
        medians = [f"{level}: {m:.2f}" for level, m in c["median_by_level"].items()]
        for i in range(0, len(medians), 5):
            lines.append(f"  {corpus if i == 0 else '':<20}{'  '.join(medians[i:i + 5])}")
    return lines + ["", f"Numbers from {values()['experiment']}"]


def render(f: Feature) -> str:
    """The card of a feature as plain text. A feature outside the scales has only its registry entry."""
    out = [f.name, _wrap(f.doc), "",
           f"Family: {f.family}. Languages: {', '.join(sorted(f.languages))}. Levels: {', '.join(f.levels)}.",
           f"Source: {f.source.replace(';', ', ')}"]
    card = texts().get(f.name)
    if card is None:
        return "\n".join([*out, "", "Measured, not scored: it is in neither scale, so it has no card."])
    out += [_wrap(card["origin"], "  "), "", "Evidence that it tracks reading difficulty"]
    out += [_wrap(f"{e['language']}. {e['finding']} ({e['key']}, p. {e['page']})", "  - ", "    ") for e in card["evidence"]]
    return "\n".join([*out, "", _wrap(f"What is missing: {card['missing']}"), "", *_numbers(f.name)])
