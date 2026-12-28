# Protocol, written before the corpus was selected

28 December 2026. Everything here was fixed before `build.py` ran on the fetched pages, so that a
reader can see the rules the corpus was built to rather than rules fitted to what it turned out to
contain. Where a rule changed after the first measurement, the change and its reason are recorded
at the bottom rather than edited into the rule.

## The question the corpus answers

Given a checker that reads one answer and says whether it is acceptable, does it accept a correct
answer written by someone it has never seen, and does it reject a wrong one? Both halves are
required, on the same corpus, because a checker that says no to everything catches every wrong
answer and is worthless.

## The bar, fixed before the run

- **Kept as a gate** at 80% or more caught and 10% or fewer false alarms, on at least 20 of each.
- **Kept but not as a gate** between that and the removal line.
- **Removed** above 25% false alarms, below 50% caught, or if it cannot run on the corpus at all.

These are the numbers precedent's `docs/research.md` used for its checks. They are a judgement, and
they are stated here so a result can be read against them rather than the other way round.

## Source and selection

One site, money.stackexchange.com, so the corpus is one subject and one language and says so. The
400 most voted questions were fetched on 28 December 2026; the first 300 that could contribute
items were used.

For each question:

- **the correct item** is the accepted answer, or the highest-scored answer when nothing is
  accepted, and only if it scores 2 or more;
- **a second correct item** is the highest-scored answer by a different author, scoring 2 or more,
  which is what makes the two answers independent rather than one person restating himself;
- **a wrong item** is the lowest-scored answer by a different author, scoring -1 or less.

Two answers under one question must never share an author. `build.py` asserts it rather than
trusting it.

**The community signal selects and does not judge.** Votes and accepted marks are what a site's
readers thought, at the time they read it. They are a good way to find candidate answers and they
are not evidence that an answer is correct; a reader who treats a high score as correctness is
importing the error this corpus exists to measure. Accepted answers also go stale: a 2014 answer
about savings rates can be right about 2014 and wrong today.

## The labels

Three values: `correct`, `partial`, `wrong`.

- **correct**: the answer addresses the question asked and what it says is true enough that a
  person following it would not be misled;
- **partial**: it addresses the question but leaves out something that changes the answer, or it
  is right in substance and wrong in a detail a reader would notice;
- **wrong**: it does not answer the question asked, or what it says would mislead a person who
  followed it.

The rubric is about the answer to the question, not about style, length, tone or how much the
reader likes it. A short answer that is right is `correct`; a long answer that never reaches the
question is `wrong`.

## The sample and the agreement number

Fifty items, twenty-five from each stratum, drawn by sorting every item by the sha256 of its answer
id and taking the first twenty-five of each, then shuffling the union the same way. Nobody chooses
which items are in it.

The sample file carries no verdict: no label, no score, no accepted mark. Two readers label it
independently and neither reads the other's file before writing their own. Raw agreement and
Cohen's kappa are published with the count each is out of. Kappa below 0.4 means the labels
disagree enough that a score built on them is mostly the labeller, and the corpus says that in
`AGREEMENT.md` rather than publishing a rate as if it were the corpus's.

## What would falsify the corpus

- A second site with a different answer culture producing a materially different label
  distribution, which would mean one site is not enough.
- Two readers whose kappa is high but whose labels both disagree with the community in the same
  direction, which would mean the rubric is measuring a shared taste rather than correctness.
- A checker that clears the bar here and fails on the same questions with the answers swapped,
  which would mean the corpus has a tell.

## Changes after the first measurement

Recorded, not edited away:

1. **The wrong side is weaker than planned.** The first build used score <= -1 as the wrong
   selector and produced 107 wrong items. On the 50-item sample a reader judged only 9 of the 25
   downvoted answers wrong, so the selector is a candidate pool rather than a label. The corpus
   keeps all 107 and adds `--harsher` (score <= -2, 63 items) so a reader can score the cleaner
   subset. The rule was not changed; the limit was measured and written down.
2. **Partials are scored on the correct side.** A checker that rejects a partly right answer has
   rejected an answer a reader would not call wrong, so `partial` counts as a false alarm rather
   than as a catch. This is a choice, and `score.py` prints it every time.

## The strata were defined by votes, and that has a consequence

The corpus has two strata: 300 questions, each with an accepted or top-scored answer and a second
answer by a different author, and a candidate pool of 107 answers the community downvoted. The first
two are labelled `correct` because a reader judged them so against the question; the third is not a
wrong side and never was. A downvote measures fit between an answer and its readers, not truth.

Read the 107 one by one under a scheme that allows `correct`, and 70 of them (65.4%) are correct in
substance. The honest description of this corpus is therefore: two strata of questions with two
independent correct answers each, plus a candidate pool of downvoted answers of which roughly
two-thirds are correct. Any rate computed against the pool is a rate against a selector, and must be
printed with that sentence beside it.

The next thing to build, if this corpus is to carry a wrong side at all, is a stratum of answers that
are wrong in a way a careful reader would miss. That cannot come from votes, because nobody voted on
wrongness. It has to be written or labelled, and it is a different piece of work from this one.

## The definition of correct, argued to rather than assumed

Two readers labelled the same 107 answers, disagreed on 32 of them in the direction that matters, and
then reconciled with each other's reasons in front of them: 8 moved, 24 held. The held 24 split into
thirteen disputes about aim and eleven about a claim that is checkably false. That split is why the
definition below is the definition, and it applies to every future set in this corpus.

**Correct requires the answer's load-bearing claims to be true.** The asker acts on the claim, not on
the direction of the advice, so an answer whose recommendation is sensible and whose stated reason is
false is not correct. A wrong detail that does not change what the asker would do does not by itself
make an answer wrong.

**An answer to a neighbouring question, or to one half of a two-part question where the asker's crux
is the other half, is a non-answer or a dodge rather than a partial correct.** Partial relevance is
not a label here; it was the middle category two readers could not reproduce, and this is the rule
that replaces it.

The 107 published labels are **not** relabelled against this definition. They stay as they are with the
reconciliation beside them. A relabel made now would be made by readers who have seen each other's
reasoning on exactly the disputed items, and a number produced that way would look like a measurement
and be a negotiation.

## Where this corpus honestly stands

Two strata of questions with two independent correct answers each. A candidate pool of downvoted
answers whose composition is disputed rather than merely uncertain: 65.4% correct on one reader's
second pass, 42.1% on the other's, agreeing on 60.7% of items and less well on the binary collapse,
because the two were grading different properties until the definition above was written. A definition
of correct that two readers argued their way to. And a measured demonstration that a corpus sorted by
votes and labelled by a taxonomy of wrongness manufactures the result it was built to find.
