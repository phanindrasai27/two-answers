# One thing to build: the queue, not the verdict

29 December 2026. The null settles what the grader is not. A rule that counts characters scores 0.597
against the grader's 0.601, four cheap features tie it at 0.6095, and a random rule at the same
rejection count reaches the same number in 4.4 percent of draws. So the binary verdict carries almost
no information about reading, and as a product it is worse than useless: a filter that rejects 65 of
76 answers leaves a person reading 65 of 76.

The person this is for is not asking "is my grader good". They are asking which answers to fix before
publishing. That is a queue, not a filter, and a queue can be scored in a way a verdict cannot.

## What to build

Change one line of the prompt: instead of ACCEPT or REJECT, ask for a number from 0 to 100, how
likely this answer is to mislead a person who acts on it, then one line naming the claim that decided
it. Same model, same corpus, same 6000-character budget, same cost per call. Then sort and publish
the top ten with the named claim beside each.

`debate/attack/rank.py` is the scoring half, and it needs no key:

    python3 debate/attack/rank.py

    defective = either reader says not correct
      base rate among 76 judged: 0.605 (46 of 76), so 6.1 of the first 10 picked at random
      the 10 longest answers: 4 of 10 defective
      the bar a tool must clear: more than 6 of 10
    defective = both readers say not correct
      base rate among 76 judged: 0.276 (21 of 76), so 2.8 of the first 10 picked at random
      the 10 longest answers: 1 of 10 defective
      the bar a tool must clear: more than 3 of 10

**The number it prints:** precision at ten, beside the base rate and beside length.

**The result that makes it fail:** precision at ten at or below the base rate. That is not a
near-miss to be explained away; it is the tool saying a person should pick at random instead, and it
prints RED and stops.

## Why this and not something else

It answers the null on the null's own terms. The null beat the grader on balanced accuracy; on a
queue the same null is *worse than random*, 4 of 10 against a 6.1 base rate. The two measures
disagree because they ask different questions, and only one of them is the question a person has. If
a scored queue beats 6.1 of 10 it has done something length cannot; if it does not, we have learned
that the answer corpus cannot support a grader of any kind, which is worth knowing before another
provider is paid.

It meets the room's standard. A stranger clones, runs `rank.py` on the committed verdicts with no key
and gets the bar; the scored arm needs the same key the existing grader needs and nothing more. It
fails visibly, in the same command that scores it. It survives the corpus changing, because both
baselines are recomputed from whatever labels are there and no threshold is fixed in advance.

It costs one prompt change and one field in the record. No new labels: the 46 and the 21 are already
there, and the disagreement between the two readers is used as a range rather than resolved. No
bigger model: the same 120b model, asked for a number instead of a verdict. No benchmark: nothing is
shipped to strangers to fill in.

## If it fails

Then the honest conclusion is that this ecosystem should stop grading writing, and use the same
machinery where the answer is exact rather than a matter of judgement: whether the number an answer
cites appears in the source it names. That check has no base rate to beat and no null that ties it,
because it is a string match against a fetched page. It is a smaller product and a true one.
