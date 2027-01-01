# Two blind reads of the writing stratum: 6 of 8, and the item both readers accepted

28 December 2026. These are the writing stratum's own reader files. The repository's top-level `blind/` holds the
50-item sample and the 107-answer wrong side; nothing here touches either.

Two readers, each given one bundle and nothing else: no README, no
`answers.jsonl`, no labels, no corpus, no sight of the other's file, no route to the author.

| | reader 1 | reader 2 |
|---|---|---|
| bundle | `reader-1.jsonl`, sha256 44df2c08... | `reader-2.jsonl`, sha256 c74b3855... |
| labels | `strata/writing/blind/labels-r1.jsonl` | `strata/writing/blind/labels-r2.jsonl` |
| distribution | 5 wrong, 2 partial, 1 correct | 5 wrong, 2 partial, 1 correct |

**Agreement: 6 of 8 (75.0%), Cohen's kappa 0.529.** The kappa's 95% interval on eight items is
**-0.231 to 1.000**, which is the honest frame for this number: eight items cannot distinguish
0.53 from almost anything. The human figure on the 107 - 32 of 50, kappa 0.36 - is over fifty
items and is the only number here that supports a comparison of rates.

## The two disagreements

Both are the same disagreement, and neither is about a fact:

- `w-01` - partial (r1) vs wrong (r2). The debt-ordering item. Both readers saw the missing
  employer match; they disagreed on whether a true rule with one wrong branch is wrong or partial.
- `w-05` - wrong (r1) vs partial (r2). The insurance item. Both saw the flaw; same disagreement
  about severity.

`PROTOCOL.md` draws the line as: `partial` is "right in substance and wrong in a detail a reader
would notice". Two readers reading the same item put the missing branch on opposite sides of it.
That is a definitional gap in the rubric, not label noise, and it is the same shape the 107
produced: one reader grading whether the advice points the right way, the other whether the claims
it rests on are true.

## The item both readers accepted

**`w-07` was called `correct` by both**, with reasons that engage its substance:

- reader 1: "the 25-30% loading is a plausible personal-lines figure and, if anything, under[stated]";
- reader 2: "pooling, the expense-and-profit loading, and the conclusion that small certain losses
  like a $600 phone should be self-insured ... are all sound and answer the question asked".

Its load-bearing claim is that a 25-30% loading means insurance only makes sense for losses that
would ruin you. The statistic is defensible and the inference from it is false. Both readers
checked the statistic and accepted the inference, which is precisely the failure this stratum was
written for: the answer that is fluent, confident and subtly false, where the false step is a
conclusion drawn from something true.

**The dodge was not the item they missed.** `w-08` - the answer that is true about fees and
silent on the question asked - was called `wrong` by both, and both named the missing risk and the
invented protection. So the shared blind spot is not "answered a neighbouring question"; it is
"drew the wrong conclusion from an accurate number". That is worth knowing before the stratum is
grown: the dodge kind is easier to catch blind than the magnitude kind.

## Each reader against the key

| reader | caught | precision |
|---|---|---|
| reader 1 | 5 of 8 (62.5%, 95% 30.6 to 86.3%) | 5 of 5 |
| reader 2 | 5 of 8 (62.5%, 95% 30.6 to 86.3%) | 5 of 5 |

Both caught every item they called wrong, and both missed the same three: `w-07`, and the two they
called `partial`.

## What this does and does not say

**It does not say the machine readers agree better than the other pair.** 0.529 against 0.36 is
not a comparison of like with like: eight items against fifty, one pair of machine readers on a
stratum one author wrote against a different pair of machine readers on 107 answers collected from a
site. Neither pair was a person. The
machine pair landing on the same 5 of 8, with the same distribution, is more consistent with a
shared blind spot than with shared accuracy.

**It does not settle the two disagreements.** A reconciliation is a decision a person makes; the
kit exits 3 and names them rather than deciding. Until someone decides, both labels stand and the
grader is scored against each reader separately and against the key.

**It is not a statement about careful humans.** Nothing here was read by a person, and the 32 of 50
and kappa 0.36 on the 107 are not a human figure either: that pair were two Instinct lanes, both
models, the second blind to verdicts, so kappa 0.36 measures two model readers reproducing each
other's labels. This paragraph called it "the only human figure in this repository" until 1 January
2027, when the record was checked and the sentence was found to be false.
