#!/usr/bin/env python3
"""Does a checker's flag carry information about the label, at the threshold it chose?

    python3 discriminate.py strata/writing/runs/grader-107-groq.jsonl
exit 0 the flags separate the two classes; exit 1 they do not; exit 3 too few flags to tell.
"""
import json, math, sys
run = sys.argv[1]
man = json.load(open("blind/wrongside-manifest.json"))
a2i = {v["answer_id"]: k for k, v in man.items()}
v = lambda x: x.get("verdict") or x.get("label")
A = {x["item_id"]: v(x) for x in map(json.loads, open("data/labels-wrongside-5.jsonl"))}
B = {x["item_id"]: v(x) for x in map(json.loads, open("blind/labels-r2-wrongside.jsonl"))}
both = {i for i in A if A[i] == "correct"} & {i for i in B if B[i] == "correct"}
rows = [json.loads(l) for l in open(run) if l.strip()]
got = {}
for r in rows:
    if r.get("verdict") in ("pass", "fail"):
        i = a2i.get(r.get("item_id") or r.get("answer_id"))
        if i in A: got[i] = r["verdict"]
wrong = [i for i in got if i not in both]; clean = [i for i in got if i in both]
cw = sum(1 for i in wrong if got[i] == "fail"); cc = sum(1 for i in clean if got[i] == "fail")
n = len(got); flags = cw + cc
def fisher(a, b, c, d):
    N = a+b+c+d; r1 = a+b; r2 = c+d; c1 = a+c
    p = lambda x: math.comb(r1, x)*math.comb(r2, c1-x)/math.comb(N, c1)
    obs = p(a)
    return sum(p(x) for x in range(max(0, c1-r2), min(r1, c1)+1) if p(x) <= obs+1e-12)
if flags < 10:
    print(f"{run}: {flags} flags in {n} judged - cannot tell"); sys.exit(3)
p = fisher(cw, len(wrong)-cw, cc, len(clean)-cc)
print(f"{run}: judged {n}/107 | flags on wrong side {cw}/{len(wrong)} ({100*cw/len(wrong):.1f}%) | "
      f"flags on correct side {cc}/{len(clean)} ({100*cc/len(clean):.1f}%) | "
      f"precision {cw}/{flags} ({100*cw/flags:.1f}%) vs base {100*len(wrong)/n:.1f}% | Fisher p={p:.4f}")
sys.exit(0 if p < 0.05 else 1)
