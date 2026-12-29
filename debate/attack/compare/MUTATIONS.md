# The pass branch, seen to pass, and five clauses measured one at a time

29 December 2026. Issue #4 asked for a checker that clears the bar and mutations that make its pass
mean something. Issue #5 corrected two things in the first answer: the overlap claim was too broad,
and the matrix counted four clauses where `paired.py` has five.

## The pass branch

`bin/composite.py` scores each answer on characters and digits and picks the higher score.

    python3 debate/attack/compare/paired.py --checker debate/attack/compare/bin/composite.py

    real arm: 23/32 = 71.9% (95% 54.6 to 84.4), consistent across the swap 32/32
    null arm: 15/31 = 48.4% (95% 32.0 to 65.2), consistent across the swap 31/31
    GREEN

It is fitted, and the fitted number is not the interesting one: the weights came from a grid search
over these same 32 pairs, and the same search on the first 16 applied to the other 16 scores 9 of 16.

## Five clauses, six cases

    python3 debate/attack/compare/mutations.py

    composite.py   designed to pass                                   GREEN  -
    near-miss.py   21 of 32: above the bar, below the lower bound     RED    lower; close
    mut-bar.py     the length rule: it is the bar                     RED    bar; lower; close
    mut-weak.py    a weak reader                                      RED    bar; lower; close
    mut-null.py    always the second answer                           RED    null; swap; close
    mut-swap.py    always the first answer                            RED    bar; lower; null; swap; close

`bin/near-miss.py` is the counterexample from issue #5: the length rule flipped on one pair, 21 of
32 = 65.6 percent. **It clears the bar and the bar clause alone lets it through** - the lower-bound
clause is what catches it, at 48.3. So the bar and the lower bound are not the same check; they
overlap heavily in the 62.5 to 68.8 band, and above that band the bar is the looser of the two.

## Removing one clause at a time

    clause removed   escaping cases
    bar              none
    lower            none
    null             none
    swap             none
    close            none

No case escapes when any single clause is removed, because every case is caught by two or more
clauses at once. That is a weaker statement than "the clauses cannot be told apart", which is what
the previous version of this file said and what issue #5 rightly objected to. What the matrix shows
is narrower and defensible: **each clause is sufficient in combination and none is individually
necessary, and the one case built to be caught by a single clause - the near miss - is caught by two.**

The remaining gap is the same as before: to show a clause is necessary you need a case that breaks
exactly one thing. At 32 pairs and five overlapping clauses, a case that clears the bar, sits near
50 on the null, survives the swap and is not within ten points of the null arm, but is wrong in one
other way, does not exist yet.
