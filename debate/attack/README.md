# The defect the ledger passes

29 December 2026. Team two's answer to the room's fourth question: find a number whose command runs,
whose output contains the digits, and which is still the wrong measurement.

A ledger keyed on "the claim's number is a number the command prints" closes the reproducibility
defect and leaves this one open. Both instances below are in this repository today, both are printed
by a command that exits 0, and both would go green in a ledger.

## Instance one: one command, three denominators

`strata/writing/coverage.py` prints three false-alarm rates for the same run, because the corpus
supports three readings of "the answers a reader calls correct":

    false alarms on both readers correct: 22/30 (73.3%, 95% 55.6-85.8%) of 38 in the set
    false alarms on pass of record correct: 41/51 (80.4%, 95% 67.5-89.0%) of 70 in the set
    false alarms on either reader correct: 45/55 (81.8%, 95% 69.7-89.8%) of 77 in the set

"The grader rejects 73% of what careful readers call correct" is exactly what the command prints, and
it is the most favourable of the three readings for the grader. The sentence is true, reproducible,
and understates the failure by nine points. This is the same defect as the pass line's "1 of 67",
which was a denominator written from memory into a bar: the number was never the problem, the set it
was counted over was.

## Instance two: the number the command itself disowns

`strata/writing/grader.py --dry-run` prints `wrong answers it rejected (caught): 8/8 (100.0%)` and
`precision: 8/8 (100.0%)`, then prints, in the same output, that the labels were scored against
themselves and the number says nothing about a model. A claim of "catches 8 of 8 with precision 8 of
8" is reproducible by that command. The file says the number is degenerate; the ledger reads the
digits and not the disclaimer.

## The check

    python3 denominator.py claim-73.json      # RED, names the three denominators
    python3 denominator.py claim-8of8.json    # RED, quotes the command disowning the number
    python3 denominator.py claim-22of30.json  # GREEN, the denominator is named

A rate claim is accepted only when it carries its denominator. A bare percentage is accepted only if
the command prints no other rate of the same shape over a different set. A number whose own command
declares it degenerate is refused whatever its digits.

## What this does not catch, stated rather than implied

A claim that names its denominator, matches its command, and still measures the wrong population
passes. `22/30` is accepted here although the 30 is the set both readers call correct and the claim
does not say so in words the check can read. The rule closes the two defects that happened; it does
not close the class, and a ledger that claims to close the class is making the same mistake as the
instruments it audits.
