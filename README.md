# answers

A corpus of one question with more than one correct answer, so that a checker can be measured on
the question that matters: does it accept a correct answer it did not write?

Every item is a real question from money.stackexchange.com with two or three real answers by
different people. Two strata:

- **S1, two correct answers.** The accepted answer, and the highest-scored answer by a different
  author. A checker that accepts only the wording of one reference will fail the other.
- **S2, one correct and one downvoted answer.** The accepted or top-scored answer, and an answer
  the community downvoted, by a different author.

706 items over 300 questions: 599 correct, 107 wrong. Nothing here is generated, paraphrased or
written by us.

## Why it exists

A single reference answer measures agreement with that reference, not correctness. precedent's own
research found the consequence: given 20 questions each with a second correct answer by another
author, its fact check passed that answer 1 time in 20. That number is not a property of the
check; it is a property of a corpus with one answer per question. This corpus is the missing
artefact that research names.

## Use it

```console
$ python3 score.py --verdicts my-checker.jsonl
score  my-checker.jsonl  against corpus/labels-community.jsonl
  correct answers it accepted (no false alarm): 311/599 (51.9%, 95% 47.9 to 55.9%)
  wrong answers it rejected (caught):           75/107 (70.1%, 95% 60.8 to 77.9%)
  precision: 75/363 (20.7%, 95% 16.8 to 25.1%)
```

That output is a real run of `examples/overlap-checker.jsonl`, a keyless checker that passes an
answer when a quarter of the question's words appear in it. It catches most of the downvoted
answers and rejects half the correct ones. That is what a keyless check does on answers it did not
write, and it is the number the corpus exists to produce.

A verdicts file is JSONL, one object per item: `{"answer_id": "a-123", "verdict": "pass"}`. `pass`
means the checker accepted the answer. Items with no verdict are reported as unjudged and never
counted as passes.

## What the labels are, and what they are not

`corpus/labels-community.jsonl` is the community's own signal: accepted, high score, downvoted.
**It selected the items; it is not evidence that they are right.** On the 50-item blind sample, a
reader judged 9 of 25 downvoted answers wrong: the downvote is a weak signal, and an answer with
one downvote is as likely to be merely unpopular as incorrect. So the wrong side is a candidate
pool, and any rate computed against it is a rate against a selector. Where a reader's labels exist,
use them (`blind/labels-r1.jsonl`), and read `AGREEMENT.md` for what they can carry.

`--harsher` restricts the wrong side to answers the community downvoted twice or more (63 items),
which is the cleanest wrong subset this corpus has.

## The blind sample and the agreement number

`blind/blind-sample.jsonl` is 50 items drawn deterministically by the sha256 of the answer id,
twenty-five from each stratum, shuffled so the strata do not sit in blocks. It carries the
question, the answer, the author id and the two source URLs. **It carries no verdict of any kind:
no label, no score, no accepted mark.** The mapping from a blind item to its answer is in
`blind/manifest.json`, which holds no labels either.

Two readers label it independently, and neither reads the other's file before writing their own.
The first reader's labels are committed in `blind/labels-r1.jsonl`; the commitment to them is
`blind/labels-r1.sha256`, published in the same commit as the sample, so the labels cannot have
been changed after the second reader's file arrived. `agreement.py` computes raw agreement and
Cohen's kappa from the pair, with the count each rate is out of.

Blindness here is procedural, not enforced: the files are in one public repository, and a reader
who opens the other file has given up the only thing the sample is for. The commit order and the
published hash are the evidence that it was kept.

## What this corpus cannot tell you

- **It is one site and one subject.** money.stackexchange.com, personal finance, English. A grader
  that does well here has not been measured on code, on tables, or on any other language.
- **The community signal is a selector.** Measured on the sample: 24 of 25 accepted or high-scored
  answers were judged correct, and 9 of 25 downvoted answers were judged wrong. The two sides are
  not equally reliable, and the corpus says so where it prints a rate.
- **The answers are dated.** Accepted answers go stale: a 2014 answer about savings rates can be
  right about 2014 and wrong now. Nothing here checks an answer against today.
- **A correct answer is not a good answer.** Two answers can both be correct and disagree about
  what matters; that is the interesting case, and it is why S1 exists, but this corpus does not
  rank them.
- **No item was written to be hard.** They are the most voted questions on the site, which means
  popular, not difficult.

## Licence, and where it stops

The corpus data under `corpus/`, `blind/` and `data/` is other people's writing, redistributed
under **CC BY-SA 4.0**. `data/LICENSE` is that licence and `data/NOTICE` attributes every answer
to its author and source URL. The code in this repository is MIT (`LICENSE`). The two are kept in
separate directories on purpose: the share-alike obligation covers the data, not the tooling that
reads it. If you reuse the data, you carry the same obligation; if you reuse the code, you do not.

## Rebuilding it

```console
$ python3 fetch.py --site money --discover 400 --out data/raw   # about 30 API requests
$ python3 build.py --raw data/raw --out corpus --limit 300
$ python3 sample.py --corpus corpus --out blind --n 25
```

`fetch.py` caches the raw API pages, so a reader can fetch the same ids and compare our copy with
the live one. `build.py` selects and writes; it labels nothing. `sample.py` draws the blind sample.
The selection rules are in `PROTOCOL.md`, written before any of this ran.
