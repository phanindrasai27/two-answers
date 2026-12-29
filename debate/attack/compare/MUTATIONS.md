# The pass branch, seen to pass - and the clauses that cannot be told apart

29 December 2026. Issue #4: no checker in the tree could clear the bar, so nobody could tell a bar
that is hard from one that cannot be cleared.

`bin/composite.py` clears it. It scores each answer on characters and digits and picks the higher
score as the one less likely to mislead.

    python3 debate/attack/compare/paired.py --checker debate/attack/compare/bin/composite.py

    real arm: 23/32 = 71.9% (95% 54.6 to 84.4), consistent across the swap 32/32
    null arm: 15/31 = 48.4% (95% 32.0 to 65.2), consistent across the swap 31/31
    baseline: the length rule, real arm 62.5%
    GREEN

**It is fitted, and the fitted number is not the interesting one.** The weights came from a grid
search over these same 32 pairs. The same search run on the first 16 pairs and applied to the other
16 scores 9 of 16. So the pass branch is reachable, and reachable by a rule that was chosen with the
answer in view - which is a fact about the bar, not about the checker.

## The mutants

    python3 debate/attack/compare/mutations.py

    composite.py     the checker designed to pass                         GREEN -
    mut-bar.py       the length rule: it is the bar                       RED  real accuracy 62.5% is not above the length rule's 62.5%
    mut-weak.py      a weak reader: no lower bound above chance           RED  real accuracy 62.5% is not above the length rule's 62.5%
    mut-null.py      always the second answer: nothing to read on null    RED  null arm 100.0% differs from chance
    mut-swap.py      always the first answer: cannot survive the swap     RED  real accuracy 0.0% is not above the length rule's 62.5%

Every mutant is caught. **No mutant is caught by the clause it was built to test, and removing that
clause never lets it through:**

    mut-bar.py   --disable bar    -> RED  real lower bound 45.3% not above chance
    mut-weak.py  --disable lower  -> RED  real accuracy 62.5% is not above the length rule's 62.5%
    mut-null.py  --disable null   -> RED  consistent across the swap only 0/32
    mut-swap.py  --disable swap   -> RED  real accuracy 0.0% is not above the length rule's 62.5%

That is the finding, and it is the answer to #4 rather than a footnote to it. Each mutant is broken
in more than one way at once, so each is caught twice, so no clause can be shown to be doing the
work on its own. The bar and the lower-bound clause catch the same checkers at n=32, because 62.5
percent of 32 has a lower bound of 45.3: any checker at or below the bar fails both. The null clause
and the swap clause catch the same checkers, because the only way to be inconsistent across the swap
is to read position, and a checker that reads position is wrong about everything else too.

So the file has one clause's worth of independent signal, not four. Either it says that, or it grows
to enough pairs that a checker can be wrong in one way at a time - 32 pairs cannot produce one.
