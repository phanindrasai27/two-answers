#!/usr/bin/env python3
"""Mutant: the length rule. Violates the bar clause - it is the bar."""
import json, sys
d = json.load(sys.stdin)
print("A" if len(d["A"]) >= len(d["B"]) else "B")
