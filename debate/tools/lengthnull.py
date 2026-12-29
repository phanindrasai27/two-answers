#!/usr/bin/env python3
"""The null a grader's separation has to beat: reject the longest answers, read nothing.

    python3 debate/tools/lengthnull.py strata/writing/runs/grader-107-groq.jsonl
Prints the grader's balanced accuracy at its own operating point and the best a character
count can reach over every threshold. No model, no key, no network.
"""
import json, sys
run = sys.argv[1]
man = json.load(open("blind/wrongside-manifest.json"))
a2i = {v["answer_id"]: k for k, v in man.items()}
v = lambda x: x.get("verdict") or x.get("label")
A = {x["item_id"]: v(x) for x in map(json.loads, open("data/labels-wrongside-5.jsonl"))}
B = {x["item_id"]: v(x) for x in map(json.loads, open("blind/labels-r2-wrongside.jsonl"))}
both = {i for i in A if A[i] == "correct"} & {i for i in B if B[i] == "correct"}
text = {r["item_id"]: len(r["answer"]) for r in map(json.loads, open("blind/wrongside-blind.jsonl"))}
got = {}
for r in map(json.loads, open(run)):
    if isinstance(r, dict) and r.get("verdict") in ("pass", "fail"):
        i = a2i.get(r.get("item_id") or r.get("answer_id"))
        if i in A: got[i] = r["verdict"]
wrong = [i for i in got if i not in both]; clean = [i for i in got if i in both]
def ba(f):
    t = sum(1 for i in wrong if f[i]) / len(wrong)
    n = sum(1 for i in clean if not f[i]) / len(clean)
    return t, n, (t + n) / 2
t, n, b = ba({i: got[i] == "fail" for i in got})
print(f"grader      TPR {t:.3f}  TNR {n:.3f}  balanced accuracy {b:.4f}  (n wrong {len(wrong)}, n correct {len(clean)})")
order = sorted(got, key=lambda i: -text[i])
best = max((ba({i: j < k for j, i in enumerate(order)})[2], k) for k in range(len(got) + 1))
t2, n2, _ = ba({i: j < best[1] for j, i in enumerate(order)})
print(f"length-only TPR {t2:.3f}  TNR {n2:.3f}  balanced accuracy {best[0]:.4f}  at its best threshold (reject the {best[1]} longest)")
print(f"difference  {b - best[0]:+.4f}")
