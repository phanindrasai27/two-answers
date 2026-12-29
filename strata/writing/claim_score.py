#!/usr/bin/env python3
"""Score a claim record: did the model quote the text, and how often did it find anything.

    python3 strata/writing/claim_score.py runs/claim-groq.jsonl

Three numbers and three counts, no labels used and none needed:

  span validity   share of returned quotes that are verbatim substrings of the answer after
                  whitespace normalisation. A rule that reads no words returns no quote, so a
                  cheap null scores zero here by construction.
  coverage        share of the 107 that yield a sentence at all.
  distinctness    distinct spans per ten answers; a template returned for every answer scores low.

  and, over the spans: how many contain a number, a comparative, or a negation. A count, not a
  score: it says what the quoted sentences are made of.

Fails if validity < 99%, coverage < 80%, or distinctness < 5 per ten. exit 1 on a fail, 0 otherwise.
"""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
NUM = re.compile(r"\d")
COMP = re.compile(r"\b(more|less|fewer|higher|lower|better|worse|best|worst|cheapest|most|least|"
                  r"greater|smaller|larger|than|faster|slower|longer|shorter)\b", re.I)
NEG = re.compile(r"\b(not|no|never|none|cannot|can't|don't|doesn't|isn't|aren't|won't|without|"
                 r"nothing|nobody|neither|nor)\b|n't\b", re.I)
def norm(s): return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u201c", '"')
                           .replace("\u201d", '"').replace("\u2014", "-").replace("\u2013", "-")).strip()
def main(path):
    txt, pool = {}, 0
    for l in open(ROOT/"corpus/answers.jsonl"):
        r = json.loads(l); txt[r["answer_id"]] = norm(r.get("text", "") or "")
        if r.get("label") == "wrong": pool += 1
    v = [r for r in (json.loads(l) for l in open(path) if l.strip()) if "answer_id" in r and "error" not in r]
    n = pool
    spans = [r for r in v if r.get("span")]
    valid = [r for r in spans if norm(r["span"]) and norm(r["span"]) in txt.get(r["answer_id"], "")]
    validity = len(valid)/len(spans) if spans else 0.0
    coverage = len(spans)/n
    distinct = len({norm(r["span"]) for r in spans})
    print(f"claim record {pathlib.Path(path).name}")
    print(f"  item set {n}, rows {len(v)}, rows with a span {len(spans)}, rows with WHY {sum(1 for r in v if r.get('why'))}")
    print(f"  span validity  {len(valid)}/{len(spans)} = {100*validity:.1f}%   bar 99%")
    print(f"  coverage       {len(spans)}/{n} = {100*coverage:.1f}%   bar 80%")
    print(f"  distinctness   {distinct} distinct spans in {len(spans)} = {10*distinct/max(1,len(spans)):.1f} per ten   bar 5")
    print(f"  features over {len(spans)} spans: number {sum(1 for r in spans if NUM.search(r['span']))}, "
          f"comparative {sum(1 for r in spans if COMP.search(r['span']))}, "
          f"negation {sum(1 for r in spans if NEG.search(r['span']))}")
    fails = []
    if spans and validity < 0.99: fails.append(f"span validity {100*validity:.1f}% below 99%: the model or the harness is fabricating a quote")
    if coverage < 0.80: fails.append(f"coverage {100*coverage:.1f}% below 80%: it cannot find the load-bearing sentence")
    if spans and 10*distinct/len(spans) < 5: fails.append(f"distinctness {10*distinct/len(spans):.1f} per ten below 5: one shape for every answer")
    for f in fails: print(f"exit 1: {f}")
    if not fails: print("exit 0: all three clear")
    return 1 if fails else 0
sys.exit(main(sys.argv[1]))
