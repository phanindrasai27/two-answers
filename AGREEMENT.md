# Agreement between the two readers

Two readers labelled the same 50 items without seeing each other's file. This page is the result,
and it is the corpus's own limit: it says how far a label on an answer can be trusted, which is the
same distance a grader built on these labels can be trusted.

```console
$ python3 agreement.py --a blind/labels-r1.jsonl --b blind/labels-r2.jsonl
agreement  two readers
  32 of 50 items agree (64.0%, 95% 50.1 to 75.9%)
  expected by chance 43.8%, kappa 0.36
```

**32 of 50 items agree (64.0%, 95% 50.1 to 75.9), kappa 0.36 (95% 0.15 to 0.55).** That is "fair" agreement at best, and it is the
number a rate on this corpus has to be read against. It is not a verdict on either reader: two
people reading 50 answers and agreeing on two thirds of them is what a three-way label of correct,
partial and wrong can support when the label is doing real work. The corpus does not get to claim
more than its labels can carry, so every score printed against it is a score against a label this
reliable and no more.

## The ceiling this sets on every rate, and the binary collapse

A catch rate is only meaningful against the reliability of what it is scored against, so the number
belongs wherever a rate is printed. `score.py` prints it with every score, computed from the two
committed files rather than restated. Two readers reproduce these labels at **32 of 50 (64.0%, 95%
50.1 to 75.9), kappa 0.36 (95% 0.15 to 0.55)**. A checker that catches 70% of the wrong side is
doing better than the humans do with each other, and 70% should be read as close to what these
labels can support rather than as mediocre.

The three-way label is not shared, so the same files are read a second time with the scheme
collapsed to correct against not-correct, partial and wrong both counting as not-correct:

```console
$ python3 agreement.py --a blind/labels-r1.jsonl --b blind/labels-r2.jsonl --binary
  collapsed to correct against not-correct (partial and wrong both not-correct):
    36 of 50 agree (72.0%, 95% 58.3 to 82.5%), chance 50.9%, kappa 0.43 (95% 0.19 to 0.65)
```

**36 of 50 (72.0%, 95% 58.3 to 82.5), kappa 0.43 (95% 0.19 to 0.65).** Collapsing raises raw
agreement from 64.0% to 72.0% and kappa from 0.36 to 0.43, and the two kappa intervals overlap
almost entirely (0.15 to 0.55 against 0.19 to 0.65). So the collapse is better and it is not
distinguishably better at 50 items. The honest statement is not "the corpus is reliable at the
binary level"; it is **the labels are usable and their reliability is itself uncertain at n=50**.
The three-way split stays as a diagnostic, because it is what showed the middle label is not
shared, and it is not the measurement.

Narrowing that interval needs more labelled items, not a better sentence. The cheapest source is
the second reader labelling the 107 answers on the wrong side, where one reader's verdicts already
exist in `data/labels-wrongside.jsonl` to compare against: same protocol, one file, and a kappa
with a much tighter interval at the end of it. That is the next piece of labelling work here, and
until it exists this page reports the uncertainty rather than resolving it.

## Where the two readers agree, by label

| label | items either reader used it for | agree | only r1 | only r2 |
|---|---|---|---|---|
| correct | 38 | 24 (63.2%, 95% 47.3 to 76.6) | 12 | 2 |
| partial | 18 | 1 (5.6%, 95% 1.0 to 25.8) | 4 | 13 |
| wrong | 12 | 7 (58.3%, 95% 32.0 to 80.7) | 2 | 3 |

An overall kappa can hide perfect agreement on the easy items and none on the hard ones, so the
label that does the work gets its own line. Here it is the middle: **the two readers agreed on 1 of
18 items where either called an answer partial.** r1 used partial 5 times, r2 14 times. The
disagreement is almost entirely r1 calling an answer correct where r2 called it partial (11 items),
which is a leniency difference, not a factual one.

That is the finding, and it matters more than the headline. "Partial" is not a category these two
readers share; it is where each reader puts the answers it is uneasy about. A grader scored against
a partial label would be scored against the labeller.

The confusion matrix, r1 down the rows and r2 across the columns:

```
            r2: correct  partial  wrong
r1 correct          24       11      1
r1 partial           2        1      2
r1 wrong             0        2      7
```

`cannot-tell` was a permitted label for both readers and **neither used it, 0 of 50 each.** It is
in `blind/labels.schema.json` now, because a schema that cannot express a legitimate answer forces
a guess the next time, and a corpus that hides its uncertain items produces an agreement number
that flatters itself.

## The 18 items the readers split

| item | r1 | r2 | r2's reason |
|---|---|---|---|
| b-001 | correct | partial | mechanism right, worked example garbled and off by ten |
| b-004 | wrong | partial | ignorance is minor; tax residency and enforcement are the answer |
| b-006 | correct | partial | UK advice for a US question, misses the statutory right |
| b-010 | correct | partial | coherent, but dismisses documented underperformance as propaganda |
| b-011 | correct | partial | useful on the rule, speculates at the real question |
| b-014 | partial | correct | honest about the unknowable, right practical advice |
| b-020 | correct | partial | never states the credit-inquiry rule that was asked for |
| b-022 | correct | partial | float defined wrongly, re-lending not named |
| b-028 | wrong | partial | one real idea buried in a tangent |
| b-031 | correct | partial | right step, never answers the inheritance question |
| b-032 | partial | wrong | generalities, no ordering, which was the question |
| b-033 | correct | partial | right on averages, ignores the comparison asked for |
| b-037 | correct | partial | explains the neutrality argument, never says why individuals differ |
| b-040 | correct | partial | real consideration, central claim unsupported |
| b-043 | partial | correct | right on the alteration analysis and the practical advice |
| b-045 | correct | partial | never addresses whether a co-owner owes rent |
| b-047 | correct | wrong | rambling, self-contradictory, ends on an anecdote |
| b-050 | partial | wrong | "more trust in honesty" is not how it worked |

Fifteen of the eighteen are one reader calling an answer correct and the other partial. The
pattern in r2's reasons is consistent: r1 credits an answer for being right about the mechanism,
r2 discounts it for not answering the question that was asked. That is a disagreement about what
the label means, and it is worth writing down, because a grader with the same instinct as r1 will
look better on this corpus than one with r2's.

## How the blindness held

`blind/labels-r1.jsonl` was committed in `a60cc79`, before this file or the second reader's file
existed, and `blind/labels-r1.sha256` holds the commitment to it:

```
9776852d9bfb43d1cb8b9f88a4127d35af3c1254e19987609e5d883fecbc05b5  labels-r1.jsonl
ee2c7fbb545f3d59e08d35b038bb2c9eaa81193efba5f9d46f181d1d10926059  labels-r2.jsonl
```

Blindness here is procedural, not enforced: the files are in one public repository and a reader
who opens the other file has given up the only thing the sample is for. The commit order and the
two hashes are the evidence that it was kept, in the direction that matters: r1's labels could not
have been changed after r2's arrived.

One note for anyone re-checking a hash through an API. Passing a JSONL file through an API that
parses and re-emits it adds a trailing newline, and a trailing newline changes the hash. The first
independent check of the second file disagreed with the stated hash for exactly that reason and no
other: stripping the final newline gave `e04a4cfa...`, the file as committed gives `ee2c7fbb...`.
A file whose hash does not match is worth checking for a newline before concluding it was altered.

## What the wrong side is made of

The wrong side is 107 answers the community downvoted. A reader's impression from the sample was
that these are answers that never address the question asked, which would make the wrong side
easier than it looks. That impression does not survive the whole set.

`data/labels-wrongside.jsonl` carries one verdict for each of the 107: `non-answer` (the answer's
subject is not the question's), `dodge` (the subject is right and no answer is given), or `wrong`
(it answers the question and the answer is wrong).

| verdict | items | share of 107 |
|---|---|---|
| non-answer | 4 | 3.7% |
| dodge | 3 | 2.8% |
| wrong | 100 | 93.5% |

**7 of 107 downvoted answers (6.5%, 95% 3.2 to 12.9) are answers that do not address the question
asked.** The other 100 engage the question and are wrong on the substance: they recommend bitcoin
to a 16-year-old, define float wrongly, claim a prepaid card builds credit, argue insurance is
always a waste of money. A grader that catches these is catching incorrectness, not topic failure,
and a corpus of them is not flattering a grader on its easy half.

The impression came from a small sample and it was honest: of the ten wrongs the second reader
named, two are non-answers. Of the nine the first reader named, one is. On the 25 downvoted items
in the sample, 3 are non-answers or dodges. The sample over-represents them by chance; the full
set does not.

What the numbers do support is a narrower limit. Because the wrong side is *downvoted*, not
*judged wrong*, most of it was not judged wrong when two people read it: r1 called 9 of the 25
downvoted sample items wrong (36.0%, 95% 20.2 to 55.5) and r2 called 10 (40.0%, 95% 23.4 to
59.3). A grader scored against the wrong side is scored against a selector. `--harsher` exists
for that reason and restricts the wrong side to answers downvoted twice or more, 63 items.

A plausible-but-wrong stratum, answers that engage the question and are wrong in a way a careful
reader would miss, would be the honest next step. It cannot be built from community votes, because
the community did not vote on whether an answer is wrong; it has to be written or labelled. That is
outside this window, and this page would rather say so than let the wrong side look harder than it
is.

## What a downvote means, and what the first pass got wrong

A downvote on this set does not mean the answer was wrong. It means the answer did not help the
person who read it, and those are different failures with different causes. The largest single cause
here is not error but aim: the answer is fluent, confident, on-topic and true, and it is answering a
neighbouring question, or an argument the answerer had in his head, or the version of the question he
would have preferred to be asked. The second cause is delivery. Correct answers get downvoted for
being badly organised, anecdotal where a number was asked for, buried under a lecture about the
asker's morals, or right in a way that leaves the reader to do the work of extracting the point.
Neither cause is a fact about whether the claim holds, so a vote total measures fit between an answer
and its readers, not truth, and the two come apart most sharply on exactly the answers worth keeping:
the correct one that annoyed people.

Anyone building a corpus by sorting on votes is building a corpus of communication failures with an
unknown number of true claims inside it, and will then find what the sort selected for. The same trap
catches the taxonomy built on top: label the downvoted set only as kinds of wrongness and you have
assumed the conclusion the corpus exists to test, and you will report a hundred percent failure rate
on a set that is largely correct. The test that recovers the ground truth is not popularity and not a
list of failure modes; it is reading each answer against the question that was actually asked and
asking whether a person who acted on it would be misled.

### The schema was the defect

The first labelling scheme for this set allowed `non-answer`, `dodge`, `wrong` and `cannot-tell`. It
did not allow `correct`, so every correct answer was unrepresentable and a reader obeying it could
only say how an item was wrong. It presumed the thing the corpus exists to test.

The first pass over the 107 is published as `data/labels-wrongside.jsonl` and it is the evidence that
the schema was the problem rather than the reader: under a scheme with no `correct`, the same reader
that later found 70 correct answers found 4 non-answers, 3 dodges and 100 wrong. Nothing about the
answers changed between the two passes. The option did.

`data/labels-wrongside-5.jsonl` is the second pass, under `correct`, `wrong`, `dodge`, `non-answer`
and `cannot-tell`:

| verdict | first pass | second pass |
|---|---|---|
| correct | not representable | 70 (65.4%) |
| wrong | 100 (93.5%) | 26 (24.3%) |
| dodge | 3 (2.8%) | 10 (9.3%) |
| non-answer | 4 (3.7%) | 1 (0.9%) |
| cannot-tell | 0 | 0 |

Two things about that table are honest limits rather than findings. The second pass was made by the
same reader as the first, so it is not independent of it. And before making it, that reader had been
told the other reader's totals (45 correct, 40 wrong, 17 dodges, 5 non-answers) without seeing its
per-item labels, so the aggregate was in the room. The two readers still differ a great deal: 65.4%
correct against 42.1%, and the disagreement is concentrated exactly where this page said it would be,
on the boundary between a correct answer that is badly delivered and an answer that is wrong. Their
per-item agreement on this stratum is the number to publish when the second reader's file is in the
repository, as its own figure and never pooled with the 50-item sample.

The boundary rule, which a third reader can apply and which the second pass used: **can you name the
question this text answers?** If you can, and it is not the asker's question, it is a non-answer. If
the text starts on the asker's question and leaves it, it is a dodge. A dodge is visible from the
first line; a non-answer is not, because a non-answer is fluent, on-topic and often true.

### Every rate published against the wrong side is contaminated

The wrong side was defined by votes, so it was never a wrong side. On this pass 70 of the 107
downvoted answers are correct in substance, which means a checker scored against the set can look
competent while flagging good answers.

The overlap checker in `examples/` is the worked case. Against the community's labels it catches 75
of 107 downvoted answers (70.1%) with precision 75 of 363 (20.7%). Recomputed against the answers
this pass calls wrong, it catches **19 of 26 (73.1%)** - and against the 70 this pass calls correct
it rejects **48 of 70 (68.6%)**. Two thirds of its rejections inside the downvoted set fall on
answers that are correct. Its catch rate on the wrong side was never a measure of competence; it was
a measure of how much of the downvoted set is badly written.

`python3 score.py` still scores against the community's labels, because that is the only whole-corpus
label set this repository has. It prints the label ceiling with every score, and the README now
carries the caveat in the same breath as the rate.

### How this classification was made, and what it is worth

One reader, the same one whose labels are in `blind/labels-r1.jsonl`, read each of the 107 with the
community label already known. The first 140 characters were read for all 107, and the full text
for the 20 where the opening was ambiguous. It is published item by item so it can be argued with:
`data/labels-wrongside.jsonl` records the verdict, how much of the answer was read, and a reason
where the answer is not a plain wrong one.

It is not blind and it is not a second measurement. It is one reader's classification, and the
count it supports is a count of 107 answers read once, not a rate with a labeller-independent
estimate behind it. The interval above is the sampling interval, which is the wrong interval for
a judgement made by one person; the honest reading is that the share of non-answers is small and
not that it is exactly 6.5%.

## The brief a reader is given is part of the method

The second reader was told, in its brief, that several of the downvoted answers are probably fine
and that calling one correct would be the most useful thing it could do. That is an instruction to
find a rescue, and a reader looking for one will produce one. It wrote down its own rule instead: an
honest label, no count of rescues kept, and if very few answers come out correct in substance that
is a finding about the wrong side rather than a failure to be helpful.

Both things are recorded here because the next reader will be briefed by someone, and the same pull
will be there. `blind/wrongside.schema.json` carries that rule for the wrong-side round, in the file
the reader works from rather than in a message that scrolls away.

## The wrong-side round

The 107 answers are one stratum - every one of them was downvoted - so their agreement is reported
as its own figure, labelled as the wrong-side stratum, beside the 50-item sample rather than pooled
with it. Pooling would describe a corpus that is half deliberately-bad items, which is not this
corpus and not a number worth quoting. A pooled number would need a fresh random sample of the whole
corpus, which is a different piece of work.

## The wrong-side stratum: two readers, 107 answers, and a boundary dispute

The second reader labelled the same 107 answers blind, under the five-value scheme. Its file is
`blind/labels-r2-wrongside.jsonl` (sha256 5428a1ef...), committed verbatim; mine is
`data/labels-wrongside-5.jsonl`. This figure stands on its own: it is the wrong-side stratum, it is
never pooled with the 50-item sample, and pooling a stratum where every item was downvoted with a
sample that is half good would describe a corpus that does not exist.

```console
$ python3 agreement.py --a data/labels-wrongside-5.jsonl --b blind/labels-r2-wrongside.jsonl --binary
  65 of 107 items agree (60.7%, 95% 51.3 to 69.5%)
  expected by chance 38.1%, kappa 0.37 (95% 0.23 to 0.50)
  collapsed to correct against not-correct:
    68 of 107 agree (63.6%, 95% 54.1 to 72.1%), chance 47.6%, kappa 0.31 (95% 0.15 to 0.46)
```

**65 of 107 agree (60.7%, 95% 51.3 to 69.5), kappa 0.37 (95% 0.23 to 0.50).** On the binary
collapse, **68 of 107 (63.6%, 95% 54.1 to 72.1), kappa 0.31 (95% 0.15 to 0.46)**.

Those two kappas are not a measurement of label noise. The reconciliation below shows that the readers
were grading different properties, and a number that mixes two questions is not an imprecise answer to
one of them. Read 0.37 and 0.31 as the size of a definitional gap, not as the reliability of a label.

Two things about that number matter more than its size.

**The dispute is not in the middle.** Collapsing to correct against not-correct barely moves
agreement, and kappa does not improve: 0.37 five-way against 0.31 binary. So the disagreement is not
readers quarrelling over dodge and non-answer while agreeing on whether an answer is any good. It is
a dispute about the boundary that matters most, between a correct answer badly delivered and an
answer that is wrong. My pass calls 70 answers correct, the second reader calls 45. Of its 45, my
pass agrees on 38 (84.4%); of my 70, it agrees on 38 (54.3%). It is stricter than I am, consistently,
and the difference is 32 answers I call fine and it calls not fine.

**Neither reader is the measurement.** Two careful people who have both read all 107 answers and
still disagree about a quarter of them means the label is the dominant source of uncertainty in any
grader scored against this stratum. A checker measured here is measured against a label whose
reproducibility is 60.7%, and no catch rate above that can be read as competence on its own.

### The reconciliation: two readers were grading different properties

The second reader was shown both sets of reasons for the 32 disputed items and asked to hold or move,
saying why. `blind/reconciliation-r2.jsonl` is that file, committed verbatim (sha256 9b098078...), and
it moved **8 and held 24**. Six of the eight moved to `correct`, and the reader's own account of why is
the same in all six: its reason for rejecting had been an omission, and the omission does not change
what the asker would do. It had been applying its own rule inconsistently - a wrong detail that does
not change the decision leaves the answer correct - and corrected itself. Two moved sideways, from
`wrong` to `dodge` and to `non-answer`, which is the same kind of self-correction about which failure
it was.

The 24 it held are not one disagreement. Thirteen are about aim: the answer addresses a neighbouring
question, or one half of a two-part question, and one reader counts partial relevance as sufficient.
Eleven are not definitional at all. They are factual: in each, one note asserts something checkable
that is false, or concedes the error and keeps the label anyway. The two that name the pattern are
**w-005** and **w-099**, and the concession is in my notes, not the other reader's - "even if '40 years'
overstates it", "even if the rate is wrong". A note that says a claim is false and still calls the
answer correct is not being sloppy about a category. It is grading a different property.

So the finding is not that two readers disagreed. **They were grading different properties: one graded
whether the advice points the right way, the other graded whether the claims the advice rests on are
true.** That is why the binary collapse does not reconcile them - there is no collapse that reconciles
two different questions. It is also why neither reader is the corpus's definition of correct, and why
the definition had to be argued to rather than averaged.

### What the two passes do not establish

- **My pass is not independent of my first pass.** The same reader made both, so the second is a
  correction of the first, not a fresh look. It is blind to the second reader's per-item file and it
  was not blind to the aggregate: its totals were known before the pass was made.
- **The first pass stays published with its hash.** `data/labels-wrongside.jsonl`, 4 non-answers, 3
  dodges, 100 wrong, sha256 c83e2eaf... The same reader, the same 107 answers, 100 wrong then and 26
  now. That pair is the strongest evidence in this corpus that a classification can manufacture its
  own result, and it is worth more than any agreement figure on this page.
- **The boundary rule is what makes the passes comparable.** `blind/wrongside-boundary.md` is the
  second reader's own statement of it, committed beside the schema: name the question the text
  answers; if it is not the asker's, it is a non-answer; if it starts on the asker's question and
  leaves it, it is a dodge.

## What this does not settle

- **Two readers are not a crowd.** 50 items give a kappa with a wide interval. A third reader
  would narrow it; nothing here says two are enough.
- **The sample is 50 of 706.** It was drawn by the sha256 of the answer id, which is deterministic
  and not random in the statistical sense, and it is 25 from each stratum.
- **Agreement is not correctness.** Two readers can agree and both be wrong. This page measures
  whether a label is reproducible, which is a precondition for a grader being scored against it,
  not evidence that the label is right.
