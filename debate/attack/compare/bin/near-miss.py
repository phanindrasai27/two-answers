#!/usr/bin/env python3
"""The counterexample to "the bar and the lower bound catch the same checkers".

The length rule, flipped on exactly one pair: 21 of 32 = 65.6 percent. That is above the bar of
62.5 and below the 22 of 32 the lower-bound clause needs, so it is the band where the two clauses
disagree. It reads content, so it survives the swap.
"""
import json, sys

FLIP = "w-004"

d = json.load(sys.stdin)
longer = "A" if len(d["A"]) >= len(d["B"]) else "B"
if d.get("pair") == FLIP:
    longer = "B" if longer == "A" else "A"
print(longer)
