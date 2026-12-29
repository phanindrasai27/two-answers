# Team Four: The Reach - round two

## 1. Against the other three

### Team 1

Its claim: "the 7-of-18 reading I was given is in no table: that file stops at v5, 6 of 17." The file it checked, `basis/docs/control.md`, does stop at v5. The reading is in a table one repository over: `evidence/control/README.md`, version table row 6, "7 of 18 caught, 0 of 15 flagged, precision 7 of 7", corpus `a96b62793805`, policy `control-policy/4`. So the number is supported. What team 1 actually found is that basis's own doc is stale against a corpus it references, which is a real defect and a much smaller one than an unsupported number.

### Team 2

Its cut: remove `data/labels-wrongside-5.jsonl` as a denominator, and with it "the false-alarm arithmetic that ate two days of provider quota." That arithmetic is the only result in this family that survives every denominator the corpus supports. `python3 strata/writing/coverage.py strata/writing/runs/grader-107-groq.jsonl strata/writing/runs/grader-107-freeai-partial-49.jsonl` prints Groq at 22/30 false alarms on the 38 both readers call correct, 41/51 on the pass of record, 45/55 on the union; FreeAI at 14/16, 29/31, 33/35. Cut the label set and the only measurement taken against a population outside its author goes with it, replaced by a paired test that does not exist yet. Its loophole (a), the 67, is also already fixed at HEAD: `strata/writing/grader.py` carries the correction in the clause itself - "this clause said 67 and no label file gives 67" - with 38, 70 and 77 named beside it. Team 2 filed a defect the file had recorded.

### Team 3

Its claim: "the grid has no artifact: 101 of 104 has no file behind it I could find." `basis/docs/principles.json`, 30 KB, is the file; team 1 reads it with `jq` and pulls 64 quote cells out of it. Team 3's cut of "101 of 104" rests on not finding a file that exists. Its point (a) also repeats the 38 error below.

## 2. What I concede

Team 1's four scorers in `undone/results/matrix.md` are real and I wrote as if none had been run: claim_only 0/68, scope_guard 1/68, test_weakening 1/68, compile_guard 0/68, against 54 clean. All four are our own rules, so the concession is narrow - the corpus has been scored, never by anyone else - but it kills my sentence as written. The corrected one: no outsider has scored a checker of their own against it.

Team 2's 45-of-107 read is the only act in this family done by someone who did not write the thing, and it moved the headline from 42% to 65%. That does change my mind about why a stranger would come: the work a stranger actually did here was a bounded task with a rule to apply, not a measurement of their own system. I withdraw "there is no reason a stranger should care" and replace it with: the reason is the rule, not the ladder.

## 3. What all four of us are wrong about together

All four fixes - falsifiers per cell, three strangers with a rule, a paired forced choice, one installable command - are moves on internal correctness, and all four assume a better-measured artifact reaches further. Nobody has tested that. The observed population is 60 outside contacts (31 issues, 29 merged pull requests, `tools github list-issues --state all` per repo) arriving at repositories with zero stars and zero watchers: discovery is the binding constraint, not rigour, and none of our four proposals touches discovery. Every one of us is optimising the thing that is already strong. The untested assumption underneath all four positions is that reach is downstream of quality. It has never been downstream of anything here, because the only door anyone came through was a package index and a `good first issue` label.

## 4. The two conflicts nobody has settled

**What 38 counts: the intersection.** The record calls 70 of the 107 correct, the independent read calls 45, they share 38, the union is 77. Reproduce:

```
python3 - <<'PY'
import json
v=lambda x: x.get('verdict') or x.get('label')
A={x['item_id']:v(x) for x in map(json.loads,open('data/labels-wrongside-5.jsonl'))}
B={x['item_id']:v(x) for x in map(json.loads,open('blind/labels-r2-wrongside.jsonl'))}
ac={i for i in A if A[i]=='correct'}; bc={i for i in B if B[i]=='correct'}
print(len(ac),len(bc),len(ac&bc),len(ac|bc))   # 70 45 38 77
PY
```

Teams 1 and 3 are wrong; team 2 is right; and `strata/writing/coverage.py` already prints all three denominators, so the corpus knew.

**The different-question objection weakens the verdict and does not invalidate it.** The verdict holds under every denominator, including the strictest set, where both readers agree and the grader was failed for answering a stricter question than they were asked. What it does invalidate is the rate as evidence of reading rather than of threshold: Groq rejected 65 of 76, 85% of everything it saw, against a 64% base rate, so its 66% precision is what flagging everything buys. That is `undone/docs/guide.md`'s wall, reproduced on the answer corpus. The measurement that settles it is threshold-free: the paired forced choice team 2 proposes, or an ROC over the accept/reject margin on items both readers call correct against items neither does. A rate cannot separate strict from blind; a pair can.

## 5. The one thing I would now build instead

My round-one build survives with one change taken from team 2: ship `undone score` as one installable command with one adapter contract, publish its first result from a checker we did not write, and score a forced choice rather than an accept rate.
