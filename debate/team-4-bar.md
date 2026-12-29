# Team Four: the bar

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
