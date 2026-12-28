#!/usr/bin/env python3
"""Agreement between two sets of labels, and the corpus's own limit on any score.

Two readers label the same items without seeing each other's file. This prints how often they
agree, raw and by chance (Cohen's kappa), with the counts every rate is out of. It also prints a
reader against the community's own signal, which is a different and weaker comparison: the votes
selected the items, so agreement with them is not evidence that a label is right.

    python3 agreement.py --a blind/labels-r1.jsonl --b blind/labels-r2.jsonl
    python3 agreement.py --a blind/labels-r1.jsonl --b corpus/labels-community.jsonl --against-community
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path

LABELS = ("correct", "partial", "wrong", "cannot-tell")
# cannot-tell is a legitimate label: a reader who cannot judge an item must be able to say so,
# and the count of them belongs next to any agreement number. A schema without it forces a guess.


def load(path) -> dict:
    """item_id (or answer_id) to label. `verdict` is accepted for the wrong-side files."""
    out = {}
    for row in (json.loads(line) for line in Path(path).read_text().splitlines()):
        key = row["item_id"] if "item_id" in row else row["answer_id"]
        out[key] = row["label"] if "label" in row else row["verdict"]
    return out


def wilson(k: int, n: int, z: float = 1.96):
    """The interval a count can support, so a rate is never printed without one."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def collapse(labels: dict) -> dict:
    """correct against not-correct. The binary reading a grader is actually scored at."""
    return {i: ("correct" if v == "correct" else "not-correct") for i, v in labels.items()}


def kappa_of(a: dict, b: dict, ids) -> float:
    ca, cb = Counter(a[i] for i in ids), Counter(b[i] for i in ids)
    n = len(ids)
    labels = set(ca) | set(cb)
    expected = sum(ca[k] * cb[k] for k in labels) / (n * n)
    observed = sum(1 for i in ids if a[i] == b[i]) / n
    return (observed - expected) / (1 - expected) if expected < 1 else float("nan")


def kappa_interval(a: dict, b: dict, resamples: int = 4000, seed: int = 20261228):
    """A bootstrap interval for kappa, because a point estimate at n=50 is a slogan.

    Items are the sampling unit: resample the shared items with replacement, recompute kappa on
    each draw, and take the 2.5th and 97.5th percentiles. Fixed seed, so the number is reproducible.
    """
    shared = sorted(set(a) & set(b))
    rng = random.Random(seed)
    draws = []
    for _ in range(resamples):
        ids = [rng.choice(shared) for _ in shared]
        k = kappa_of(a, b, ids)
        if k == k:  # skip the degenerate draws where chance agreement is 1
            draws.append(k)
    draws.sort()
    if not draws:
        return (float("nan"), float("nan"))
    lo = draws[int(0.025 * (len(draws) - 1))]
    hi = draws[int(0.975 * (len(draws) - 1))]
    return (lo, hi)


def compare(a: dict, b: dict) -> dict:
    shared = sorted(set(a) & set(b))
    if not shared:
        raise SystemExit("the two files share no item ids, so there is nothing to compare")
    agree = sum(1 for i in shared if a[i] == b[i])
    # Cohen's kappa over the labels actually used, on the shared items.
    seen = {a[i] for i in shared} | {b[i] for i in shared}
    labels = [k for k in LABELS if k in seen] + sorted(seen - set(LABELS))
    ca, cb = Counter(a[i] for i in shared), Counter(b[i] for i in shared)
    n = len(shared)
    expected = sum(ca[k] * cb[k] for k in labels) / (n * n)
    observed = agree / n
    kappa = (observed - expected) / (1 - expected) if expected < 1 else 0.0
    confusion = {x: {y: 0 for y in labels} for x in labels}
    for i in shared:
        confusion[a[i]][b[i]] += 1
    return {"items": n, "agree": agree, "observed": observed, "expected": expected,
            "kappa": kappa, "interval": wilson(agree, n), "confusion": confusion,
            "labels": labels, "by_category": by_category(a, b, shared, labels)}


def by_category(a: dict, b: dict, shared, labels) -> list:
    """Agreement restricted to the items where either reader used each label.

    An overall kappa can hide perfect agreement on the easy items and none on the hard ones, so
    the number that matters for a grader is the one on the label doing the work. "Either reader"
    rather than "both", because the items they split are exactly the interesting ones.
    """
    out = []
    for label in labels:
        subset = [i for i in shared if a[i] == label or b[i] == label]
        agree = sum(1 for i in subset if a[i] == b[i])
        out.append({"label": label, "items": len(subset), "agree": agree,
                    "only_a": sum(1 for i in subset if a[i] == label and b[i] != label),
                    "only_b": sum(1 for i in subset if b[i] == label and a[i] != label),
                    "interval": wilson(agree, len(subset))})
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a", required=True)
    parser.add_argument("--b", required=True)
    parser.add_argument("--against-community", action="store_true",
                        help="say plainly that B is the selector, not a second reader")
    parser.add_argument("--binary", action="store_true",
                        help="collapse to correct against not-correct and report that agreement too")
    args = parser.parse_args(argv)
    result = compare(load(args.a), load(args.b))
    lo, hi = result["interval"]
    kind = ("reader against the community's own signal (a selector, not a second reader)"
            if args.against_community else "two readers")
    print(f"agreement  {kind}")
    print(f"  {result['agree']} of {result['items']} items agree "
          f"({result['observed']*100:.1f}%, 95% {lo*100:.1f} to {hi*100:.1f}%)")
    klo, khi = kappa_interval(load(args.a), load(args.b))
    print(f"  expected by chance {result['expected']*100:.1f}%, "
          f"kappa {result['kappa']:.2f} (95% {klo:.2f} to {khi:.2f})")
    print("  confusion (rows A, columns B):")
    for x in result["labels"]:
        print(f"    {x:<11} " + "  ".join(f"{y}={result['confusion'][x][y]}" for y in result["labels"]))
    print("  agreement by category (items where either reader used the label):")
    for row in result["by_category"]:
        lo2, hi2 = row["interval"]
        print(f"    {row['label']:<11} {row['agree']} of {row['items']} agree "
              f"({row['observed'] if 'observed' in row else round(row['agree']/row['items']*100, 1)}"
              f"{'%' if 'observed' not in row else ''}, 95% {lo2*100:.1f} to {hi2*100:.1f}%)"
              f"  only A: {row['only_a']}  only B: {row['only_b']}")
    if not any(v == "cannot-tell" for v in list(load(args.a).values()) + list(load(args.b).values())):
        print("  cannot-tell: 0 used by either reader (the label is allowed; nobody needed it)")
    if args.binary:
        x, y = collapse(load(args.a)), collapse(load(args.b))
        binary = compare(x, y)
        blo, bhi = binary["interval"]
        bklo, bkhi = kappa_interval(x, y)
        print("  collapsed to correct against not-correct (partial and wrong both not-correct):")
        print(f"    {binary['agree']} of {binary['items']} agree ({binary['observed']*100:.1f}%, "
              f"95% {blo*100:.1f} to {bhi*100:.1f}%), chance {binary['expected']*100:.1f}%, "
              f"kappa {binary['kappa']:.2f} (95% {bklo:.2f} to {bkhi:.2f})")
        if not (bkhi < klo or khi < bklo):
            print(f"    the two kappa intervals overlap, so the collapse is not distinguishably "
                  f"different from the five-way reading at {result['items']} items: the labels are "
                  f"usable and their reliability is itself uncertain at this n.")
    if result["kappa"] < 0.4:
        print("  kappa below 0.4: the labels disagree enough that a score built on them is "
              "mostly the labeller, and the corpus should say so rather than publish a rate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
