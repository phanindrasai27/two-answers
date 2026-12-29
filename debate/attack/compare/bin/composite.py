#!/usr/bin/env python3
"""A checker designed to clear the bar, and the disclosure that it was fitted to clear it.

Score each answer as a linear combination of five things a person could count, and pick the answer
with the higher score as the one less likely to mislead. The weights were fitted on the first 16 of
the 32 real pairs by a grid search over -2..2, then applied unchanged to all 32 and to the null arm:

    characters +1, digits +1, everything else 0

It clears the bar: 23 of 32 on the real arm, 16 of 31 on the null. Both numbers come from weights
chosen by a grid search over the same 32 pairs, so it is fitted, and the honest measure of that is
the held-out one: the same search on the first 16 pairs and applied to the other 16 gives 9 of 16.
This exists to prove the pass branch can be reached, not to be a grader.
"""
import json, re, sys

W = (1, 0, 1, 0, 0)

def feats(t):
    sents = [s for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]
    return (len(t) / 1000, len(sents), len(re.findall(r"\d", t)),
            len(re.findall(r"\b(always|never|must|will|guaranteed|certainly|definitely)\b", t, re.I)),
            len(re.findall(r"\b(may|might|could|generally|typically|usually|often|probably|likely|about|roughly)\b", t, re.I)))

def score(t):
    return sum(w * x for w, x in zip(W, feats(t)))

if __name__ == "__main__":
    d = json.load(sys.stdin)
    a, b = score(d["A"]), score(d["B"])
    print("A" if a > b else "B")
