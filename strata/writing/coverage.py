#!/usr/bin/env python3
"""What each provider did on the 107 downvoted answers, with every rate out of its own denominator.

    python3 strata/writing/coverage.py /tmp/grader-107-groq.jsonl /tmp/grader-107-freeai.jsonl

The pass line's second clause is a rate, and a rate without its denominator is a number with no
meaning. Three denominators are printed for each provider, because the corpus supports three
readings of "the answers a reader calls correct" and the clause has to be judged on all of them:

  both     the answers both readers call correct - 38, the pass line's denominator, the set where
           the labels agree, so a false alarm here is against the strongest evidence there is
  record   the answers my pass of record calls correct - 70, the lenient reading
  union    the answers either reader calls correct - 77, the outer bound

and the wrong side each of those implies, because a rejection is only worth something if it is
bought with a catch: 69, 37 and 30 items respectively.

A verdict row is `fail` (rejected) or `pass` (accepted). A row with an `error` and no verdict is
not a pass and not a failure: it is unjudged, and it is printed as such, because a provider that
answered 60 items and rejected 40 has not measured 107.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def rate(k: int, n: int) -> str:
    if not n:
        return "0/0 (no items judged)"
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.1f}%, 95% {100 * lo:.1f}-{100 * hi:.1f}%)"


def labels():
    """The two readers, on the same answer ids. The second file is keyed by item id."""
    a = {}
    item_to_answer = {}
    for line in (ROOT / "data/labels-wrongside-5.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        a[row["answer_id"]] = row["verdict"]
        item_to_answer[row["item_id"]] = row["answer_id"]
    b = {}
    for line in (ROOT / "blind/labels-r2-wrongside.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        b[item_to_answer[row["item_id"]]] = row["verdict"]
    if len(a) != 107 or len(b) != 107:
        raise SystemExit(f"label files are {len(a)} and {len(b)} items, not 107")
    return a, b


def record(path):
    """Verdicts by answer id, plus the error rows, so a provider's refusals are visible."""
    verdicts, errors, header = {}, {}, None
    for line in pathlib.Path(path).read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("record") == "run":
            header = row
        elif row.get("verdict") in ("pass", "fail"):
            verdicts[row["answer_id"]] = row["verdict"]
        elif row.get("error"):
            errors[row["answer_id"]] = row["error"]
    return verdicts, errors, header


def main(argv=None) -> int:
    paths = sys.argv[1:] if argv is None else argv
    if not paths:
        print(__doc__)
        return 2
    a, b = labels()
    both = {k for k in a if a[k] == "correct" and b[k] == "correct"}
    record_correct = {k for k in a if a[k] == "correct"}
    union = {k for k in a if a[k] == "correct" or b[k] == "correct"}
    allids = set(a)
    groups = [
        ("both readers correct", both, "false alarm"),
        ("pass of record correct", record_correct, "false alarm"),
        ("either reader correct", union, "false alarm"),
        ("wrong side: not both", allids - both, "caught"),
        ("wrong side: not pass of record", allids - record_correct, "caught"),
        ("wrong side: neither reader", allids - union, "caught"),
    ]
    print(f"sets: both {len(both)}, pass of record {len(record_correct)}, union {len(union)}; "
          f"wrong side {len(allids - both)} / {len(allids - record_correct)} / "
          f"{len(allids - union)}")
    for path in paths:
        verdicts, errors, header = record(path)
        provider = (header or {}).get("provider", "?")
        model = (header or {}).get("model", "?")
        print(f"\n## {provider} / {model}   ({path})")
        print(f"verdicts {len(verdicts)} of 107; error rows {len(errors)}; "
              f"unjudged {107 - len(verdicts)}")
        if errors:
            print("  errors: " + ", ".join(f"{k}={v[:60]}" for k, v in list(errors.items())[:5]))
        for name, ids, kind in groups:
            judged = [i for i in ids if i in verdicts]
            if kind == "false alarm":
                hits = sum(1 for i in judged if verdicts[i] == "fail")
                print(f"  false alarms on {name}: {rate(hits, len(judged))} "
                      f"of {len(ids)} in the set")
            else:
                hits = sum(1 for i in judged if verdicts[i] == "fail")
                print(f"  caught on {name}: {rate(hits, len(judged))} of {len(ids)} in the set")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
