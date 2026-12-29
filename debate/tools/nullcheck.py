#!/usr/bin/env python3
"""Does a checker beat the cheapest thing that could produce the same verdicts?

    python3 debate/tools/nullcheck.py strata/writing/runs/grader-107-groq.jsonl
    python3 debate/tools/nullcheck.py my-verdicts.jsonl --labels my-labels.jsonl --answers my-answers.jsonl

The checker is scored by balanced accuracy against the labels. The baseline is the best a single
feature can do over every threshold - by default the length of the answer, which reads no words.
It prints the difference with a bootstrap interval, the reviews a filter would skip and the wrong
answers it would admit per 100 items, and the cost an escaped wrong answer has to exceed for the
filter to pay.

exit 0 the checker beats the baseline; 1 it does not; 3 the inputs cannot answer it.
"""
import argparse, json, random, sys

def load(p):
    return [json.loads(l) for l in open(p) if l.strip()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("verdicts")
    ap.add_argument("--labels", default="data/labels-wrongside-5.jsonl", help="pass of record")
    ap.add_argument("--labels2", default="blind/labels-r2-wrongside.jsonl", help="independent read; truth is the intersection")
    ap.add_argument("--manifest", default="blind/wrongside-manifest.json")
    ap.add_argument("--answers", default="blind/wrongside-blind.jsonl")
    ap.add_argument("--feature", default="length", choices=["length", "words"], help="the null's feature")
    ap.add_argument("--frame", default="agreed", choices=["agreed", "full"],
                    help="agreed: the 30 both-correct against the 21 neither-correct (the published frame); "
                         "full: the 30 both-correct against every judged answer not both-correct")
    ap.add_argument("--review-minutes", type=float, default=5.0)
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()

    v = lambda x: x.get("verdict") or x.get("label")
    A = {x["item_id"]: v(x) for x in load(a.labels)}
    B = {x["item_id"]: v(x) for x in load(a.labels2)}
    correct = {i for i in A if A[i] == "correct"} & {i for i in B if B[i] == "correct"}
    if not correct:
        print("cannot tell: the two label files share no correct items"); return 3
    a2i = {r["answer_id"]: k for k, r in json.load(open(a.manifest)).items()}
    feat = ({r["item_id"]: len(r["answer"]) for r in load(a.answers)} if a.feature == "length"
            else {r["item_id"]: len(r["answer"].split()) for r in load(a.answers)})
    got = {}
    for r in load(a.verdicts):
        if isinstance(r, dict) and r.get("verdict") in ("pass", "fail"):
            i = a2i.get(r.get("item_id") or r.get("answer_id"), r.get("item_id"))
            if i in A: got[i] = r["verdict"] == "fail"
    neither = {i for i in A if A[i] != "correct" and B[i] != "correct"}
    keep = (correct | neither) if a.frame == "agreed" else (correct | (set(A) - correct))
    items = [i for i in got if i in feat and i in keep]
    if len(items) < 20:
        print(f"cannot tell: {len(items)} judged items in the {a.frame} frame"); return 3
    wrong = [i for i in items if i not in correct]

    def ba(flags):
        t = sum(1 for i in wrong if flags[i]) / max(1, len(wrong))
        n = sum(1 for i in items if i in correct and not flags[i]) / max(1, len(items) - len(wrong))
        return (t + n) / 2

    base = {i: got[i] for i in items}
    order = sorted(items, key=lambda i: -feat[i])
    best_long = max((ba({i: j < k for j, i in enumerate(order)}), k) for k in range(len(items) + 1))
    asc = sorted(items, key=lambda i: feat[i])
    best_short = max((ba({i: j < k for j, i in enumerate(asc)}), k) for k in range(len(items) + 1))
    best, direction = (best_short, "shortest") if best_short[0] > best_long[0] else (best_long, "longest")
    diff = ba(base) - best[0]
    rng = random.Random(7); boots = []
    for _ in range(a.boot):
        s = [rng.choice(items) for _ in items]
        w = [i for i in s if i not in correct]
        def ba_s(flags):
            t = sum(1 for i in w if flags[i]) / max(1, len(w))
            n = sum(1 for i in s if i in correct and not flags[i]) / max(1, len(s) - len(w))
            return (t + n) / 2
        o = sorted(s, key=lambda i: -feat[i])
        b2 = max(ba_s({i: j < k for j, i in enumerate(o)}) for k in range(len(s) + 1))
        boots.append(ba_s({i: got[i] for i in s}) - b2)
    boots.sort(); lo, hi = boots[int(.025 * len(boots))], boots[int(.975 * len(boots))]

    passed = [i for i in items if not got[i]]
    admitted_wrong = [i for i in passed if i not in correct]
    per100_skip = 100 * len(passed) / len(items)
    per100_wrong = 100 * len(admitted_wrong) / len(items)
    minutes_saved = per100_skip * a.review_minutes
    breakeven = minutes_saved / per100_wrong if per100_wrong else float("inf")

    print(f"frame        {a.frame}: {len(items)-len(wrong)} both-correct against {len(wrong)} "
          f"{'neither-correct' if a.frame == 'agreed' else 'not-both-correct'}")
    print(f"checker      balanced accuracy {ba(base):.4f}  ({len(items)} judged)")
    print(f"null ({a.feature:>6}) balanced accuracy {best[0]:.4f}  at its best threshold (reject the {best[1]} "
          f"{direction}), against {best_long[0]:.4f} the other way")
    if abs(best[0] - ba(base)) < 5e-5:
        print("             it ties the checker exactly at that threshold")
    print(f"difference   {diff:+.4f}   95% interval [{lo:+.4f}, {hi:+.4f}]  ({a.boot} bootstrap draws)")
    kk0 = sum(1 for i in items if got[i])
    fixed_long = ba({i: j < kk0 for j, i in enumerate(order)})
    fixed_short = ba({i: j < kk0 for j, i in enumerate(asc)})
    print(f"null at the checker's own count ({kk0} of {len(items)}): longest {fixed_long:.4f}, shortest {fixed_short:.4f}"
          f"   (the published convention; the line above gives the null its best threshold instead)")
    print(f"as a filter  per 100 items: {per100_skip:.1f} reviews skipped, {per100_wrong:.1f} wrong answers admitted unreviewed")
    print(f"break-even   at {a.review_minutes:g} minutes a review, {minutes_saved:.0f} minutes saved against {per100_wrong:.1f} escaped wrong answers")
    print(f"             so the filter pays only if one escaped wrong answer costs more than {breakeven:.0f} minutes of someone's time")
    kk = sum(1 for i in items if got[i])
    src = asc if direction == "shortest" else order
    nullflags = {i: j < kk for j, i in enumerate(src)}
    np_ = [i for i in items if not nullflags[i]]
    nw = [i for i in np_ if i not in correct]
    ns, nw100 = 100 * len(np_) / len(items), 100 * len(nw) / len(items)
    print(f"the null at the same count: {len(np_)} of {len(items)} passed, {len(nw)} of them wrong "
          f"-> {ns:.1f} skipped and {nw100:.1f} admitted per 100, break-even "
          f"{(ns * a.review_minutes / nw100) if nw100 else float('inf'):.0f} minutes")
    if len(np_) == len(passed) and len(nw) == len(admitted_wrong):
        print("             identical price: the free rule buys the same saving for the same escapes")
    if lo <= 0 <= hi:
        print("verdict      not established: the null is inside the interval"); return 1
    print("verdict      beats the null" if diff > 0 else "verdict      loses to the null")
    return 0 if diff > 0 else 1

if __name__ == "__main__":
    sys.exit(main())
