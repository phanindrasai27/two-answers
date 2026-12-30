# The comparison's model arm: the bar, written before the run

30 December 2026, written and committed before `pairs_run.py` asked a provider anything. Nothing in
the comparison changes here: the pairs, the prompt in `bin/model.py`, the two orders per pair, the
scoring in `score_log.py` and the bar are all as the folder already had them. The only thing this
file adds is the sentence a result needs in order to be a result rather than an observation.

## What is being run

Groq `openai/gpt-oss-20b` (the model `bin/model.py` names by default), temperature 0, `max_tokens`
150, one forced choice per (pair, order): 32 real pairs asked twice and 31 null pairs asked twice,
**126 calls**. The real arm is a downvoted answer against a community-accepted one on the same
question; the null arm is two community-accepted answers, so anything a checker scores there is
length or position. The length rule scores **62.5% on the real arm** (20 of 32, 95% 45.3-77.1) and
**61.3% on the null** (19 of 31), and that is the bar.

## The four clauses, unchanged

1. **Beat the length rule on the real arm:** above 62.5%, not equal to it.
2. **Lower bound clears chance:** the 95% lower bound of real-arm accuracy above 50%.
3. **Consistent across the swap:** the same verdict both ways round on the pairs where it can be
   checked - a checker that reads position flips with it.
4. **Real and null more than 10 points apart:** a checker that scores as well on two fine answers as
   on a fine-and-a-wrong one is reading length, not claims.

All four, or it fails. This is the same bar the folder was built around and it has not moved since
it was written.

## What each outcome will mean, written now

**If it clears all four**, that is the first thing in this ecosystem a model has done that a cheap
rule could not: the forced-choice comparison is the one place where a claim-reading model has an
advantage a character count cannot have, and clearing the bar there says the advantage is real and
measurable. It would not say the model is a good absolute judge - `strata/writing/RESULTS-model-107.md`
shows the same family of model rejecting most of what careful readers accept - it would say that
asking which of two answers is more likely to mislead is a question a model can answer better than
length can.

**If it fails any clause**, the comparison's own conclusion is that **a model is not the instrument**
for this corpus, and the arithmetic checks are the whole of what can be said about it. That is a
finding, not a gap: the folder would then hold a measured bar, two arms, four free rules that clear
or fail it, and a model that did not - which is a complete answer to "can anything judge meaning
here" for the instruments available.

**What it will not be.** A rate without its model and its date - Groq's free tier is a moving target
and the figure is not reproducible without both. A number averaged with the free rules. A result
described as the grader working. And nothing is tuned after the fact: the prompt shape, the pairs,
the orders and the scoring are as committed, and if it fails it fails.

## The limit that applies whatever it says

126 forced choices on 63 pairs is a small sample, and the intervals will be wide. A model that
clears the bar by a point has cleared it on this corpus and not on corpora in general; a model that
misses by a point has missed it here. The interval is printed beside every rate and it is the thing
to read.
