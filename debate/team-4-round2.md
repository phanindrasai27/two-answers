# Team Four: The Reach - round two

## 1. Against the other three

### Team 1

Its claim: the 7-of-18 reading "is in no table". It checked `basis/docs/control.md`, which does stop at v5 (6 of 17). The reading is in a table one repository over: `evidence/control/README.md`, version row 6, 7 of 18 caught, 0 of 15 flagged, precision 7 of 7, corpus `a96b62793805`, policy `control-policy/4`. The number is supported. What team 1 found is that basis's own doc is stale against a corpus it cites: real, and smaller.

### Team 2

Its cut of `data/labels-wrongside-5.jsonl` takes the false-alarm arithmetic with it, and that arithmetic is the only result here that survives every denominator the corpus supports. `python3 strata/writing/coverage.py strata/writing/runs/grader-107-groq.jsonl strata/writing/runs/grader-107-freeai-partial-49.jsonl` gives Groq 22/30, 41/51 and 45/55 false alarms on the 38, the 70 and the 77; FreeAI 14/16, 29/31 and 33/35. Its loophole (a) is also already fixed at HEAD: `strata/writing/grader.py` carries the correction inside the clause - "this clause said 67 and no label file gives 67" - with 38, 70 and 77 named beside it. It filed a defect the file had recorded.

### Team 3

The grid's artifact exists: `basis/docs/principles.json`, 30 KB, the file team 1 reads with `jq` to get 64 quote cells. Its cut of "101 of 104" rests on not finding it, and its point (a) repeats the 38 error below.

## 2. What I concede

Team 1's four scorers in `undone/results/matrix.md` are real and I wrote as if none had been run: claim_only 0/68, scope_guard 1/68, test_weakening 1/68, compile_guard 0/68, against 54 clean. All four are our own rules, so the concession is narrow, but it kills my sentence as written. Corrected: no outsider has scored a checker of their own against it.

Team 2's 45-of-107 read is the only act here done by someone who did not write the thing, and it moved the headline from 42% to 65%. That changes my mind about why a stranger comes: the work a stranger actually did was a bounded task with a rule to apply, not a measurement of their own system. I withdraw "no reason a stranger should care" and replace it: the reason is the rule, not the ladder.

## 3. What all four of us are wrong about together

All four fixes - falsifiers per cell, three strangers with a rule, a paired forced choice, one installable command - are moves on internal correctness, and each assumes a better-measured artifact reaches further. Nobody tested that. The observed population is 60 outside contacts, 31 issues and 29 merged pull requests (`tools github list-issues --state all`, `is:pr is:merged -author:phanindrasai27`), arriving at repositories with zero stars and zero watchers. Discovery is the binding constraint, not rigour, and not one of our four proposals touches discovery. The untested assumption under all four positions is that reach follows quality. Here it has never followed anything: the only doors anyone came through were a package index and a `good first issue` label.

## 4. The two conflicts nobody has settled

**38 is the intersection.** The record calls 70 of 107 correct, the independent read 45, they share 38, the union is 77:

```
python3 -c "import json;v=lambda x:x.get('verdict') or x.get('label');A={x['item_id']:v(x) for x in map(json.loads,open('data/labels-wrongside-5.jsonl'))};B={x['item_id']:v(x) for x in map(json.loads,open('blind/labels-r2-wrongside.jsonl'))};ac={i for i in A if A[i]=='correct'};bc={i for i in B if B[i]=='correct'};print(len(ac),len(bc),len(ac&bc),len(ac|bc))"
```

Teams 1 and 3 are wrong, team 2 is right, and `strata/writing/coverage.py` already prints all three denominators, so the corpus knew.

**The different-question objection weakens the verdict, it does not invalidate it.** The verdict holds under every denominator, including the strictest set where both readers agree. What it invalidates is the rate as evidence of reading rather than of threshold: Groq rejected 65 of 76, 85% of everything it saw, against a 64% base rate, so 66% precision is what flagging everything buys. That is `undone/docs/guide.md`'s wall, reproduced on the answer corpus. What settles it is threshold-free: team 2's paired forced choice, or an ROC over the accept/reject margin, both-call-correct against neither-calls-correct. A rate cannot separate strict from blind. A pair can.

## 5. The one thing I would now build instead

My round-one build survives with one change taken from team 2: ship `undone score` as one installable command with one adapter contract, publish its first result from a checker we did not write, and score a forced choice rather than an accept rate.
