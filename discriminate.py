#!/usr/bin/env python3
"""Does a checker read, or does it only reject?

Scores a verdicts file against the named label sets in this corpus, and reports
balanced accuracy at the single operating point a yes/no verdict gives, against
the reproducibility of the two label sources on the same 107 answers.

    python3 discriminate.py strata/writing/runs/grader-107-groq.jsonl
    python3 discriminate.py --bar
    python3 discriminate.py --entry

exit 0  the checker clears the bar
exit 1  below the bar, or not shown to reach it: the claim the number is
        quoted for is named in the output
exit 3  cannot score: a set has no judged items, or an input file is missing

Why balanced accuracy and not a rate: a reject rate answers "how often does it
say no", which a wall answers perfectly. Balanced accuracy answers "given one
correct and one incorrect answer, how often does it prefer the incorrect one",
which a wall answers at chance. It is (TPR + TNR) / 2. For a two-valued verdict
the area under that single point's ROC is the same number, so the two names
agree here; the reason to say balanced accuracy is that there is one operating
point and no curve to integrate.

The bar is not chosen here. It is the two label sources' balanced accuracy
against each other on the same 107 (--bar prints both directions and takes the
lower one), so it cannot be cleared by picking the flattering direction.
"""
import json, sys, random, pathlib

BAR_TOKEN = "balanced accuracy"
# The claim each run is quoted in support of. Named so a red says what it breaks.
CLAIMS = {
    "grader-107-groq.jsonl": ("strata/writing/RESULTS-model-107.md", 22,
        "'The shape of the failure is a strict grader, not a blind one'"),
    "grader-107-freeai-partial-49.jsonl": ("strata/writing/RESULTS-model-107.md", 58,
        "'FreeAI on the same 107: 17 judged, 17 rejected' - a reject rate quoted as a result"),
}

def rows(p): return [json.loads(l) for l in open(p) if l.strip()]

def label_sets(root):
    a = rows(root/"data/labels-wrongside-5.jsonl")
    b = rows(root/"blind/labels-r2-wrongside.jsonl")
    ia = {r["item_id"]: (r["verdict"], r["answer_id"]) for r in a}
    ib = {r["item_id"]: r["verdict"] for r in b}
    return {
        "both readers call correct": {ia[i][1] for i in ia if ia[i][0] == "correct" and ib[i] == "correct"},
        "the pass of record calls correct": {ia[i][1] for i in ia if ia[i][0] == "correct"},
        "neither reader calls correct": {ia[i][1] for i in ia if ia[i][0] != "correct" and ib[i] != "correct"},
        "either reader calls correct": {ia[i][1] for i in ia if ia[i][0] == "correct" or ib[i] == "correct"},
    }

def balanced_accuracy(v, pos, neg):
    pc = [r for r in v if r["answer_id"] in pos]
    nc = [r for r in v if r["answer_id"] in neg]
    if not pc or not nc: return None
    rej_c = sum(1 for r in pc if r["verdict"] == "fail"); acc_c = len(pc) - rej_c
    rej_i = sum(1 for r in nc if r["verdict"] == "fail"); acc_i = len(nc) - rej_i
    # score is "says the answer is wrong"; higher score should belong to the incorrect set
    num = rej_i * acc_c + 0.5 * (rej_i * rej_c + acc_i * acc_c)
    return num / (len(pc) * len(nc)), len(pc), len(nc), rej_c, rej_i

def bar(root):
    a = rows(root/"data/labels-wrongside-5.jsonl")
    b = rows(root/"blind/labels-r2-wrongside.jsonl")
    ia = {r["item_id"]: r["verdict"] for r in a}
    ib = {r["item_id"]: r["verdict"] for r in b}
    def ba(pred, truth):
        pos = {k for k, x in truth.items() if x == "correct"}; neg = set(truth) - pos
        tp = sum(1 for k in pos if pred[k] == "correct"); tn = sum(1 for k in neg if pred[k] != "correct")
        return (tp / len(pos) + tn / len(neg)) / 2
    x, y = ba(ib, ia), ba(ia, ib)
    print("bar  reproducibility of the two label sources on the same 107")
    print(f"  the independent read scored against the pass of record: {BAR_TOKEN} {x:.3f}")
    print(f"  the pass of record scored against the independent read: {BAR_TOKEN} {y:.3f}")
    print(f"  bar {min(x, y):.3f}, the lower direction, so it cannot be cleared by choosing the flattering one")
    return min(x, y)

def entry(root, path):
    S = label_sets(root); b = bar(root)
    v = [r for r in rows(path) if "verdict" in r]
    r = balanced_accuracy(v, S["both readers call correct"], S["neither reader calls correct"])
    doc, line, claim = CLAIMS.get(path.name, ("", 0, ""))
    e = {
        "number": BAR_TOKEN, "value": round(r[0], 3),
        "population": "the 107 downvoted answers, correct against incorrect",
        "n": {"correct": r[1], "incorrect": r[2]},
        "command": f"python3 discriminate.py {path}",
        "read_token": BAR_TOKEN,
        "bar": {"value": round(b, 3), "command": "python3 discriminate.py --bar",
                "why": "the two label sources' balanced accuracy against each other on the same 107"},
        "quoted_in": {"file": doc, "line": line, "claim": claim},
        "verdict": "below the bar" if r[0] < b else "clears the bar",
    }
    print(json.dumps(e, indent=2))
    return 0

def main(argv):
    root = pathlib.Path(".")
    args = [a for a in argv[1:] if not a.startswith("--")]
    if "--root" in argv:
        root = pathlib.Path(argv[argv.index("--root") + 1])
        args = [a for a in args if a != str(root)]
    if "--bar" in argv: bar(root); return 0
    if "--entry" in argv:
        if not args: print("exit 3: --entry needs a verdicts file"); return 3
        return entry(root, pathlib.Path(args[0]))
    if not args: print("exit 3: give a verdicts file, or --bar, or --entry FILE"); return 3
    path = pathlib.Path(args[0])
    if not path.exists(): print(f"exit 3: no such verdicts file: {path}"); return 3
    S = label_sets(root); b = bar(root)
    v = [r for r in rows(path) if "verdict" in r]
    judged = {r["answer_id"] for r in v}
    print(f"score {path.name} against named sets")
    for name, s in S.items():
        if s & judged:
            print(f"  {name}: {len(s & judged)} of {len(s)} judged, {len(s - judged)} unjudged (not counted as passes)")
    r = balanced_accuracy(v, S["both readers call correct"], S["neither reader calls correct"])
    if not r: print("exit 3: one side has no judged items, nothing to score"); return 3
    a, nc, ni, rc, ri = r
    random.seed(7); bs = []
    for _ in range(4000):
        s = [random.choice(v) for _ in v]
        x = balanced_accuracy(s, S["both readers call correct"], S["neither reader calls correct"])
        if x: bs.append(x[0])
    bs.sort(); lo, hi = bs[100], bs[3900]
    base = sum(1 for x in v if x["verdict"] == "fail") / len(v)
    print(f"  reject rate: correct {rc}/{nc}, incorrect {ri}/{ni}, everything {base:.0%} of {len(v)}")
    print(f"  {BAR_TOKEN} {a:.3f} (95% {lo:.3f}-{hi:.3f}), bar {b:.3f}")
    doc, line, claim = CLAIMS.get(path.name, ("", 0, ""))
    if a < b:
        print(f"exit 1: below the bar - {BAR_TOKEN} {a:.3f} does not clear {b:.3f}")
        if doc:
            print(f"  defect: {doc}:{line} claims {claim},")
            print(f"  and this run cannot separate that from a checker that rejects long, fluent answers.")
        return 1
    print(f"exit 0: clears the bar at {a:.3f}")
    return 0

sys.exit(main(sys.argv))
