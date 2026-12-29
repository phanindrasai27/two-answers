# The second instrument's pass line, fixed before its first verdict

29 December 2026, written and committed before `grader_span.py` asked a model anything. The first
instrument's line is untouched and its result stands; this is a separate line for a separate claim.

## The claim being tested

`RESULTS-model-107.md` says the false-alarm failure belongs to the task: a bare one-line `ACCEPT` or
`REJECT` over a long, fluent, mostly-correct answer pulls a model toward rejection, because there is
something to object to in nearly every answer and the prompt asks for a verdict rather than a
comparison. On 107 downvoted answers FreeAI rejected 32 of the 37 it judged that both readers call
correct - 86.5%, 95% interval 72.0-94.1 - against a line that allows one.

If that diagnosis is right, requiring the model to **quote the exact words that are false** before
it may reject should cut the false alarms hard, because a rejection with nothing to point at is
recorded as an acceptance. If it is wrong - if the strictness is the model, or the answers, or
something the quote requirement cannot touch - the false alarms stay where they were.

## The numbers, fixed now

| clause | number | what breaking it means |
|---|---|---|
| false alarms on the 38 answers both readers call correct | **at most 8 of those judged** | **the falsification number.** More than 8 and the diagnosis is falsified: that is a drop of under 65 points from 86.5%, and a fifth of the agreed-correct answers still rejected is the same instrument with a receipt |
| catches on the 37 the pass of record does not call correct | **at least 28 of those judged** | below 28 the instrument bought its calm by accepting wrong answers: a trade, not a fix, and it does not rescue the diagnosis |
| coverage | **at least 95 of 107 judged** | below this every rate above is provisional and is reported as provisional |

The falsification number is **8**. It is named here, before the run, so it cannot be moved to meet
the result.

## Why this shape and not the pairwise one

The other candidate was to show the model two answers - the one under test and the pass of record's
own answer to the same question - and ask which is more correct. It is the weaker test of *this*
claim for three reasons. It changes the question from absolute to relative, so a pass would show
that comparison is easier than judgment, not that the bare verdict was the cause. It makes the
comparison depend on the pass of record's text, so a failure is ambiguous between the model and the
comparator. And it doubles the prompt and introduces a position effect that would need its own
control before any number meant anything. It remains a good test of a different claim, and it is not
run here.

## What a pass would not show

That the quoted span is the false one. A model that wants to reject can quote a true sentence and
reject on it; checking that would need a second judge, which is the thing under test. So a pass here
means the shape stopped rejections with nothing to point at. It does not mean the model found the
right sentence, and the result is reported with that limit beside it rather than under it.
