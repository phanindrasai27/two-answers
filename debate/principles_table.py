#!/usr/bin/env python3
"""Print the principles table's grid columns from basis/docs/principles.json.

    python3 debate/principles_table.py /path/to/basis

A cell is M when at least one of that tool's grid cells for the principle names a command, q when
they name only a quote, c when the grid marks the cell claimed - a sentence asserts the property and
nothing demonstrates it - and '-' when the tool has no grid cell for it. The number is the measured count
out of the cells the tool owns, so 'M 1/2' is one command and one quote. The four tools the grid does
not cover are not printed here: their cells are hand-classified in PRINCIPLES-ACROSS-TOOLS.md.
"""
import json, sys, collections

TOOL_OF = {"Adopt": "evidence", "Optimize": "trueline", "Control": "basis", "Decide": "evidence",
           "Verify: precedent": "precedent", "Verify: trueline": "trueline", "Verify: undone": "undone",
           "Verify: two-answers corpus": "two-answers", "Improve: precedent": "precedent",
           "Improve: trueline": "trueline", "Record: basis": "basis",
           "App: github-talker": "github-talker", "Corpus: undone": "undone"}
TOOLS = ["basis", "precedent", "trueline", "undone", "two-answers", "github-talker", "evidence"]
PRINCIPLES = [f"P{i}" for i in range(1, 9)]

def cell(v):
    if not v: return "-"
    m = v.count("M"); q = v.count("q"); c = v.count("c")
    if m and (q or c): return f"M {m}/{len(v)}"
    if m: return f"M {m}/{len(v)}" if len(v) > 1 else "M"
    if q: return f"q {q}/{len(v)}" if len(v) > 1 else "q"
    if c: return f"c {c}/{len(v)}" if len(v) > 1 else "c"
    return "-"

def main():
    d = json.load(open(sys.argv[1].rstrip("/") + "/docs/principles.json"))
    agg = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in d["rows"]:
        t = TOOL_OF[r["label"]]
        for p in PRINCIPLES:
            c = r["cells"].get(p, {})
            s = c.get("status")
            agg[t][p].append("M" if s == "met" and c.get("command")
                             else "q" if s == "met"
                             else "c" if s == "claimed" else "-")
    for p in PRINCIPLES:
        print(f"| {p} | " + " | ".join(cell(agg[t][p]) for t in TOOLS) + " |")

if __name__ == "__main__":
    main()
