#!/usr/bin/env python3
"""Score a claim record: did the model quote the text, and how often did it find anything.

    python3 strata/writing/claim_score.py runs/claim-freeai-full.jsonl

Three numbers and three counts, no labels used and none needed:

  span validity   how many returned quotes are verbatim substrings of the answer after whitespace
                  normalisation. A rule that reads no words returns no quote, so a cheap null
                  scores zero here by construction.
  coverage        share of the 107 that yield a sentence at all.
  distinctness    distinct spans per ten answers; a template returned for every answer scores low.

  and, over the spans: how many contain a number, a comparative, or a negation. A count, not a
  score: it says what the quoted sentences are made of.

**The bar is a count, not a percentage.** This file first said "span validity >= 99%". No run can
clear that at n=107: 107 valid of 107 gives a Wilson lower bound of 96.6%, so the interval can
never exclude 95%. That is the same defect as the pass line's 67 - a threshold no data could
satisfy, written by the person who spent the morning on that defect. The check is **zero invalid
spans in the set**, with the interval printed beside it.

A partial record is reported as partial: coverage and distinctness are only scored when every item
in the set has been answered, because a rate over the items a run happened to reach is the defect
this ecosystem spent the day removing.

exit 1 if any span is not verbatim, or if a complete run misses coverage 80% or distinctness 5 per
ten. exit 3 if the record has no answers.
"""
import json, re, sys, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
NUM = re.compile(r"\d")
COMP = re.compile(r"\b(more|less|fewer|higher|lower|better|worse|best|worst|cheapest|most|least|"
                  r"greater|smaller|larger|than|faster|slower|longer|shorter)\b", re.I)
NEG = re.compile(r"\b(not|no|never|none|cannot|can't|don't|doesn't|isn't|aren't|won't|without|"
                 r"nothing|nobody|neither|nor)\b|n't\b", re.I)
def norm(s): return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u201c", '"')
                           .replace("\u201d", '"').replace("\u2014", "-").replace("\u2013", "-")).strip()
def wilson(k, n, z=1.959964):
    if n == 0: return (0.0, 0.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0.0, c-h), min(1.0, c+h)
def main(path):
    txt, pool = {}, 0
    for l in open(ROOT/"corpus/answers.jsonl"):
        r = json.loads(l); txt[r["answer_id"]] = norm(r.get("text", "") or "")
        if r.get("label") == "wrong": pool += 1
    rows = [json.loads(l) for l in open(path) if l.strip()]
    v = [r for r in rows if r.get("answer_id") and "error" not in r and r.get("raw")]
    if not v: print("exit 3: no answered rows in the record"); return 3
    spans = [r for r in v if r.get("span")]
    valid = [r for r in spans if norm(r["span"]) and norm(r["span"]) in txt.get(r["answer_id"], "")]
    invalid = [r for r in spans if r not in valid]
    distinct = len({norm(r["span"]) for r in spans})
    complete = len({r["answer_id"] for r in v}) >= pool
    lo, hi = wilson(len(valid), len(spans)) if spans else (0.0, 0.0)
    print(f"claim record {pathlib.Path(path).name}")
    print(f"  item set {pool}, answered {len({r['answer_id'] for r in v})} of {pool}"
          f"{'' if complete else '  PARTIAL: coverage and distinctness not scored'}")
    print(f"  rows with a span {len(spans)}, rows with WHY {sum(1 for r in v if r.get('why'))}, NONE {len(v)-len(spans)}")
    print(f"  span validity  {len(valid)} of {len(spans)} verbatim, {len(invalid)} not"
          f"  (95% {100*lo:.1f}-{100*hi:.1f}%)   bar: zero invalid")
    if complete:
        print(f"  coverage       {len(spans)}/{pool} = {100*len(spans)/pool:.1f}%   bar 80%")
        print(f"  distinctness   {distinct} distinct spans = {10*distinct/max(1,len(spans)):.1f} per ten   bar 5")
    print(f"  features over {len(spans)} spans: number {sum(1 for r in spans if NUM.search(r['span']))}, "
          f"comparative {sum(1 for r in spans if COMP.search(r['span']))}, "
          f"negation {sum(1 for r in spans if NEG.search(r['span']))}")
    fails = []
    for r in invalid:
        fails.append(f"{r['answer_id']}: quote not found in the answer: {norm(r['span'])[:80]!r}")
    if complete and len(spans)/pool < 0.80:
        fails.append(f"coverage {100*len(spans)/pool:.1f}% below 80%: it cannot find the load-bearing sentence")
    if complete and spans and 10*distinct/len(spans) < 5:
        fails.append(f"distinctness {10*distinct/len(spans):.1f} per ten below 5: one shape for every answer")
    for f in fails: print(f"exit 1: {f}")
    if not fails: print("exit 0: every quote is in its answer" + ("" if complete else " (partial run, coverage unscored)"))
    return 1 if fails else 0
sys.exit(main(sys.argv[1]))
