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

## How the run is executed, recorded rather than left in a transcript

FreeAI answered this prompt in 28 to 110 seconds a call during the morning of 29 December and in
two to five minutes a call by that evening, so a single stream over 107 items did not fit the time
available before the 31 December report. From 21:41 on the 29th the run is executed as **two
parallel streams over disjoint id sets**, each item asked once, same prompt, same provider, same
`max_tokens`, same answer cap. Nothing about the instrument changed; the streams are disjoint by
construction (`--only` over alternating ids of the unjudged set), so no item can be asked twice, and
the record is append-only and resumes by id.

This does not change what the run measures. It does change one thing that is worth stating: the
provider sees two concurrent requests rather than one, so if a rate limit ever bites, it bites both
streams. A slow run is reported as slow, and an unfinished run is reported as unfinished with its
count judged - neither is a reason to move the line.

## A transport timeout raised mid-run, recorded

The socket timeout was 150 seconds, the first instrument's value. From 21:40 on 29 December roughly
half of all calls were ending in `The read operation timed out`: the provider was answering in two
to five minutes, so calls that were going to answer were being cut and re-asked. At 22:12 the
timeout was raised to **240 seconds** for this instrument only. It is a transport setting and not
the instrument - the prompt, the route, `max_tokens`, the item set and the pass line are untouched -
but a run whose transport changed halfway is two runs unless the change is written down, so it is
here, with the time it happened. Every row written from 22:12 is under the 240-second setting; the
rows before it were under 150, and the record's run row still carries 150 because the header was
written once at the start.

## What the line can and cannot tell apart, written before any verdict I had not seen

The cross-review classified the false alarms the first instrument raised, and they are not one kind
of failure. On the agreed-correct set FreeAI's 32 split **26 rejected for a named false claim and 6
for answering a different question**; Groq's 22 split **20 and 2**. Eight of the 54 are relevance
disagreements, which the labels-versus-prompt gap does not explain.

That matters for this line, and it is written down now rather than explained afterwards. **The quote
requirement is expected to act on the first class and not on the second**: a model that thinks an
answer is off-topic can quote a sentence and reject on it, so requiring a quote gives it nothing to
stop for. If the requirement removes the false-claim rejections and leaves the relevance ones, this
instrument lands at about **7 false alarms of 38** on those six items alone - under the line of 8,
with no headroom, having fixed the mechanism named and not the failures it did not name.

So the line is read for both things at once, in advance:

- **If the false alarms collapse to the relevance ones alone** - roughly 7 of 38, all of them
  answers rejected for the wrong question rather than for a false claim - then the mechanism is
  confirmed, the residual is a separate finding about the task, and this instrument passes with no
  headroom and says so.
- **If they do not collapse** - if false-claim rejections survive in numbers - then asking for a
  bare verdict was not the cause, the diagnosis in `RESULTS-model-107.md` is wrong, and this
  instrument fails its line at 8.

The failure is reported with the split printed, by class, for every provider, so a reader can see
which kind of false alarm survived rather than only how many.

## The record carries its own settings

A number that cannot be re-derived from the artefact is unverified, so the record itself now holds a
`setting` row for each change, with the time: the timeout going 150 to 240 at 22:12, the stream
count, and a settings row at the start of every pass naming the timeout, the model, `max_tokens`,
the quote threshold and the prompt fingerprint. The prose above says what happened; the record can
be recomputed without it.
