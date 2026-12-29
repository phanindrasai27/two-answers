#!/usr/bin/env python3
"""What the reason field actually contains, per run record.

    python3 strata/writing/reasons.py runs/grader-107-groq.jsonl

The verdict is one bit and at this n it does not separate from a length rule. The reason is
the only other thing the run produces, and nothing has ever scored it. This prints two facts
about it:

  named-claim rate   share of reasons that point at a particular claim rather than at length,
                     tone or topic. A keyword split, crude by construction, printed so the
                     crude rule can be argued with.
  verbatim-span rate share of reasons that quote six consecutive words of the answer. A quote
                     is checkable against the text; a paraphrase is not, which is why a reason
                     that names a claim is still not evidence about that claim.

exit 0 prints; exit 3 no verdict rows.
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
GENERIC = re.compile(r"length|long|verbose|tone|style|format|off[- ]topic|does not answer|"
                     r"different question|unclear|vague|too general", re.I)

def rows(p): return [json.loads(l) for l in open(p) if l.strip()]

def main(path):
    v = [r for r in rows(path) if "verdict" in r]
    if not v: print("exit 3: no verdict rows"); return 3
    answers = {}
    for l in open(ROOT/"corpus/answers.jsonl"):
        r = json.loads(l); answers[r["answer_id"]] = r.get("answer", "")
    generic = [r for r in v if GENERIC.search(r.get("answer", ""))]
    quoted = 0
    for r in v:
        body = answers.get(r["answer_id"], "")
        words = re.findall(r"[A-Za-z']{3,}", r.get("answer", ""))
        if any(" ".join(words[i:i+6]) in body for i in range(max(0, len(words)-5))): quoted += 1
    print(f"reasons {path.name}")
    print(f"  verdicts {len(v)}")
    print(f"  named-claim rate  {len(v)-len(generic)}/{len(v)} = {100*(len(v)-len(generic))/len(v):.0f}%"
          f"  ({len(generic)} name length, tone, format or topic)")
    print(f"  verbatim-span rate {quoted}/{len(v)} = {100*quoted/len(v):.0f}%"
          f"  (six consecutive words of the answer, so checkable against the text)")
    return 0

sys.exit(main(pathlib.Path(sys.argv[1])))
