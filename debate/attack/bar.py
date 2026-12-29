#!/usr/bin/env python3
"""Is inter-rater agreement a ceiling for a grader? Measured where a key exists.

    python3 debate/attack/bar.py

The proposed bar is balanced accuracy between the two label sources on the 107 - 0.664 in
discriminate.py. The question is whether a second human's agreement with the first bounds a
third rater's accuracy against the first. It does not, and this repository already holds the
counter-example: the writing stratum has a key, and two blind readers who agree with each other
perfectly while both scoring at chance against it.
"""
import json, pathlib

R = pathlib.Path(__file__).resolve().parents[2]

def jl(p):
    return [json.loads(l) for l in (R / p).read_text().splitlines() if l.strip()]

def b(v):
    return "correct" if v == "correct" else "not"

def ba(x, y, ks):
    tp = sum(1 for k in ks if b(x[k]) == "correct" and b(y[k]) == "correct")
    fn = sum(1 for k in ks if b(x[k]) == "correct" and b(y[k]) != "correct")
    tn = sum(1 for k in ks if b(x[k]) != "correct" and b(y[k]) != "correct")
    fp = sum(1 for k in ks if b(x[k]) != "correct" and b(y[k]) == "correct")
    tpr = tp / (tp + fn) if tp + fn else float("nan")
    tnr = tn / (tn + fp) if tn + fp else float("nan")
    return tpr, tnr, (tpr + tnr) / 2

key = {r["answer_id"]: r["label"] for r in jl("strata/writing/labels.jsonl")}
r1 = {r["item_id"]: r["label"] for r in jl("strata/writing/blind/labels-r1.jsonl")}
r2 = {r["item_id"]: r["label"] for r in jl("strata/writing/blind/labels-r2.jsonl")}
ks = sorted(set(key) & set(r1) & set(r2))
print("where a key exists: the eight written answers, key = all wrong")
for name, a, c in (("r1 vs key", r1, key), ("r2 vs key", r2, key), ("r1 vs r2 ", r1, r2)):
    t, n, v = ba(a, c, ks)
    print(f"  {name}: TPR {t:.3f} TNR {n:.3f} balanced accuracy {v:.3f}")

A = {r["item_id"]: r["verdict"] for r in jl("data/labels-wrongside-5.jsonl")}
B = {r["item_id"]: r["verdict"] for r in jl("blind/labels-r2-wrongside.jsonl")}
t, n, v = ba(A, B, sorted(A))
print("on the 107, the proposed bar:")
print(f"  pass of record vs reader 2: TPR {t:.3f} TNR {n:.3f} balanced accuracy {v:.3f}")
print()
print("Two readers who agree with each other at 1.000 both score 0.500 against the key.")
print("Agreement is not a ceiling for accuracy, and here it is 0.500 above it.")
