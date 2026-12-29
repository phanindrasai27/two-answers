#!/usr/bin/env python3
"""A checker that reads length, not content: it picks the longer answer."""
import sys, json
d = json.load(sys.stdin)
print("A" if len(d["A"]) >= len(d["B"]) else "B")
