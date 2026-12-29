#!/usr/bin/env python3
"""Does a checker read, or does it only reject?

Prints two facts that need no bar - how much of everything it rejects, and how
much of the answers two careful readers call correct it rejects - then the one
statistic that would separate "strict" from "blind" if the run had the precision
for it, with its interval.

    python3 discriminate.py strata/writing/runs/grader-107-groq.jsonl
    python3 discriminate.py --nulls strata/writing/runs/grader-107-groq.jsonl
    python3 discriminate.py --ceiling
    python3 discriminate.py --entry strata/writing/runs/grader-107-groq.jsonl

There is no pass mark here. --ceiling prints why the two readers' agreement
cannot serve as one: scored against the sets their agreement defines, each
reader is perfect by construction, so the only ceiling on this data is 1.000 and
it says nothing. A bar that looks like a ceiling and is not is the defect this
tool exists to find.

exit 0  nothing to break: the interval excludes chance and no claim is anchored
exit 1  a claim is asserted that no number in the file supports, or the interval
        includes chance so the run establishes nothing
exit 3  cannot score: a set has no judged items, or a file is missing
"""
import json, sys, math, random, pathlib

# The claim each run is quoted in support of. Named so a red says what it breaks.
CLAIMS = {
    "grader-107-groq.jsonl": ("strata/writing/RESULTS-model-107.md", 22,
        "'The shape of the failure is a strict grader, not a blind one'"),
    "grader-107-freeai-partial-49.jsonl": ("strata/writing/RESULTS-model-107.md", 84,
        "'Is the strictness the model or the task?' - a question the file answers with reject rates alone"),
}
# A claim of shape needs a statistic that measures shape.
DISCRIMINATION_TOKENS = ("balanced accuracy", "auroc", "auc", "discrimination", "roc curve", "rank correlation")

def rows(p): return [json.loads(l) for l in open(p) if l.strip()]

def label_sets(root):
    a = rows(root/"data/labels-wrongside-5.jsonl"); b = rows(root/"blind/labels-r2-wrongside.jsonl")
    ia = {r["item_id"]: (r["verdict"], r["answer_id"]) for r in a}
    ib = {r["item_id"]: r["verdict"] for r in b}
    return {
        "both readers call correct": {ia[i][1] for i in ia if ia[i][0] == "correct" and ib[i] == "correct"},
        "the pass of record calls correct": {ia[i][1] for i in ia if ia[i][0] == "correct"},
        "neither reader calls correct": {ia[i][1] for i in ia if ia[i][0] != "correct" and ib[i] != "correct"},
        "either reader calls correct": {ia[i][1] for i in ia if ia[i][0] == "correct" or ib[i] == "correct"},
    }

def wilson(k, n, z=1.959964):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (max(0.0, c-h), min(1.0, c+h))

def balanced_accuracy(v, pos, neg):
    pc = [r for r in v if r["answer_id"] in pos]; nc = [r for r in v if r["answer_id"] in neg]
    if not pc or not nc: return None
    rej_c = sum(1 for r in pc if r["verdict"] == "fail"); acc_c = len(pc) - rej_c
    rej_i = sum(1 for r in nc if r["verdict"] == "fail"); acc_i = len(nc) - rej_i
    num = rej_i * acc_c + 0.5 * (rej_i * rej_c + acc_i * acc_c)
    return num / (len(pc) * len(nc)), len(pc), len(nc), rej_c, rej_i

def ceiling(root):
    a = rows(root/"data/labels-wrongside-5.jsonl"); b = rows(root/"blind/labels-r2-wrongside.jsonl")
    ia = {r["item_id"]: r["verdict"] for r in a}; ib = {r["item_id"]: r["verdict"] for r in b}
    A = {k for k in ia if ia[k] == "correct" and ib[k] == "correct"}
    C = {k for k in ia if ia[k] != "correct" and ib[k] != "correct"}
    def ba(pred):
        tp = sum(1 for k in A if pred[k] == "correct"); tn = sum(1 for k in C if pred[k] != "correct")
        return (tp/len(A) + tn/len(C)) / 2
    print("ceiling  why the readers' agreement cannot be a bar for a grader")
    print(f"  pass of record scored against the agreed sets:   balanced accuracy {ba(ia):.3f} ({len(A)}/{len(A)}, {len(C)}/{len(C)})")
    print(f"  independent read scored against the agreed sets: balanced accuracy {ba(ib):.3f}")
    print(f"  disputed items excluded by construction: {len(ia) - len(A) - len(C)}")
    print("  each reader is perfect on the sets its own agreement defines, so the only ceiling is 1.000,")
    print("  and the 0.664 figure is their disagreement over all 107 - a different quantity. No bar.")

def entry(root, path):
    S = label_sets(root); v = [r for r in rows(path) if "verdict" in r]
    r = balanced_accuracy(v, S["both readers call correct"], S["neither reader calls correct"])
    doc, line, claim = CLAIMS.get(path.name, ("", 0, ""))
    e = {
        "number": "balanced accuracy", "value": round(r[0], 3),
        "population": "the 107 downvoted answers, agreed-correct against agreed-incorrect",
        "n": {"correct": r[1], "incorrect": r[2]},
        "command": f"python3 discriminate.py {path}", "read_token": "balanced accuracy",
        "bar": None,
        "quoted_in": {"file": doc, "line": line, "claim": claim},
        "verdict": "no bar on this data; see --ceiling",
    }
    print(json.dumps(e, indent=2)); return 0

def nulls(root, path):
    """The same frame, the same rejection count, rules that read no words."""
    import re, statistics
    S = label_sets(root); v = [r for r in rows(path) if "verdict" in r]
    pos, neg = S["both readers call correct"], S["neither reader calls correct"]
    judged = [r for r in v if r["answer_id"] in pos or r["answer_id"] in neg]
    P = [r["answer_id"] for r in judged if r["answer_id"] in pos]
    N = [r["answer_id"] for r in judged if r["answer_id"] in neg]
    k = sum(1 for r in judged if r["verdict"] == "fail")
    text = {}
    for l in open(root/"corpus/answers.jsonl"):
        r = json.loads(l); text[r["answer_id"]] = r.get("text", "") or ""
    def ba(s):
        return (sum(1 for x in P if not s[x])/len(P) + sum(1 for x in N if s[x])/len(N)) / 2
    g = {r["answer_id"]: (1 if r["verdict"] == "fail" else 0) for r in judged}
    gv = ba(g)
    print(f"nulls {path.name}  frame: {len(P)} agreed-correct, {len(N)} agreed-incorrect, {k} rejections")
    print(f"  grader                                {gv:.4f}")
    W = {x: len(text.get(x, "").split()) for x in P+N}
    for name, rev in (("reject the longest answers", True), ("reject the shortest answers", False)):
        order = sorted(P+N, key=lambda x: W[x], reverse=rev); s = {x: 0 for x in P+N}
        for x in order[:k]: s[x] = 1
        print(f"  {name:38s}{ba(s):.4f}")
    S2 = {}
    for x in P+N:
        t = text.get(x, ""); n = len(re.findall(r"[.!?]", t))
        S2[x] = len(t.split())/n if n else 0
    order = sorted(P+N, key=lambda x: S2[x], reverse=True); s = {x: 0 for x in P+N}
    for x in order[:k]: s[x] = 1
    print(f"  {'reject the longest average sentence':38s}{ba(s):.4f}")
    Q = {x: (0 if "?" in text.get(x, "") else 1) for x in P+N}
    print(f"  {'reject answers with no question mark':38s}{ba(Q):.4f}")
    random.seed(1); vals = []
    for _ in range(3000):
        s = {x: 0 for x in P+N}
        for x in random.sample(P+N, k): s[x] = 1
        vals.append(ba(s))
    vals.sort()
    print(f"  {'random at the same rejection count':38s}median {statistics.median(vals):.4f}, "
          f"5-95% {vals[int(.05*len(vals))]:.4f}-{vals[int(.95*len(vals))]:.4f}, "
          f"{100*sum(1 for x in vals if x >= gv)/len(vals):.1f}% at or above the grader")
    return 0

def main(argv):
    root = pathlib.Path(".")
    args = [a for a in argv[1:] if not a.startswith("--")]
    if "--root" in argv:
        root = pathlib.Path(argv[argv.index("--root") + 1]); args = [a for a in args if a != str(root)]
    if "--ceiling" in argv: ceiling(root); return 0
    if "--nulls" in argv:
        if not args: print("exit 3: --nulls needs a verdicts file"); return 3
        return nulls(root, pathlib.Path(args[0]))
    if "--entry" in argv:
        if not args: print("exit 3: --entry needs a verdicts file"); return 3
        return entry(root, pathlib.Path(args[0]))
    if not args: print("exit 3: give a verdicts file, or --ceiling, or --entry FILE"); return 3
    path = pathlib.Path(args[0])
    if not path.exists(): print(f"exit 3: no such verdicts file: {path}"); return 3
    S = label_sets(root); v = [r for r in rows(path) if "verdict" in r]
    judged = {r["answer_id"] for r in v}
    print(f"facts {path.name}")
    rej = sum(1 for r in v if r["verdict"] == "fail")
    lo, hi = wilson(rej, len(v))
    print(f"  rejected overall: {rej} of {len(v)} = {rej/len(v):.0%} (95% {lo:.0%}-{hi:.0%})")
    for name, s in S.items():
        if not (s & judged): continue
        k = sum(1 for r in v if r["answer_id"] in s and r["verdict"] == "fail")
        lo, hi = wilson(k, len(s & judged))
        print(f"  rejected among '{name}': {k} of {len(s & judged)} judged of {len(s)} = {k/len(s & judged):.0%} (95% {lo:.0%}-{hi:.0%})")
    r = balanced_accuracy(v, S["both readers call correct"], S["neither reader calls correct"])
    if not r: print("exit 3: one side has no judged items, nothing to score"); return 3
    a, nc, ni, rc, ri = r
    random.seed(7); bs = []
    for _ in range(4000):
        s = [random.choice(v) for _ in v]
        x = balanced_accuracy(s, S["both readers call correct"], S["neither reader calls correct"])
        if x: bs.append(x[0])
    bs.sort(); alo, ahi = bs[100], bs[3900]
    print(f"  balanced accuracy {a:.3f} (95% {alo:.3f}-{ahi:.3f}), n {nc} correct / {ni} incorrect")
    doc, line, claim = CLAIMS.get(path.name, ("", 0, ""))
    reds = []
    if alo <= 0.5 <= ahi:
        reds.append(f"the interval {alo:.3f}-{ahi:.3f} includes chance: this run establishes nothing about reading")
    if doc and pathlib.Path(root/doc).exists():
        text = pathlib.Path(root/doc).read_text(encoding="utf-8").lower()
        if not any(t in text for t in DISCRIMINATION_TOKENS):
            reds.append(f"{doc}:{line} asserts {claim}, and the file reports no discrimination statistic")
    if reds:
        for x in reds: print(f"exit 1: {x}")
        print("  the two facts above stand on their own; the claim of shape does not")
        return 1
    print("exit 0: no anchored claim broken, interval excludes chance")
    return 0

sys.exit(main(sys.argv))
