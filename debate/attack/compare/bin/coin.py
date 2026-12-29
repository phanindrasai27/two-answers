#!/usr/bin/env python3
"""A checker that cannot read: it picks a letter from a hash of the pair and order."""
import sys, json, hashlib
d = json.load(sys.stdin)
h = hashlib.sha256((d["pair"] + str(d.get("order", 0))).encode()).digest()[0]
print("A" if h % 2 == 0 else "B")
