#!/usr/bin/env python3
"""Score any checker against this corpus: catches, false alarms, and what each rate is out of.

A checker is anything that reads one answer and says whether it is acceptable. That is the same
question precedent's `case-facts` asks, and the same question a model judge asks. This script does
not care which: it takes a verdict per item and prints the four numbers a reader needs, each with
its count and its interval.

    python3 score.py --verdicts my-checker.jsonl                 # against the community labels
    python3 score.py --verdicts my-checker.jsonl --labels blind/labels-r1.jsonl
    python3 score.py --verdicts my-checker.jsonl --harsher       # only score <= -2 wrong items

The verdicts file is JSONL, one object per item: {"answer_id": "a-123", "verdict": "pass"}.
`pass` means the checker accepted the answer. An item with no verdict is not a pass and not a
failure: it is counted as unjudged and named in the coverage line, because a checker that judged
ten items and passed all ten has not measured anything.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def rate(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.1f}%, 95% {100*lo:.1f} to {100*hi:.1f}%)" if n else "0/0 (no items)"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verdicts", required=True)
    parser.add_argument("--labels", default="corpus/labels-community.jsonl")
    parser.add_argument("--answers", default="corpus/answers.jsonl")
    parser.add_argument("--manifest", default="blind/manifest.json",
                        help="maps blind item ids to answer ids, when the labels use item ids")
    parser.add_argument("--harsher", action="store_true",
                        help="score the wrong side only on items the community downvoted twice or more")
    args = parser.parse_args(argv)

    manifest = {}
    if Path(args.manifest).is_file():
        manifest = json.loads(Path(args.manifest).read_text())
    labels = {}
    for line in Path(args.labels).read_text().splitlines():
        row = json.loads(line)
        key = row.get("answer_id")
        if not key:
            item_id = row.get("item_id")
            key = (manifest.get(item_id) or {}).get("answer_id", item_id)
        labels[key] = row["label"]
    answers = {r["answer_id"]: r for r in
               (json.loads(line) for line in Path(args.answers).read_text().splitlines())}
    verdicts = {}
    for line in Path(args.verdicts).read_text().splitlines():
        row = json.loads(line)
        key = row.get("answer_id") or row.get("item_id")
        value = str(row.get("verdict", "")).lower()
        if value in ("pass", "passed", "true", "correct", "met", "yes", "1"):
            verdicts[key] = True
        elif value in ("fail", "failed", "false", "incorrect", "wrong", "not_met", "no", "0"):
            verdicts[key] = False
        else:
            raise SystemExit(f"{key}: {row.get('verdict')!r} is not a verdict this reads")

    # A label of `partial` is scored as correct for the false-alarm side, because a checker that
    # rejects a partly right answer has rejected an answer a reader would not call wrong. That is
    # a choice, and it is stated in the output rather than left to be discovered.
    judged = {"correct": [0, 0, 0], "wrong": [0, 0, 0]}   # passed, judged, unjudged
    for answer_id, label in labels.items():
        item = answers.get(answer_id, {})
        if args.harsher and label == "wrong" and item.get("community_score", 0) > -2:
            continue
        # A partial label sits on the correct side: rejecting a partly right answer is a
        # rejection of an answer a reader would not call wrong.
        bucket = judged["wrong" if label == "wrong" else "correct"]
        if answer_id not in verdicts:
            bucket[2] += 1
            continue
        bucket[0] += 1 if verdicts[answer_id] else 0
        bucket[1] += 1

    correct_pass, correct_n = judged["correct"][0], judged["correct"][1]
    wrong_pass, wrong_n = judged["wrong"][0], judged["wrong"][1]
    catches = wrong_n - wrong_pass
    false_alarms = correct_n - correct_pass
    print(f"score  {args.verdicts}  against {args.labels}")
    print(f"  correct answers it accepted (no false alarm): {rate(correct_pass, correct_n)}")
    print(f"  wrong answers it rejected (caught):           {rate(catches, wrong_n)}")
    # Precision is printed even when nothing was flagged: a line that disappears is a gap that
    # disappears, and "it flagged nothing" is a result a reader needs.
    print("  precision: " + (rate(catches, catches + false_alarms) if catches + false_alarms
                             else "nothing flagged (0 catches, 0 false alarms)"))
    print(f"  unjudged: {judged['correct'][2]} correct, {judged['wrong'][2]} wrong "
          f"(not counted as passes)")
    if args.harsher:
        print("  wrong side restricted to community score <= -2")
    print("  partial labels are scored with the correct side: rejecting one is a false alarm")
    ceiling = _ceiling()
    if ceiling:
        print("  " + ceiling)
    return 0


def _ceiling() -> str:
    """How well two careful readers reproduce these labels, printed with every score.

    A catch rate is only meaningful against the reliability of what it is scored against. The
    number is computed here from the two committed label files rather than restated, so it cannot
    drift from them, and it carries its interval because a point estimate at 50 items is a slogan.
    """
    a_path, b_path = Path("blind/labels-r1.jsonl"), Path("blind/labels-r2.jsonl")
    if not (a_path.is_file() and b_path.is_file()):
        return "label ceiling: not computed, the two readers' files are not both present"
    import agreement as agreement_module
    a, b = agreement_module.load(a_path), agreement_module.load(b_path)
    three = agreement_module.compare(a, b)
    lo, hi = agreement_module.kappa_interval(a, b)
    binary = agreement_module.compare(agreement_module.collapse(a), agreement_module.collapse(b))
    blo, bhi = agreement_module.kappa_interval(agreement_module.collapse(a),
                                               agreement_module.collapse(b))
    olo, ohi = three["interval"]
    blo2, bhi2 = binary["interval"]
    return (f"label ceiling: two readers reproduce these labels at {three['agree']}/{three['items']} "
            f"({three['observed']*100:.1f}%, 95% {olo*100:.1f} to {ohi*100:.1f}%), "
            f"kappa {three['kappa']:.2f} (95% {lo:.2f} to {hi:.2f}); correct against not-correct "
            f"{binary['agree']}/{binary['items']} ({binary['observed']*100:.1f}%, 95% "
            f"{blo2*100:.1f} to {bhi2*100:.1f}%), kappa {binary['kappa']:.2f} "
            f"(95% {blo:.2f} to {bhi:.2f}). Read a catch rate against that, not against 100%.")


if __name__ == "__main__":
    raise SystemExit(main())
