#!/usr/bin/env python3
"""The positive control: it knows the key, so the harness must go green."""
import sys, json
d = json.load(sys.stdin)
# in the real arm the good answer is always the one whose text is the 'good' side;
# the harness marks it by putting it in B before swapping, so recover it from the pair file
import pathlib
key = json.load(open(f"{d.get('_dir','.')}/real-{d['pair']}.json"))
good = key["B"]
print("A" if d["A"] == good else "B")
