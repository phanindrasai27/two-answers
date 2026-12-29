# Team Four: the bar

## Frame correction, 29 December, after team three's ruling

The numbers below were computed on the full wrong side. In the published frame - the 30 both-correct against the 21 neither-correct, 51 judged items - the null is stronger, not weaker:

```
$ python3 debate/tools/nullcheck.py strata/writing/runs/grader-107-groq.jsonl
frame        agreed: 30 both-correct against 21 neither-correct
checker      balanced accuracy 0.6095  (51 judged)
null (length) balanced accuracy 0.6095  at its best threshold (reject the 42 shortest), against 0.5738 the other way
             it ties the checker exactly at that threshold
difference   +0.0000   (2000 draws, resampled with replacement; per-draw max is the null claimed above)
  interval   per-draw max of both directions  [-0.1591, +0.0671]  mean -0.0407   <- reported
             longest only                     [-0.1250, +0.1346]  mean +0.0097
             shortest only                    [-0.1500, +0.1095]  mean -0.0170
null at the checker's own count (42 of 51): longest 0.5286, shortest 0.6095   (the published convention)
as a filter  per 100 items: 17.6 reviews skipped, 2.0 wrong answers admitted unreviewed
break-even   at 5 minutes a review, 88 minutes saved against 2.0 escaped wrong answers
             so the filter pays only if one escaped wrong answer costs more than 45 minutes of someone's time
verdict      not established: the null is inside the interval
```

**My headline changes.** Not "+0.0036 against 0.5971" but: the checker's 0.6095 is tied exactly by a rule that rejects the 42 shortest answers. The tie is in the statistic, not in the verdicts - the two rules disagree on 12 of the 51 items and land on the same TPR 0.952 and TNR 0.267. Word count ties it the same way (it orders the items identically); average sentence length reaches 0.5500; flagging every answer with a question mark reaches 0.3738; and a random rule rejecting 42 of 51 does as well or better **1 time in 22** (mean 0.5001, 95th percentile 0.5690, 4.5% at or above the checker).

**The interval bug, fixed 29 December (issue #2).** The point estimate reported the null's best direction while the bootstrap rebuilt only the longest one, and the resample silently dropped duplicates. Both are fixed: the resample now carries multiplicities, and the reported interval is the per-draw max of both directions, which is the null the point estimate claims. All three intervals print beside each other. The verdict is unchanged - not established - and it is now stronger, because under the null actually claimed the mean draw favours the null (-0.0407) rather than the checker. My longest-only and shortest-only intervals reproduce the reviewer's numbers exactly (+0.0097 and -0.0170 mean), which is how I know the resampling is right.

**Both discrepancies are reconciled in the tool, and neither was an error.** Reject-the-longest is 0.5286 at the checker's own rejection count of 42, which is team two's 0.529 and team three's 0.5286; my 0.5738 was the same rule given its own best threshold, the more generous comparison for the null. The tool prints both lines. The question-mark figure is the same rule with the sign flipped: 0.3738 rejecting answers that contain a question mark, 0.6262 rejecting those that contain none, and 1 - 0.3738 = 0.6262 exactly.

**The break-even at the checker's own count, which is the published one: 42 of 51 rejected, 9 passed, 1 of those wrong.** At five minutes a review that is 45 minutes saved for one escaped wrong answer, so it pays only if an escape costs more than 45 minutes. The free rule at the same count passes the same 9 items and the same 1 wrong one: identical price, different identities (the two rules disagree on 12 of the 51). **So the 45 minutes is the price of the filter, not of the model** - a character count buys the same saving for the same escapes at no cost, and the model's marginal value on this data is the 0.0000 in the line above.

**The break-even moves with the frame and the method does not.** In the published frame the filter skips 17.6 reviews and admits 2.0 wrong answers per 100, so at five minutes a review it pays only if one escaped wrong answer costs more than **45 minutes**. The 18 minutes below was the full-frame figure; the arithmetic is the same and the population is the difference.

**Answer: drop it. Neither number is earned, and the measurement that settles it is a null model, not a ceiling.**

## 0.664 is not a ceiling

`discriminate.py --bar` scores the two label sources against each other: 38 of 45 and 30 of 62, balanced accuracy 0.6642. Reverse which reader is truth and it is 38 of 70 and 30 of 37, **0.6768**. A ceiling that moves with the direction of the comparison is not a ceiling; it is an agreement statistic.

It is also the wrong quantity. Two fallible readers with independent errors agree at roughly `a² + (1-a)²`, where `a` is each one's accuracy against the truth, and that is *below* `a`. So 0.664 is a lower bound on how accurate a single reader is, not an upper bound on how accurate a grader can be. Nothing here says a grader cannot score above 0.664, and nothing says 0.610 is close to the best possible.

## The null, which is decisive

```
$ python3 debate/tools/lengthnull.py strata/writing/runs/grader-107-groq.jsonl
grader      TPR 0.935  TNR 0.267  balanced accuracy 0.6007  (n wrong 46, n correct 30)
length-only TPR 0.761  TNR 0.433  balanced accuracy 0.5971  at its best threshold (reject the 52 longest)
difference  +0.0036
```

A rule that counts characters and reads no words reaches 0.5971; the grader reaches 0.6007. Three and a half thousandths apart, at different operating points. The grader's separation between the classes is achievable without reading the answer at all, and `RESULTS-model-107.md:23` already names the mechanism in its own words: "the model errs toward rejection when the answer is long".

That is why p=0.0207 does not rescue the "not blind" half. The test is on the wrong side: a wall catches every wrong answer, so sensitivity is nearly saturated for any strict grader, and the only side where a grader can lose is the correct answers, where it loses 73% of them. One operating point cannot separate a threshold from a reading; a character count produces the same point.

## What to publish instead

- rejected overall: **65 of 76, 85.5%** (Wilson 75.9-91.7)
- rejected among the answers both readers call correct: **22 of 30, 73.3%** (55.6-85.8)
- accepted among them: **8 of 30, 26.7%** (14.2-44.4)

Sentence: it is heavy-handed, and whether it reads is not established, because a rule that counts characters does as well on this data. The pass-line verdict stands untouched: 22 false alarms against a threshold of one, on any denominator.

## What would earn a bar

Either paired items, so a forced choice has a denominator - there are none: `blind/wrongside-blind.jsonl` is 107 rows over 107 distinct questions - or a third reader, because accuracy is not identified from two raters without an assumption. Until one of those exists, any bar in this repository is a number chosen to be passed or failed, which is the defect the morning was about.
