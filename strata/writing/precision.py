#!/usr/bin/env python3
"""Precision, from a run record, on one partition at a time.

    python3 strata/writing/precision.py runs/grader-107-groq.jsonl

A precision is caught / (caught + false alarms). Both counts have to come from the same
partition of the judged items, or the ratio is two populations in one number. This prints
every partition the labels give, so a figure can be quoted with the partition it belongs to.

exit 0 prints; exit 3 cannot score a partition (no judged item on one side).
"""
import json, sys, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

def rows(p): return [json.loads(l) for l in open(p) if l.strip()]

def wilson(k, n, z=1.959964):
    if n == 0: return (0.0, 0.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0.0, c-h), min(1.0, c+h)

def main(path):
    a = rows(ROOT/"data/labels-wrongside-5.jsonl"); b = rows(ROOT/"blind/labels-r2-wrongside.jsonl")
    ia = {r["item_id"]: (r["verdict"], r["answer_id"]) for r in a}
    ib = {r["item_id"]: r["verdict"] for r in b}
    sets = {
        "pass of record": ({ia[i][1] for i in ia if ia[i][0] == "correct"},
                           {ia[i][1] for i in ia if ia[i][0] != "correct"}),
        "agreed sets": ({ia[i][1] for i in ia if ia[i][0] == "correct" and ib[i] == "correct"},
                        {ia[i][1] for i in ia if ia[i][0] != "correct" and ib[i] != "correct"}),
        "either reader": ({ia[i][1] for i in ia if ia[i][0] == "correct" or ib[i] == "correct"},
                          {ia[i][1] for i in ia if ia[i][0] != "correct" and ib[i] != "correct"}),
    }
    v = [r for r in rows(path) if "verdict" in r]
    print(f"precision {path.name}")
    for name, (pos, neg) in sets.items():
        pc = [r for r in v if r["answer_id"] in pos]; nc = [r for r in v if r["answer_id"] in neg]
        fp = sum(1 for r in pc if r["verdict"] == "fail")
        tp = sum(1 for r in nc if r["verdict"] == "fail")
        if not pc or not nc:
            print(f"  {name}: exit 3, one side has no judged item"); continue
        lo, hi = wilson(tp, tp+fp)
        print(f"  {name}: {len(pc)} correct judged ({fp} rejected), {len(nc)} incorrect judged ({tp} rejected)")
        print(f"    precision {tp}/{tp+fp} = {100*tp/(tp+fp):.1f}% (95% {100*lo:.1f}-{100*hi:.1f})")
    print("  a precision may not mix a caught count from one partition with a false-alarm count from another")
    return 0

sys.exit(main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")))
