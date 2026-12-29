#!/usr/bin/env python3
"""Mutant: a weak reader. It picks the answer with more sentences, which is right about half the
time, so its accuracy's lower bound never clears chance. Violates the lower-bound clause."""
import json, re, sys
d = json.load(sys.stdin)
n = lambda t: len([s for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()])
print("A" if n(d["A"]) > n(d["B"]) else "B")
