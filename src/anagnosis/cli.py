"""Command line: anagnosis fetch-norms | features | measure | words."""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys

from . import cards, late_words, norms
from .doc import segment
from .extractors import ALL
from .features import LEVELS, table


def _quartiles(values: list[float]) -> tuple[float, float, float]:
    if len(values) == 1:
        return values[0], values[0], values[0]
    q1, q2, q3 = statistics.quantiles(values, n=4, method="inclusive")
    return q1, q2, q3


def summary(rows: list[dict]) -> dict[str, dict[str, float]]:
    """Median and quartiles of every numeric feature across rows."""
    out = {}
    for k in rows[0]:
        if k in ("file", "level", "index", "start", "end", "text"):
            continue
        vals = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
        if vals:
            q1, med, q3 = _quartiles(vals)
            out[k] = {"median": med, "q1": q1, "q3": q3, "n": len(vals)}
    return out


def measure(paths, lang, level, exclude) -> list[dict]:
    rows = []
    for path in paths:
        source = open(path, encoding="utf-8").read()
        for r in table(segment(source, lang, exclude), ALL, level):
            row = {"file": path, **r}
            if level != "document":
                row["text"] = " ".join(source[r["start"]:r["end"]].split())
            rows.append(row)
    return rows


def _count(text: str) -> int:
    n = int(text)
    if n < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return n


def _fmt(v) -> str:
    return "" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v)


def _print_table(rows, summ, out):
    keys = [k for k in rows[0] if k not in ("level", "start", "end", "text")]
    out.write("\t".join(keys) + "\n")
    for r in rows:
        out.write("\t".join(_fmt(r.get(k)) for k in keys) + "\n")
    if summ and len(rows) > 1:
        for stat in ("median", "q1", "q3"):
            out.write("\t".join([stat] + [_fmt(summ.get(k, {}).get(stat)) for k in keys[1:]]) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="anagnosis", description="Multi-dimensional reading complexity.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch-norms", help="download the age-of-acquisition norms into the cache")
    fe = sub.add_parser("features", help="list every feature with its family, languages, levels, source and "
                                         "definition; with a name, print that feature's card")
    fe.add_argument("name", nargs="?", help="a feature, for its evidence, its values on the corpora and its weight")
    m = sub.add_parser("measure", help="features per sentence, paragraph or document")
    m.add_argument("files", nargs="+")
    m.add_argument("--lang", required=True, choices=["es", "en"])
    m.add_argument("--level", default="document", choices=LEVELS)
    m.add_argument("--exclude-heading", action="append", default=[], metavar="REGEX",
                   help="drop the section under any heading matching REGEX (repeatable)")
    m.add_argument("--format", default="table", choices=["table", "jsonl", "csv"])
    m.add_argument("--summary", action="store_true", help="print only the median and quartiles across units, as JSON")
    w = sub.add_parser("words", help="the words of each file that are learned latest, with their age and place")
    w.add_argument("files", nargs="+")
    w.add_argument("--lang", required=True, choices=["es", "en"])
    w.add_argument("--top", type=_count, default=10, metavar="N", help="words per file (default 10)")
    w.add_argument("--exclude-heading", action="append", default=[], metavar="REGEX",
                   help="drop the section under any heading matching REGEX (repeatable)")
    w.add_argument("--format", default="table", choices=["table", "jsonl"])
    a = ap.parse_args(argv)

    if a.cmd == "fetch-norms":
        for lang, n in norms.fetch().items():
            print(f"aoa-{lang}.tsv: {n} words in {norms.cache_dir()}")
        return 0

    if a.cmd == "features" and a.name:
        registry = {f.name: f for e in ALL for f in e.features}
        if a.name not in registry:
            print(f"anagnosis: no feature called {a.name}; `anagnosis features` lists them", file=sys.stderr)
            return 2
        print(cards.render(registry[a.name]))
        return 0

    if a.cmd == "features":
        for e in ALL:
            for f in e.features:
                print(f"{f.name}\t{f.family}\t{','.join(sorted(f.languages))}\t{','.join(f.levels)}\t{f.source}\t{f.doc}")
        return 0

    if a.cmd == "words":
        try:
            found = [(path, late_words.late_words(segment(open(path, encoding="utf-8").read(), a.lang, a.exclude_heading), a.top))
                     for path in a.files]
        except FileNotFoundError as e:
            print(f"anagnosis: {e}", file=sys.stderr)
            return 2
        if not any(r["content_words"] for _, r in found):
            print("anagnosis: no content words found", file=sys.stderr)
            return 1
        if a.format == "jsonl":
            for path, r in found:
                print(json.dumps({"file": path, **r}, ensure_ascii=False))
        else:
            print("\n\n".join(f"{path}\n{late_words.render(r)}" for path, r in found))
        return 0

    try:
        rows = measure(a.files, a.lang, a.level, a.exclude_heading)
    except FileNotFoundError as e:
        print(f"anagnosis: {e}", file=sys.stderr)
        return 2
    if not rows:
        print("anagnosis: no prose found", file=sys.stderr)
        return 1
    summ = summary(rows)
    if a.summary:
        json.dump(summ, sys.stdout, ensure_ascii=False, indent=2)
        print()
    elif a.format == "jsonl":
        for r in rows:
            print(json.dumps(r, ensure_ascii=False))
    elif a.format == "csv":
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    else:
        _print_table(rows, summ, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
