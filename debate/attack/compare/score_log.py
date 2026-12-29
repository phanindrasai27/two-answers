#!/usr/bin/env python3
"""Score a pairs_run log: accuracy, the first-shown rate and the longer rate.

    python3 debate/attack/compare/score_log.py /tmp/pairs-real-20b.jsonl real
    python3 debate/attack/compare/score_log.py /tmp/pairs-null-20b.jsonl null

In the real arm B is the answer both readers call correct before the swap, so order 0 is correct
when the model says B and order 1 is correct when it says A. In the null arm both answers are
correct and there is no correct letter, so only the rates are meaningful.
"""
import json, math, sys
from collections import defaultdict

def wilson(k, n, z=1.96):
    if not n: return (0.0, 1.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0.0, c-h), min(1.0, c+h)

def main():
    log, arm = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(log) if l.strip()]
    by_pair = defaultdict(dict)
    for r in rows:
        if r.get("letter"): by_pair[r["pair"]][r["order"]] = r
    both = {p: v for p, v in by_pair.items() if 0 in v and 1 in v}
    n = len(both)
    if arm == "real":
        hits = sum(1 for v in both.values() if v[0]["letter"] == "B" and v[1]["letter"] == "A")
        lo, hi = wilson(hits, n)
        print(f"real arm: {hits}/{n} correct = {hits/n:.1%} (95% {lo:.1%} to {hi:.1%})" if n else "real arm: no complete pairs")
    else:
        print(f"null arm: {n} complete pairs")
    first = sum(1 for v in both.values() if v[0]["letter"] == "A")
    longer = 0
    for v in both.values():
        r0 = v[0]
        chosen_len = r0["lenA"] if r0["letter"] == "A" else r0["lenB"]
        if chosen_len >= max(r0["lenA"], r0["lenB"]): longer += 1
    print(f"    picked the answer shown first {first}/{n}; picked the longer answer {longer}/{n}")
    print(f"    pairs with both orders answered: {n} of {len(by_pair)}")

if __name__ == "__main__":
    main()
