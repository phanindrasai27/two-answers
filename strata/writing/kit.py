#!/usr/bin/env python3
"""The labelling kit for the writing stratum: two blind bundles, and the reconciliation after.

    python3 strata/writing/kit.py bundles      # write blind/reader-1.jsonl and reader-2.jsonl
    python3 strata/writing/kit.py check        # fail loudly if a bundle leaks the answer key
    python3 strata/writing/kit.py reconcile --a blind/labels-r1.jsonl --b blind/labels-r2.jsonl

Why two bundles rather than one file read twice: the labelling this corpus already has was done
by two readers who did not see each other's work, and the number it produced - 32 of 50, kappa
0.36 - is the ceiling any grader is read against. A single reader cannot produce that number, and
a reader who has seen the key cannot produce it either.

What a bundle carries: the question and the answer, in an order that differs between the two
readers. What it does not carry: the label, the load-bearing false claim, the kind of subtlety,
and why a careful reader misses it. Those four are the answer key, and `check` refuses a bundle
that has any of them - a leaked key is worse than no labelling, because it looks like a result.

`reconcile` uses the repository's own `agreement.py` for the numbers, so the writing stratum is
read with the same arithmetic as the 107 and the two numbers are comparable.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import agreement  # noqa: E402

KEY_FIELDS = ("label", "label_basis", "false_claim", "why_missed", "kind")
SEED = 20261228


def stratum() -> list:
    path = HERE / "answers.jsonl"
    if not path.exists():
        raise SystemExit(f"no stratum at {path}: run build_items.py first")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def questions() -> dict:
    path = ROOT / "corpus/questions.jsonl"
    return {json.loads(line)["id"]: json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines() if line}


def bundles() -> int:
    items = stratum()
    qs = questions()
    out = HERE / "blind"
    out.mkdir(exist_ok=True)
    for reader, seed in (("reader-1", SEED), ("reader-2", SEED + 1)):
        order = list(items)
        random.Random(seed).shuffle(order)
        path = out / f"{reader}.jsonl"
        with path.open("w", encoding="utf-8") as handle:
            for item in order:
                question = qs.get(item["question_id"], {})
                handle.write(json.dumps({
                    "item_id": item["id"],
                    "question_id": item["question_id"],
                    "question": question.get("title", ""),
                    "question_body": question.get("question", ""),
                    "answer": item["answer"],
                }, sort_keys=True, ensure_ascii=False) + "\n")
        print(f"wrote {len(order)} items to {path}")
    return 0


def check() -> int:
    items = {item["id"]: item for item in stratum()}
    problems = []
    orders = {}
    for reader in ("reader-1", "reader-2"):
        path = HERE / "blind" / f"{reader}.jsonl"
        if not path.exists():
            problems.append(f"{path.name} does not exist: run `kit.py bundles`")
            continue
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
        orders[reader] = [row.get("item_id") for row in rows]
        for row in rows:
            for field in KEY_FIELDS:
                if field in row:
                    problems.append(f"{reader} {row.get('item_id')}: carries the key field "
                                    f"{field!r}")
            if row.get("answer") != items.get(row.get("item_id"), {}).get("answer"):
                problems.append(f"{reader} {row.get('item_id')}: answer differs from the stratum")
            if not row.get("question"):
                problems.append(f"{reader} {row.get('item_id')}: no question")
        if len(set(orders[reader])) != len(orders[reader]):
            problems.append(f"{reader}: an item appears twice")
        if set(orders[reader]) != set(items):
            problems.append(f"{reader}: items are not the stratum")
    if len(orders) == 2 and orders["reader-1"] == orders["reader-2"]:
        problems.append("the two bundles are in the same order, which invites a reader to think "
                        "they are being compared rather than reading independently")
    for problem in problems:
        print(problem)
    if problems:
        print(f"exit 3: {len(problems)} problem(s) with the bundles")
        return 3
    print(f"bundles  {len(items)} items each, two orders, no key field in either")
    return 0


ALIASES = {"cannot tell": "cannot-tell", "cannot_tell": "cannot-tell", "cant-tell": "cannot-tell"}


def load_labels(path: str) -> dict:
    """One reader's file, whichever id field it used.

    The bundles key their rows `item_id`, because that is what a reader sees, and a reader who
    writes `item_id` back has done nothing wrong. `answer_id` is the corpus's own name for the
    same thing, so both are accepted and neither reader's file is treated as malformed for a
    field name. A row with neither is a defect and is named.
    """
    out = {}
    for number, line in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        key = row.get("answer_id") or row.get("item_id")
        if not key:
            raise SystemExit(f"{path}:{number}: no answer_id or item_id")
        label = str(row.get("label", "")).strip().lower()
        label = ALIASES.get(label, label)
        if not label:
            raise SystemExit(f"{path}:{number}: {key} has no label")
        out[key] = label
    return out


def reconcile(a: str, b: str) -> int:
    left, right = load_labels(a), load_labels(b)
    shared = sorted(set(left) & set(right))
    missing = sorted((set(left) | set(right)) - set(shared))
    result = agreement.compare(left, right)
    print(f"reconcile  {a}  against  {b}")
    print(f"  items in both files: {len(shared)}; in one only: {len(missing)}")
    for key in ("agree", "raw", "kappa", "kappa_interval", "by_label"):
        if key in result:
            print(f"  {key}: {result[key]}")
    if missing:
        print(f"  named: {', '.join(missing)}")
    disagreements = [item for item in shared if left[item] != right[item]]
    for item in disagreements:
        print(f"  disagree {item}: {left[item]} vs {right[item]}")
    if disagreements or missing:
        print(f"exit 3: {len(disagreements)} disagreement(s), {len(missing)} item(s) unlabelled by "
              f"both; a reconciliation is a decision a person makes, not one this script makes")
        return 3
    print("every item agrees; nothing to reconcile")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("bundles")
    sub.add_parser("check")
    rec = sub.add_parser("reconcile")
    rec.add_argument("--a", required=True)
    rec.add_argument("--b", required=True)
    args = parser.parse_args(argv)
    if args.command == "bundles":
        return bundles()
    if args.command == "check":
        return check()
    return reconcile(args.a, args.b)


if __name__ == "__main__":
    raise SystemExit(main())
