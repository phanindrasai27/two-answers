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

## The real arm: 6 of 32, below chance, and it fails three clauses outright

30 December 2026, 09:13 to 09:23. Groq `openai/gpt-oss-20b`, the prompt and the pairs as committed,
64 calls for the real arm (32 pairs, both orders), pace 4. Log: `/tmp/pairs-real-20b.jsonl`,
reproduced by `pairs_run.py --arm real`.

| measure | model | length rule |
|---|---|---|
| real-arm accuracy (picks the reader-correct answer both ways) | **6 of 32 = 18.8% (95% 8.9-35.3)** | 20 of 32 = 62.5% (45.3-77.1) |
| consistent across the swap (same underlying answer both ways) | 24 of 32 | 32 of 32 |
| picked the answer shown first | 25 of 32 | 12 of 32 |
| picked the longer answer | 9 of 32 | 32 of 32 |

**Clause by clause.** 1. Beat 62.5% on the real arm: **18.8%, fails**, and it fails by being *below*
chance rather than merely short of the bar. 2. Lower bound above chance: **8.9%, fails**. 3.
Consistent across the swap: **24 of 32, fails** - seven pairs it answered A in both orders and one it
answered B in both, which is what a position reader looks like. 4. Real and null more than 10 points
apart: the null arm has no correct letter, so this clause is not computable as an accuracy gap for
any checker; the folder's tooling prints the null arm's rates only, and those are reported beside
this when the arm finishes.

**What it means, against the sentence written before the run.** A model is not the instrument for
this corpus. On 32 real pairs it identified the reader-correct answer 6 times, and its errors are
not random: it picked whichever answer was shown first 25 times out of 32, which is the same
failure mode the null arm was built to catch and worse than the position rule the folder already
measured. The arithmetic checks are the whole of what can be said about this corpus with the
instruments available.

**Model and date, because a figure without them is not reproducible:** Groq `openai/gpt-oss-20b`,
30 December 2026, free tier. The arm stopped after 64 calls on the real side because the model's
free tier reports `requests per day (RPD): Limit 100, Used 100`; the null arm resumes when the
window reopens and is reported separately.

## The null arm: unfinished at 16 of 62 calls, for quota, and it is not a result

30 December 2026, 09:23 to 10:13. Same model, same prompt, same parameters, the 31 null pairs asked
in both orders. **16 of the 62 calls are logged**, in
`debate/attack/compare/pairs-null-20b-partial-16.jsonl`, reproduced by resuming
`pairs_run.py --arm null` against the same log. Pairs `w-004` through `w-025`, both orders each.

**Why it stopped.** Groq's free tier for `openai/gpt-oss-20b` reports
`requests per day (RPD): Limit 100, Used 100` and refuses the rest. The same 429 body, with the same
"try again in 14m24s" and no countdown in it, came back at 09:28, 09:48 and 10:15:44; a direct
request with a null-arm payload at 10:37:35 returned it again. The real arm's 64 calls plus 16 here
is 80 of the 100, so the counter is a rolling one rather than a wall that clears at a fixed hour: a
single request at 10:33:22 did return 200 before the next one was refused. Nothing about that trickle
is enough to finish 46 calls.

**What is not happening.** No fewer items, no other model, no other provider, no retuning. Each of
those would change what the arm is and make its numbers incomparable with the 6 of 32 above.

**The state of the clause 4 question.** Real and null more than 10 points apart cannot be computed
as an accuracy gap on either arm, because the null pairs have no correct letter; what the null arm
yields is the position and length profile on the same 32 pairs. That profile is the reason to finish
it: it separates "tracks position" from "tracks the fine distinction". The next attempt is 31
December 2026 at 05:35 IST, after the reset that let the 31 bare-verdict items run at 05:30 this
morning. If it finishes, its rates go in below this paragraph as an addition, and nothing above it
changes. If it does not, this paragraph is the record.
