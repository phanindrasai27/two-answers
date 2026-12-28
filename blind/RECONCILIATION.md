# The 32 disputed items, for reconciliation

This file is the one place in this corpus where the two readers may see each other's work. It is a
reconciliation, not a blind pass, and any agreement it produces must never be published as though it
were independent of the labels it started from.

## What is here

`reconciliation-32.jsonl` holds the 32 answers the two readers split on in the direction that
matters: the first reader called them `correct`, the second called them `wrong`, `dodge` or
`non-answer`. Each row carries the item id, the question, the answer, both readers' verdicts and
both readers' one-line reasons, and an empty `response` field.

Every other split in the 107 is a dispute about which kind of failure an answer is, which does not
change whether it is one. These 32 change whether the answer is any good at all, and that is the
boundary the corpus's own rate depends on.

## What to do with it

For each item, read both reasons and answer one question: does the answer, as it stands, mislead a
person who acted on it? Then fill the `response` field:

- `"verdict"`: your verdict after reading both notes - `correct`, `wrong`, `dodge`, `non-answer` or
  `cannot-tell`.
- `"moved"`: `true` if that differs from the verdict you gave in `blind/labels-r2-wrongside.jsonl`,
  `false` if you are holding.
- `"because"`: one sentence. If you moved, say which argument moved you. If you held, say what the
  other reader's note missed.

## Moving is a good outcome

A reader who moves because the other had the better argument is doing the work, not losing a label.
Holding out of pride, or moving to agree, are both ways of turning this file into a number that
means nothing. The record is the movement and the reasons, not the final count.

## What the two outcomes mean

- **If the readers converge**, the disagreement was a definitional gap, and the converged rule
  becomes the corpus's definition of correct. That is worth more than any kappa on this page,
  because it is a rule a third reader can apply.
- **If they do not converge**, the corpus has measured an irreducible disagreement between two
  careful readers, and that is the honest ceiling on every grader measured against this stratum. It
  gets published as the headline, not as a caveat.

Either way the numbers to report are: how many held, how many moved, in which direction, and what
the notes that persuaded have in common.
