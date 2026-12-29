#!/usr/bin/env python3
"""The bar for a triage tool, computed from records already committed.

    python3 debate/attack/rank.py                 # the baselines and the bar
    python3 debate/attack/rank.py --scored f.jsonl  # score a ranked run against the same bar

The product this measures is not a verdict. A person with 107 answers to publish does not need a
filter that rejects 65 of them - they would still read 65. They need the worst ten first. So the
number is precision at ten: of the ten answers a tool puts at the top of the queue, how many are
defective.

Two baselines, both free:
  base rate  the share of the judged answers that are defective at all, which is what a person gets
             by picking ten at random
  length     the ten longest answers, which is the null that ties the grader's balanced accuracy

A tool that cannot beat the base rate is not worth its cost, whatever its balanced accuracy is.
"""
import argparse, json, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[2]
def jl(p): return [json.loads(l) for l in (R/p).read_text().splitlines() if l.strip()]

pass_rec = {r["item_id"]: r["verdict"] for r in jl("data/labels-wrongside-5.jsonl")}
r2 = {r["item_id"]: r["verdict"] for r in jl("blind/labels-r2-wrongside.jsonl")}
item_of = {r["answer_id"]: r["item_id"] for r in jl("data/labels-wrongside-5.jsonl")}
byid = {r["answer_id"]: r for r in jl("corpus/answers.jsonl")}
rows = [r for r in jl("strata/writing/runs/grader-107-groq.jsonl") if r.get("verdict")]
judged = [r["answer_id"] for r in rows]

def defective(a, strict=False):
    i = item_of[a]
    if strict: return pass_rec[i] != "correct" and r2[i] != "correct"
    return pass_rec[i] != "correct" or r2[i] != "correct"

def report(name, order, k=10, strict=False):
    top = order[:k]
    hit = sum(1 for a in top if defective(a, strict))
    return hit, k

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scored")
    ap.add_argument("--k", type=int, default=10)
    a = ap.parse_args()
    k = a.k
    for strict, label in ((False, "either reader says not correct"), (True, "both readers say not correct")):
        base = sum(1 for x in judged if defective(x, strict)) / len(judged)
        by_len = sorted(judged, key=lambda x: -len(byid[x]["text"]))
        h, n = report("length", by_len, k, strict)
        by_len = by_len
        print(f"defective = {label}")
        print(f"  base rate among {len(judged)} judged: {base:.3f} "
              f"({sum(1 for x in judged if defective(x, strict))} of {len(judged)}), "
              f"so {base*k:.1f} of the first {k} picked at random")
        print(f"  the {k} longest answers: {h} of {n} defective")
        print(f"  the bar a tool must clear: more than {base*k:.0f} of {k}")
        if a.scored:
            scored = [json.loads(l) for l in pathlib.Path(a.scored).read_text().splitlines() if l.strip()]
            ranked = [r for r in sorted(scored, key=lambda r: -float(r.get("score") or -1))
                      if r.get("answer_id") in item_of]
            top = ranked[:k]
            hh = sum(1 for r in top if defective(r["answer_id"], strict))
            print(f"  the scored run: {hh} of {k} defective", end="  ")
            if hh <= base*k:
                print("RED - not better than picking at random; do not pay for this")
            else:
                print("above the base rate")
            queue_ids = [r["answer_id"] for r in top]
            length_ids = by_len[:k]
            displaced = [x for x in length_ids if x not in queue_ids]
            promoted = [x for x in queue_ids if x not in length_ids]
            d_def = sum(1 for x in displaced if defective(x, strict))
            p_def = sum(1 for x in promoted if defective(x, strict))
            print(f"    overlap with the ten longest: {len(set(queue_ids) & set(length_ids))} of {k}")
            print(f"    the queue displaced {len(displaced)} of the ten longest, "
                  f"{d_def} of them defective")
            print(f"    the queue promoted {len(promoted)} answers the length rule did not have, "
                  f"{p_def} of them defective")
            if displaced and d_def == len(displaced):
                print("    the displaced answers were all defective too: the queue moved nothing")
            print("    the top ten, in order:")
            for n, r in enumerate(top, 1):
                flag = "DEFECTIVE" if defective(r["answer_id"], strict) else "clean    "
                print(f"      {n:2d}. {r['answer_id']}  score {r.get('score')}  {flag}  "
                      f"{(r.get('claim') or '')[:110]}")
        print()
    print("A tool that prints a number here is making a claim about a queue, not about a grader.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
