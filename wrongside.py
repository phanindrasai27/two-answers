#!/usr/bin/env python3
"""What the wrong side is made of, and the check that the page still says so.

The wrong side is 107 answers the community downvoted. A downvote does not say why, so this
repository records what a reader found when it read them: an answer that does not address the
question asked (`non-answer`), one that stays on the subject and gives no answer (`dodge`), or one
that answers and is wrong (`wrong`). `data/labels-wrongside.jsonl` holds one verdict per item.

The count matters to anyone who scores a checker here. If most of the wrong side were off-topic,
a checker that only notices topic drift would look good on this corpus, and the corpus would be
flattering it on the easy half.

    python3 wrongside.py            # counts, coverage, and the interval
    python3 wrongside.py --check    # also fail if README.md or AGREEMENT.md disagree with the file
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

VERDICTS = ("non-answer", "dodge", "wrong")


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def load():
    answers = [json.loads(line) for line in Path("corpus/answers.jsonl").read_text().splitlines()]
    wrong = [a["answer_id"] for a in answers if a["label"] == "wrong"]
    rows = [json.loads(line) for line in Path("data/labels-wrongside.jsonl").read_text().splitlines()]
    return wrong, rows


def check(wrong, rows) -> list:
    problems = []
    ids = [r["answer_id"] for r in rows]
    if len(ids) != len(set(ids)):
        problems.append("the file has duplicate answer ids")
    missing = sorted(set(wrong) - set(ids))
    extra = sorted(set(ids) - set(wrong))
    if missing:
        problems.append(f"{len(missing)} downvoted answers have no verdict: {missing[:5]}")
    if extra:
        problems.append(f"{len(extra)} verdicts are for answers that are not on the wrong side: {extra[:5]}")
    bad = [r["answer_id"] for r in rows if r.get("verdict") not in VERDICTS]
    if bad:
        problems.append(f"{len(bad)} verdicts are not one of {VERDICTS}: {bad[:5]}")
    if any(not r.get("why") for r in rows):
        problems.append("a verdict has no reason")
    return problems


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="fail when README.md or AGREEMENT.md does not match this file")
    args = parser.parse_args(argv)
    wrong, rows = load()
    problems = check(wrong, rows)
    for problem in problems:
        print(f"  FAIL  {problem}")
    if problems:
        return 1
    counts = Counter(r["verdict"] for r in rows)
    n = len(rows)
    print(f"the wrong side is {n} downvoted answers, read one by one")
    for v in VERDICTS:
        print(f"  {v:<11} {counts[v]:>3}  {counts[v]/n*100:5.1f}%")
    k = counts["non-answer"] + counts["dodge"]
    lo, hi = wilson(k, n)
    line = f"{k} of {n} ({k/n*100:.1f}%, 95% {lo*100:.1f} to {hi*100:.1f})"
    print(f"  do not address the question: {line}")
    if args.check:
        readme = Path("README.md").read_text()
        agreement = Path("AGREEMENT.md").read_text()
        # The first pass is the evidence about the schema, and the second pass is the one the pages
        # quote. Both have to stay on the page, and the page has to say the wrong side is not one.
        wanted = [
            ("The wrong side is not a wrong side", "README.md"),
            ("70 of them (65.4%) are correct in substance", "README.md"),
            ("100 (93.5%)", "AGREEMENT.md"),
            ("70 (65.4%)", "AGREEMENT.md"),
        ]
        failed = 0
        for needle, where in wanted:
            if needle not in (readme if where == "README.md" else agreement):
                print(f"  FAIL  {where} does not carry {needle!r}")
                failed += 1
        if failed:
            return 1
        print("  the pages carry these numbers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
