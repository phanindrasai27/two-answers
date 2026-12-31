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

## The clauses: five, not the four this file first stated

Correction, 30 December 2026, filed by the reviewer as issue #15. This section as committed at
`188d8a3` listed four clauses and called them "the same bar the folder was built around". The folder
applies **five**: `paired.py` checks five, and `MUTATIONS.md` records the same count. The missing one
is stated below as clause 5, and the text above it is kept in git history rather than rewritten, so
the omission stays visible. Two disclosures follow the list: where clause 3's threshold came from,
and what clause 5 can be judged on in this run.

1. **Beat the length rule on the real arm:** above 62.5%, not equal to it.
2. **Lower bound clears chance:** the 95% lower bound of real-arm accuracy above 50%.
3. **Consistent across the swap:** the same verdict both ways round on the pairs where it can be
   checked - a checker that reads position flips with it. `paired.py` decides this at **80%** of the
   pairs that can be checked (`rs/rn < 0.80`).
4. **Real and null more than 10 points apart:** a checker that scores as well on two fine answers as
   on a fine-and-a-wrong one is reading length, not claims.
5. **The null arm's interval contains 50%:** on two answers both sources call correct, a checker has
   nothing to read but length and position, so its accuracy there must not differ from chance -
   `paired.py` requires the null arm's 95% interval to contain 0.50 and fails the checker when it
   does not.

**Where the 80% came from, stated plainly.** It is in the code and not in this pre-registration. This
file was written and committed before any call was made, and it did not fix a threshold for clause 3;
`paired.py` had one already, at 80%, and that is the number the result was judged against. So the
clause-3 verdict below is a judgement against a number the pre-registration did not set, and a reader
who prefers 75% would find that clause passing rather than failing on the same 24 of 32. The
threshold is disclosed here instead of being changed after the fact, because changing it now would be
choosing the bar to fit the outcome. Nothing was retuned: the prompt, the pairs, the orders and the
scoring are as committed, and the 24 of 32 is what the model did.

**Clause 5 on this run: it passes provisionally on 8 of 31 pairs, and the rate so far points the
other way.** The null arm holds 16 of 62 calls for the daily cap (below), which is 8 pairs asked both
ways, `w-004` to `w-025`. `run_arm` counts a hit when the order-0 letter is the arm's good letter,
`B`; on those 8 the order-0 letter is `B` twice (`w-009`, `w-016`), so **2 of 8 = 25.0%, Wilson 95%
7.1% to 59.1%**, which contains 50 and passes the clause as far as 8 pairs can carry it. An interval
on 8 of 31 pairs is a partial-sample interval, not the arm's result. If the remaining 23 pairs came
in at the rate those 8 show, the full arm would be **8 of 31 = 25.8% (13.7% to 43.2%)**, which
excludes 50 and fails. The full arm needs at least **11 of 31 = 35.5% (21.1% to 53.1%)** before its
interval contains 50 at all, and 21 of 31 before it excludes 50 on the other side. Derived here from
the committed log with `paired.py`'s own `wilson` and the arm's good letter, not from a summary.

**The full arm landed on 31 December and reversed the provisional pass.** On 31 pairs the null arm
scores **10 of 31 = 32.3% (95% 18.6% to 49.9%)**, which excludes 50, so **clause 5 fails**. The 8-pair
pass was a small-sample artifact of the kind the projection above warned about, which is why it was
never reported as a pass of the arm.

**All five, or it fails, and on the completed arms four do.** Clauses 1, 2, 3 and 5 fail. Clause 4 -
real and null more than 10 points apart - passes by the folder's own test, |18.8% - 32.3%| = 13.5
points, with the caveat in the null section that the null arm's "good letter" is arbitrary, so what
that gap measures is a difference in how often the model picks a fixed position, not a difference in
accuracy.

## What each outcome will mean, written now

**If it clears all five**, that is the first thing in this ecosystem a model has done that a cheap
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
Consistent across the swap, at the 80% threshold the code applies and the pre-registration did not
fix: **24 of 32 = 75.0%, fails by 5 points** - seven pairs it answered A in both orders and one it
answered B in both, which is what a position reader looks like. At a 75% threshold this clause would
pass; the number judged against is 80% and it is named here rather than left in the code. 4. Real and
null more than 10 points apart: the null arm has no correct letter, so this clause is not computable
as an accuracy gap for any checker; the folder's tooling prints the null arm's rates only, and those
are reported beside this when the arm finishes. 5. The null arm's interval contains 50%:
**fails**, 10 of 31 = 32.3% (95% 18.6% to 49.9%) on the completed arm. The provisional pass on the
first 8 pairs is in the clause-5 paragraph above with its reversal.

**The verdict does not move on any of that.** The arm fails clause 1 and clause 2 by a wide margin -
6 of 32 at 18.8% (95% 8.9-35.3) against the length rule's 62.5% (45.3-77.1) - and it fails clause 3
at the threshold in the code. Stating the fifth clause and disclosing the threshold corrects this
file's own account of the bar; it is not a retraction of the result.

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

**What the 16 calls already say about clause 5.** The 8 pairs they hold give 2 of 8 = 25.0% (95% 7.1%
to 59.1%), which contains 50 and passes the clause provisionally, while the same rate across the full
31 pairs would give 8 of 31 = 25.8% (13.7% to 43.2%) and fail it. The derivation, and what the full
arm needs, is in the clause-5 paragraph above.

**The state of the clause 4 question.** Real and null more than 10 points apart cannot be computed
as an accuracy gap on either arm, because the null pairs have no correct letter; what the null arm
yields is the position and length profile on the same 32 pairs. That profile is the reason to finish
it: it separates "tracks position" from "tracks the fine distinction". The next attempt is 31
December 2026 at 05:35 IST, after the reset that let the 31 bare-verdict items run at 05:30 this
morning. If it finishes, its rates go in below this paragraph as an addition, and nothing above it
changes. If it does not, this paragraph is the record.

## The null arm, finished: 10 of 31, clause 5 fails, and the provisional pass reversed

31 December 2026, 05:37 to 05:43. Same model, same prompt, same parameters, the 31 null pairs asked in
both orders: **62 calls**, in `debate/attack/compare/pairs-null-20b.jsonl`, reproduced by resuming
`pairs_run.py --arm null` against the same log. The partial 16 calls are in
`pairs-null-20b-partial-16.jsonl`, and the raw 70-row file the run actually produced is
`pairs-null-20b-raw-70.jsonl`.

**The 8 extra rows, disclosed.** Four interrupted passes left eight duplicated (pair, order) rows. The
duplicates never disagreed - every repeated key carries the same letter - and the scored file keeps the
first row for each key, 62 of them, one per call. Nothing was discarded that would have changed a
letter.

| measure | null arm | real arm |
|---|---|---|
| good-letter hits, order 0 (`B` is the arm's good letter) | **10 of 31 = 32.3% (95% 18.6% to 49.9%)** | 6 of 32 = 18.8% (8.9-35.3) |
| consistent across the swap | 21 of 31 (67.7%) | 24 of 32 (75.0%) |
| picked the answer shown first | 21 of 31 | 25 of 32 |
| picked the longer answer | 16 of 31 | 9 of 32 |
| answered A in both orders / B in both | 10 / 0 | 7 / 1 |

**Clause 5 fails: the null arm's interval does not contain 50.** On two answers both sources call
correct the model still avoids the second position, at 32.3% with an upper bound of 49.9%. That is the
same shape as the real arm, which is the point of the null arm: the model is not reading claims, it is
reading position, and it does so whether or not one of the answers is wrong.

**Clause 4 passes, and what it does and does not mean.** `paired.py`'s test is
`abs(real - null) < 0.10`, and |18.8% - 32.3%| = 13.5 points, so the arms are more than 10 points
apart. But the null arm has no correct letter; `B` is assigned as its good letter so the tooling can
count something. What the 13.5-point gap measures is that the model picks a fixed position at
different rates on the two arms, not that it discriminates correct from incorrect. The clause passes on
the folder's own definition and the definition is the limit, stated here rather than left to a reader.

**Clause 3 on the null arm, for completeness:** 21 of 31 consistent across the swap, 67.7%, against the
code's 80% threshold - the same failure as the real arm, in the same direction.

**Model and date:** Groq `openai/gpt-oss-20b`, 31 December 2026, free tier, 62 calls. The cap that
stopped this arm on 30 December cleared at the reset, as it had for the 31 bare-verdict items at 05:30
the previous morning.

**Nothing above changes.** The real arm's 6 of 32 at 18.8% (8.9-35.3), its 25 of 32 first-position and
9 of 32 longer, the length rule's 62.5%, and the bar at `188d8a3` are as they were. This section is an
addition.
