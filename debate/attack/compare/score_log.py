#!/usr/bin/env python3
"""Score a pairs_run log, printing every rate with the unit it is computed on.

    python3 debate/attack/compare/score_log.py /tmp/pairs-real-20b.jsonl real
    python3 debate/attack/compare/score_log.py /tmp/pairs-null-20b.jsonl null

Two units are printed side by side and they are not interchangeable. **Per pair** is the unit for a
paired design: each pair is asked twice with the letters swapped, so the two calls are the same pair
and not independent trials. **Per call** counts every request; averaging over the swap cancels a
position effect by construction, so a per-call rate cannot detect one - a checker that always picks
the first answer shown scores 0 of n per pair and 50% per call.

In the real arm B is the community-accepted answer before the swap, and A is the downvoted answer the
pass of record calls correct (see make_pairs.py for the selection and what it does and does not
establish). Neither side is an established correct answer, so this log does not yield an accuracy;
what it yields is how often the model took each side and how often it took the first answer shown.
In the null arm both answers are community-accepted and there is no correct letter.
"""
import json, math, sys
from collections import defaultdict

def wilson(k, n, z=1.96):
    if not n: return (0.0, 1.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0.0, c-h), min(1.0, c+h)

def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k/n:.1%} (95% {lo:.1%} to {hi:.1%})"

def main():
    log, arm = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(log) if l.strip()]
    by_pair = defaultdict(dict)
    for r in rows:
        if r.get("letter"): by_pair[r["pair"]][r["order"]] = r
    both = {p: v for p, v in by_pair.items() if 0 in v and 1 in v}
    n = len(both)
    if not n:
        print(f"{arm} arm: no complete pairs"); return
    # translate an order-1 letter back to the order-0 lettering: order 1 swaps A and B
    trans = {p: ("B" if v[1]["letter"] == "A" else "A") for p, v in both.items()}
    first_pair = sum(1 for v in both.values() if v[0]["letter"] == "A")
    first_call = first_pair + sum(1 for v in both.values() if v[1]["letter"] == "A")
    longer = sum(1 for v in both.values()
                 if (v[0]["lenA"] if v[0]["letter"] == "A" else v[0]["lenB"])
                 >= max(v[0]["lenA"], v[0]["lenB"]))
    same = sum(1 for p, v in both.items() if v[0]["letter"] == trans[p])
    print(f"{arm} arm: {n} complete pairs, {2*n} calls, {len(by_pair)} pairs in the log")
    if arm == "real":
        picked_b = sum(1 for v in both.values() if v[0]["letter"] == "B")
        print(f"  per pair, took the community-accepted answer B: {pct(picked_b, n)}")
        print(f"  per pair, took the pass-of-record answer A:      {pct(n - picked_b, n)}")
        print(f"  per pair, took B in both orders:                 {pct(sum(1 for p, v in both.items() if v[0]['letter'] == 'B' and v[1]['letter'] == 'A'), n)}")
        print("  no accuracy is printed for the real arm: neither side is an established correct answer")
    else:
        picked_b = sum(1 for v in both.values() if v[0]["letter"] == "B")
        call_b = picked_b + sum(1 for p in both if trans[p] == "B")
        print(f"  per pair, good-letter picks (order 0):           {pct(picked_b, n)}")
        print(f"  per call, chose the underlying answer B:         {pct(call_b, 2*n)}")
        print("  the per-call rate cancels position by construction and cannot detect a position reader")
    print(f"  per pair, first answer shown:                    {pct(first_pair, n)}")
    print(f"  per call, first answer shown:                    {pct(first_call, 2*n)}")
    print(f"  per pair, the longer answer:                     {pct(longer, n)}")
    print(f"  per pair, same underlying answer both orders:    {pct(same, n)}")

if __name__ == "__main__":
    main()
