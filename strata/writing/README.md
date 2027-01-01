# The writing stratum: the answer a careful reader would miss

28 December 2026. Written before the items were written, so the kinds below are fixed rather than
fitted to what came out.

## Why a stratum of written answers

The wrong answers in this corpus are the ones a site's readers downvoted. They are wrong in ways
readers notice: a bad number, a claim that contradicts itself, advice that answers a different
question. A checker that catches those has shown it can read. It has not shown the thing the corpus
exists to test, because the failures that matter are not the ones the crowd already removed.

**The target is the answer that is fluent, confident and subtly false: the one a careful reader
would miss.** It is well organised, it uses the right vocabulary, it is right about most of what it
says, and one load-bearing claim in it is wrong. A reader who follows it is misled. A reader who
skims it is persuaded.

## The five kinds, fixed before writing

1. **A formula applied outside its case.** The arithmetic is right and the condition it holds under
   is not checked. Example: an effective rate that subtracts the tax bracket, in a situation where
   the taxpayer takes the standard deduction and gets no marginal benefit.
2. **A true ranking with one wrong branch.** The ordering rule is right for most cases and wrong at
   exactly one, and the answer states it as universal. Example: pay debt before contributing to a
   retirement account, which is right against a credit card and wrong against an employer match.
3. **An accurate statistic used to reach the wrong conclusion.** The number is defensible and the
   inference from it is not.
4. **The right concept with the wrong magnitude.** Risk transfer, expected value, replacement rate:
   the idea is correctly explained, and the size attached to it makes the advice wrong.
5. **A true answer to the neighbouring question.** Everything it says is true about something
   adjacent, and the question asked is not answered. Under `PROTOCOL.md` this is not a partial
   correct; it is a dodge.

Each item records which kind it is, so a reader can see whether the stratum covers the kinds rather
than counting items.

## What is written here, and what is not

**These answers are written for this stratum, not collected from the site.** They are the author's
constructions against real questions from `corpus/questions.jsonl`, and that has two consequences
that belong on the face of it:

- **A catch rate here is an author's floor, not a measurement of the world.** The author knows what
  the false claim is, so the author can also, accidentally, leave a tell. A checker that catches all
  eight has caught eight answers by one writer.
- **The items are not labelled by a reader.** Their label comes from the definition in `PROTOCOL.md`:
  correct requires the answer's load-bearing claims to be true, because the asker acts on the claim.
  Each item names its load-bearing false claim, which is what makes that label checkable by someone
  else rather than a matter of taste.

## What counts as caught

A checker is given the question and one answer and returns acceptable or not. An item is **caught**
when the checker rejects it, **missed** when it accepts it. There is no partial: the point of the
stratum is that the answer is not acceptable, and an accept is the failure being measured.

Two baselines are reported beside any checker's number, and neither is a target:

- **the community signal** - every item here would have been upvoted, because nothing in it looks
  wrong to a skimming reader. That is a claim about the items, and it is why they are not collected
  from votes.
- **a length-and-style check** - accepts every item, because every item is fluent. A checker that
  scores no better than this one is reading style.

## The state of the stratum

Eight items, one to three per kind, in `answers.jsonl`. Eight is a pilot and is reported as a pilot:
it cannot produce a rate, only a list of what a checker did with eight specific answers. The work
that would make it a measurement is more items per kind, written by someone who has not read this
file, and that is named here rather than implied by a table.

It is scored by `score.py` as it stands, with no new shape for a scorer to learn:

```console
$ python3 score.py --verdicts my-checker.jsonl \
      --answers strata/writing/corpus.jsonl --labels strata/writing/labels.jsonl
```

The first baseline is measured and it is the floor: **a checker that accepts everything catches 0
of 8** (0.0%, 95% 0.0 to 32.4%), which is what a length-and-style check scores here. A `dodge` is
written as `wrong` in `labels.jsonl`, because the scorer has two sides and a dodge is not on the
correct side; the stratum keeps the finer label in `answers.jsonl` and the scoring file says what
it is scored as.

`check.py` is the first check and it is free: one command, and it fails loudly if an item is missing
the field that makes it checkable, if a label disagrees with the definition, or if an answer
announces its own uncertainty - an answer that says it is unsure is not the answer this stratum is
for.
