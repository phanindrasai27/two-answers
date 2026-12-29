# discriminate.py

Does the checker read, or does it only reject?

    python3 discriminate.py strata/writing/runs/grader-107-groq.jsonl
    python3 discriminate.py --ceiling
    python3 discriminate.py --entry strata/writing/runs/grader-107-groq.jsonl

No dependencies, no key, no network, no clones. It reads the verdicts files and the label
files already committed.

## What it prints

Two facts that need no bar, each over a named set with its Wilson interval:

- how much of everything the checker rejects;
- how much of the answers two careful readers call correct it rejects;
- and the same for the pass of record, the neither-correct set and the union, so no rate
  travels without its set, and unjudged items are printed and never counted as passes.

Then the one statistic that would separate "strict" from "blind": balanced accuracy, "given
one answer both readers call correct and one neither calls correct, how often does it call the
incorrect one wrong". A wall answers that at chance, so unlike a reject rate it can fail. For
a yes/no verdict the area under that single point's ROC is the same number, so both names are
true; the reason to say balanced accuracy is that there is one operating point and no curve to
integrate.

## Why there is no bar

An earlier version failed a run below 0.664, the two label sources' balanced accuracy against
each other on the same 107. That number is not a ceiling for a grader and the tool now prints
why:

    $ python3 discriminate.py --ceiling
      pass of record scored against the agreed sets:   balanced accuracy 1.000 (38/38, 30/30)
      independent read scored against the agreed sets: balanced accuracy 1.000
      disputed items excluded by construction: 39

The agreed sets are defined by the two readers agreeing, so each reader is perfect on them by
construction. The only ceiling on this data is 1.000, and 0.664 is their disagreement across
all 107, including the 39 they dispute. Comparing a grader's separation on the agreed 68 with
the readers' disagreement across all 107 is two quantities wearing one name, which is the
defect this whole morning was about. So the tool prints the facts and says plainly that it
cannot separate a strict grader from a blind one without a statistic the run has not earned.

## The nulls, in the same frame

`--nulls` runs four rules that read no words, at the grader's own rejection count, over the same
51 judged items - the 30 both readers call correct and the 21 neither calls correct:

    $ python3 discriminate.py --nulls strata/writing/runs/grader-107-groq.jsonl
      grader                                0.6095
      reject the longest answers            0.5286
      reject the shortest answers           0.6095
      reject the longest average sentence   0.4881
      reject answers with no question mark  0.6262
      random at the same rejection count    median 0.4881, 5-95% 0.4071-0.5690, 4.5% at or above

Rejecting the shortest answers ties the grader to four places, rejecting answers with no question
mark beats it, and 4.5 percent of random rules at the same rejection count match it. The frame is
the one where both sides are agreed by both readers; the alternative puts the 25 answers the pass
of record calls correct but the independent read disputes onto the incorrect side, which encodes
one reader's judgement as truth. A null also has to run at the grader's own rejection count: a rule
that rejects 52 where the grader rejects 65 is not a null of this grader.

## Exit codes

- `0` nothing to break: the interval excludes chance and no anchored claim is contradicted.
- `1` either the interval includes chance, so the run establishes nothing about reading
  (FreeAI: 0.500-0.656), or the anchored line asserts a shape and the file reports no
  discrimination statistic (`RESULTS-model-107.md:22`, "The shape of the failure is a strict
  grader, not a blind one"). Both print which, and the two facts above stand regardless.
- `3` cannot score: a side has no judged items, or a file is missing.

## The ledger entry

`--entry` prints the record a ledger can carry: the value, the population, both denominators,
the command, the token to read the number from (`balanced accuracy`), `"bar": null`, and the
file, line and claim the number is quoted for. A ledger that matches a number to a command by
the token before it, rather than by position, can carry this unchanged.

## What would make it wrong

- **If the agreed sets are wrong.** They are two reads, not ground truth; the 39 disputed items
  are excluded by construction, and `blind/RECONCILIATION.md` is where they get resolved. Until
  that happens, every number here is conditional on the 68.
- **If 30 judged of 38 is a biased subset.** The eight unjudged are the ones the run never
  reached, which is what widens the interval to 0.517-0.700.
- **If the claim it reds on is right for another reason.** The tool reds on the sentence, not on
  the pass line: the pass-line failure stands on any denominator, because 22 false alarms exceed
  one by 21.
