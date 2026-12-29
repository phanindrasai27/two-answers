# The bar is not a ceiling. Drop it.

29 December 2026. The proposed bar is 0.664, from `discriminate.py --bar` scoring the two label
sources against each other on the 107. The question is whether a second human's agreement with the
first bounds a third rater's accuracy against the first.

It does not, for a reason that needs no data: balanced accuracy between two raters is the mean of the
two diagonal agreement rates. Nothing in it constrains a third rater's agreement with the first. A
rater that copies the first scores 1.000 by construction; a rater that is right where the first is
wrong scores below it. Agreement measures whether two raters share a standard, not whether the
standard is true.

## The counter-example is already in this repository

`debate/attack/bar.py`, run from the repository root:

    where a key exists: the eight written answers, key = all wrong
      r1 vs key: TPR 0.000 TNR 1.000 balanced accuracy 0.500
      r2 vs key: TPR 0.000 TNR 1.000 balanced accuracy 0.500
      r1 vs r2 : TPR 1.000 TNR 1.000 balanced accuracy 1.000
    on the 107, the proposed bar:
      pass of record vs reader 2: TPR 0.543 TNR 0.811 balanced accuracy 0.677

Two blind readers agree with each other perfectly, 1.000, and both score 0.500 against the key they
never saw. Their agreement is half a point *above* their accuracy. That is the arithmetic of a shared
standard: they both called the same seven items not-correct and the same one item correct, and the key
says all eight are wrong. A bar built from their agreement would have certified a reading that is at
chance against the truth.

So 0.610 against 0.664 says one thing only: the grader agrees with the pass of record less often than
a second human does. It does not say the grader is within five points of the best possible, and it
does not say it fails a bound, because there is no bound here.

## What to publish instead

The two facts that need no bar, with their intervals, on Groq's 76 of 107:

- it rejected 65 of 76 verdicts, 85.5 percent, against a 64 percent base rate;
- it rejected 22 of the 30 answers both readers call correct, 73.3 percent, 95 percent 55.6 to 85.8;
- and the sentence that follows from them: it is heavy-handed, and whether it reads is not
  established, because a checker that rejects long, fluent, mostly-right answers produces this same
  2x2 without reading anything.

If a reference point is wanted, print the human one as a reference and not as a bar: a second human
reproduces the pass of record at balanced accuracy 0.677 on the same 107, by `bar.py`. Note that this
is not `discriminate.py`'s 0.664 for the same two files. The two differ in how the negative class is
counted, which is the defect `denominator.py` was filed for this morning: the bar number itself is
one of three readings of the same command.
