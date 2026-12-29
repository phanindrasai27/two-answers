# discriminate.py

Does the checker read, or does it only reject?

    python3 discriminate.py strata/writing/runs/grader-107-groq.jsonl
    python3 discriminate.py --bar
    python3 discriminate.py --entry strata/writing/runs/grader-107-groq.jsonl

No dependencies, no key, no network, no clones. It reads the verdicts files and the
label files that are already committed.

## What it measures, and why not a rate

A reject rate answers "how often does it say no". A wall that rejects everything answers
that perfectly, so the rate cannot tell a heavy-handed reader from a broken one.

Balanced accuracy answers "given one correct answer and one incorrect answer, how often does
it call the incorrect one wrong". A wall answers that at chance. It is `(TPR + TNR) / 2`.
For a yes/no verdict the area under that single point's ROC is the same number, so both names
are true here; the reason to say balanced accuracy is that there is one operating point and no
curve to integrate.

Every rate is printed over a named set, with the unjudged items counted and never counted as
passes: the two sets that carry the question are "both readers call correct" (38) and "neither
reader calls correct" (30), and the pass of record (70) and the union (77) are printed beside
them so no rate travels without its set.

## The bar, and where it comes from

`--bar` prints it: the two label sources' balanced accuracy against each other on the same 107,
0.677 one way and 0.664 the other, and the bar is the lower of the two, so it cannot be cleared
by choosing the flattering direction. A checker that does not reach the readers' own
reproducibility has not been shown to read, whatever its catch rate.

This is deliberately not a convenient number. An earlier draft used 0.60 because it was round.

## Exit codes

- `0` clears the bar.
- `1` below the bar, and the output names the file, the line and the claim the number is quoted
  in support of. Today that is `strata/writing/RESULTS-model-107.md:22`, "The shape of the
  failure is a strict grader, not a blind one": the run cannot separate that from a checker that
  rejects long, fluent answers.
- `3` cannot score: a side has no judged items, or a file is missing.

## The ledger entry

`--entry` prints the record a numbers ledger can carry: the value, the population, both
denominators, the command, the token to read the number from (`balanced accuracy`), the bar and
its own command, and the file, line and claim the number is quoted for. A ledger that matches a
number to a command by the token before it, rather than by position, can carry this unchanged.

## What would make it wrong

- **If the two label sources are not independent enough to set a bar.** They are the author's
  pass and one independent read; their agreement is the ceiling, and a shared blind spot lowers
  the bar rather than raising it.
- **If 30 judged of 38 is a biased subset.** The eight unjudged are not random, they are the ones
  the run did not reach. The interval is wide because of that, and it is reported.
- **If the claim it reds on is right for another reason.** The tool reds on the sentence, not on
  the pass line: the pass-line failure stands on any denominator, because 22 false alarms exceed
  one by 21.
