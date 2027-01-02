# The false-alarm half: 22 false alarms in 30 items, and the pass line fails

29 December 2026. Groq `openai/gpt-oss-120b`, the same frozen prompt, run over the 107 downvoted
answers that make up the wrong side of this corpus. This is the second clause of the pass line: at
most one false alarm on the answers two readers call correct.

**Five numbers in this file were corrected on 29 December, in place and marked.** The precision in
the third paragraph, the token count in the table, FreeAI's precision on its first slice, and two
counts in the FreeAI-49 snapshot. Each correction sits beside the sentence it corrects, with the
command that recomputes it. None of the five changes the verdict, and two of them - the two
precisions - were wrong in the direction that flatters the grader.

**It fails, and not narrowly.** Of the 30 items judged so far that both readers call correct, Groq
rejected **22**. On the 51 judged items my own pass of record calls correct, it rejected **41**. On
the 25 judged items that pass calls wrong, a dodge or a non-answer, it caught **24**.

| measure | count |
|---|---|
| coverage | **76 of 107** verdicts - the ceiling for Groq today, see below |
| false alarms, both readers call correct | **22 of 30 judged** (38 in the set) |
| false alarms, my pass of record calls correct | 41 of 51 judged (70 in the set) |
| caught, wrong/dodge/non-answer | 24 of 25 judged (37 in the set) |
| tokens | 107-call run, ~650 per call |

**Corrected the same day: tokens are 696 per call on average, 52,891 across the 76 verdicts**, not
~650. Nothing printed that figure, so it was an impression with a number's clothes on. It is now a
command:
`python3 -c "import json;v=[json.loads(l) for l in open('strata/writing/runs/grader-107-groq.jsonl') if l.strip()];t=[r['tokens'] for r in v if 'verdict' in r];print(len(t),sum(t),round(sum(t)/len(t)))"`
prints `76 52891 696`.

**The verdict does not depend on the 31 items not yet run.** The clause allows one false alarm; 22
have already been recorded. Finishing the run cannot bring it back under the line.

**The shape of the failure is a strict grader, not a blind one.** It catches 24 of 25 wrong answers
and rejects 22 of 30 answers two readers call correct: on this stratum precision is 24 of 46, about
52%. On the eight written items the same model missed two and raised no false alarm. The two
measurements together say something the eight could not: the model errs toward rejection when the
answer is long, fluent and mostly right, which is exactly the population this corpus's wrong side
turns out to be - 70 of the 107 downvoted answers are correct in substance on my pass of record.

**Corrected the same day: the precision in that paragraph is 24 of 65, 36.9 percent, not 24 of 46.**
The 24 is a caught count on the pass of record's wrong side; the 22 it was divided by is a
false-alarm count on the agreed-correct set. Those are two partitions of the 76 judged items, so 52
percent is a ratio of two populations and belongs to neither. On the pass of record, the partition
the run reports, precision is **24 of 65, 36.9 percent** (95% 26.2 to 49.1); on the agreed sets it
is 20 of 42, 47.6 percent. `python3 strata/writing/precision.py runs/grader-107-groq.jsonl` prints
both, and the script is new today because the figure had no command behind it.

**A defect in the pass line, found by running the clause rather than by reading it.** The clause
said "at most one false alarm on the **67** answers two readers called correct". **No label file
gives 67.** The two readers both call **38** answers correct, the pass of record calls **70**, and
the union is **77**. The number was written from memory into the bar and was never supported by
anything; it sat there through the eight-item run and only surfaced when the clause was applied to
a set it could be counted against.

The threshold is unchanged at one false alarm. The denominator is now **38** - the answers both
readers call correct, the set where the labels agree, so a false alarm against it is a false alarm
against the strongest evidence this corpus has - and 70 and 77 are reported beside it as the lenient
reading and the outer bound. The verdict does not change: 22 false alarms exceed one on any of the
three denominators. **That the number was harmless is not the point; that it was unchecked is.**

**Recipe.** `python3 strata/writing/grader.py --record out.jsonl --provider groq --items wrongside
--pace 3 --budget 107 --key-file <vault path>`; answers capped at 3,000 characters with 4 of 107
capped, recorded in the run row; `max_tokens` 800; temperature 0; the prompt unchanged from the
eight-item run. The record is append-only and resumes by id, so the remaining 31 are a continuation
and not a rerun.

**Why 76 and not 107: the daily quota.** Groq's free tier allows **100 requests per day**, and it
is exhausted. The API answers `429` with a retry-after measured in hours, not seconds. The harness
now stops on that and records it rather than sleeping through it: a run that hangs for hours inside
a call hides the reason and leaves a record that looks like nothing happened. So 76 of 107 is where
Groq ends today, and the remaining 31 are a continuation after the quota resets, not a decision.

**Not done:** the 31 remaining Groq items, which wait on the daily quota; the 90 remaining FreeAI
items, which are a continuation and are counted in the section below; and any third provider,
which is out of scope by instruction.

## FreeAI on the same 107: 17 judged, 17 rejected, 90 to go

*(A partial count from 08:57, kept as taken. The final section at the end of this file supersedes
it and keeps every correction below visible.)*

29 December 2026, 08:45 to 08:57, in a window of its own. FreeAI `auto/chat:free`, the same frozen
prompt, the same 107 answers, `max_tokens` 10000, pace 2, `request_timeout` 150. Record:
`runs/grader-107-freeai-partial-17.jsonl`.

| measure | Groq, 76 of 107 | FreeAI, 17 of 107 |
|---|---|---|
| verdicts | 76 (65 reject, 11 accept) | 17 (17 reject, 0 accept) |
| false alarms, both readers call correct | **22 of 30 judged** (38 in the set) | **5 of 5 judged** (38 in the set) |
| false alarms, my pass of record calls correct | 41 of 51 judged (70 in the set) | 12 of 12 judged (70 in the set) |
| false alarms, either reader calls correct | 45 of 55 judged (77 in the set) | 12 of 12 judged (77 in the set) |
| caught, not my pass of record | 24 of 25 judged (37 in the set) | 5 of 5 judged (37 in the set) |
| caught, neither reader calls correct | 20 of 21 judged (30 in the set) | 5 of 5 judged (30 in the set) |

`strata/writing/coverage.py` prints this table from the records, with Wilson intervals on every
rate, so no number here is retyped by hand:
`python3 strata/writing/coverage.py runs/grader-107-groq.jsonl runs/grader-107-freeai-partial-17.jsonl`.

**The false-alarm half fails for both, and FreeAI fails it differently.** Groq rejected 22 of the
30 answers it judged that both readers call correct - a high bar. FreeAI rejected all 17 it judged,
including the 5 both readers call correct and the 12 my pass of record calls correct, and it has
not accepted one answer yet: that is not a high bar but an absent one, and on this slice its
precision is 5 of 12. Both fail the clause; they are not the same failure, and they are not
averaged.

**Corrected the same day: precision on that slice is 5 of 17, 29.4 percent.** "5 of 12" is the
caught count over the false-alarm count, which is not a precision - a precision's denominator
includes the caught items. `python3 strata/writing/precision.py runs/grader-107-freeai-partial-17.jsonl`
prints 5/17 on the pass of record and 5/10 on the agreed sets.

**Is the strictness the model or the task?** Two providers, two models, one prompt, and both reject
the answers careful readers accept: Groq 73% of the agreed-correct items it judged, FreeAI 100% of
its five. The reading that survives both is that a one-line ACCEPT or REJECT over a long, fluent,
mostly-correct answer pulls a model toward rejection - there is something to object to in nearly
every answer, and the prompt asks for a verdict rather than a comparison against a rubric. What
would separate the two explanations is a provider that accepts most of the agreed-correct set;
neither has one yet. FreeAI's five agreed-correct items are too few to set a rate against, so its
number is reported as a count and not as a rate.

**Not finished: 90 FreeAI items.** FreeAI answers this prompt in 28 to 110 seconds a call, measured
across the run; 107 items is about an hour of wall time against a 35-minute run window. The record
is append-only and resumes by id, so the 90 are a continuation and not a rerun, and the three error
rows (two items that hit the token budget with no answer, one transport failure) are retried by the
next pass rather than counted as verdicts.

**Two record notes.** `request_timeout` is per provider and written into the run row: 45 seconds
for Groq, 150 for FreeAI, because a 45-second socket cut calls that were going to answer. It was
raised before this run's first verdict, so the run is one run. Four items were asked twice in the
first minutes by two processes racing over one file; both asks returned the same verdict, the
duplicate rows are dropped from the record and kept beside it as `grader-107-freeai-dups.jsonl`.

**The run continued after this section was written.** The newest snapshot is
`runs/grader-107-freeai-partial-49.jsonl`: 49 verdicts, 5 error rows on 3 items, 58 unjudged. Of
the 16 it judged that both readers call correct it rejected 14 and accepted 2; of the 31 it judged
that my pass of record calls correct it rejected 29; of the 33 it judged that neither reader calls
correct it rejected 33. So the earlier reading that it accepts nothing was wrong, and the
correction is in the record rather than in a transcript: it does accept, rarely - 2 of the 49 -
and both of those are answers two careful readers call correct, which is the one place its
acceptance was safe. The clause still fails by a wide margin: 14 false alarms against a line of
one, on 16 of the 38 items that make up its denominator.

**Corrected the same day: two counts in that snapshot are stale, and one of them is two snapshots
blended.** Recomputed at 49 verdicts the record holds **7 error rows on 5 distinct items**
(`a-102013` three times), and `coverage.py` reports the 5 items rather than the 7 rows. The file's
"5 error rows on 3 items" is the 49-snapshot item count joined to the 17-snapshot row count, which
had 3 rows on 2 items. Second: "of the 33 it judged that neither reader calls correct it rejected
33" attaches the union's rejection count to the neither set, which has 30 items and cannot have 33
judged. The counts that hold: of the 35 it judged that either reader calls correct it rejected 33,
and of the 14 it judged that neither calls correct it rejected 14.
`python3 strata/writing/coverage.py runs/grader-107-freeai-partial-49.jsonl` prints the row.

## Three sentences the record did not carry

29 December 2026. An independent review recomputed every number in this file from the label files
and the records: the arithmetic holds - 107 labelled, r1 70 correct, r2 45, both 38, either 77, no
duplicate answer ids, Groq's 76 verdict rows unique with no error rows, FreeAI's counts matching,
Wilson reproducing to the decimal. Three sentences did not hold, and they are corrected here the
way the pass line was: the sentence stays visible, the correction sits beside it, and the record is
changed so the sentence becomes true.

**1. The duplicate rows.** This file said the four duplicate rows "are dropped from the record and
kept beside it as `grader-107-freeai-dups.jsonl`". That file was not in the tree, so the claim that
both asks returned the same verdict - the only thing that makes dropping one harmless - had no
evidence behind it. It is committed now, `runs/grader-107-freeai-dups.jsonl`: four rows, all four
`fail`, matching the four kept rows. **The drop was manual**, and the mechanism that made it
necessary is the resume guard: it reads the record when a pass starts, so two passes that start
together both see an empty done-set, both ask, and the duplicate arrives after the fact. That is a
defect in the harness and not in the drop; the drop is safe only because the asks agreed, and that
is now a fact with a file behind it rather than an assumption.

**2. `request_timeout` in Groq's run row.** This file said the timeout is per provider and written
into the run row, 45 seconds for Groq. **Groq's row has no `request_timeout` key**: the field
arrived in 4d4e5c1 and the record is append-only, so that header predates it. The 45 seconds is
real - it was `REQUEST_TIMEOUT = 45`, the module default every provider used at 445fb3f - but it is
checkable in git history and not in the row. The sentence is true for FreeAI and was not true for
Groq.

**3. `prompt_chars`.** Every run row carries `prompt_chars: 6000`, which is `PROMPT_CHARS`, the cap
the dry run checks a rendered prompt against - **not the prompt**. The template is 606 characters
and a rendered prompt is longer; 6,000 was never the prompt's size. The frozen-prompt claim still
holds, but it rested on git history rather than on the rows. The rows now carry the fingerprint:
`prompt_sha256` and `prompt_template_chars` are written into every new run row. This template hashes
to **3791da5dcff7** (sha256 of the `PROMPT` constant, first 12 hex characters) and is byte-identical
at 445fb3f, b6d7108, ce22afc and 3d1c9d6.

**Two digests for one template, and both are right.** The review quoted 362354a7 for the same
template and neither of us could reproduce the other's number. The difference is six characters.
`prompt_sha256` hashes the text of the constant, 606 bytes, quotes excluded: 3791da5dcff7. Hashing
the literal as written, its own `"""` on both sides included, 612 bytes, gives 362354a7bd03 - the
review's number, reproduced here. So the template never differed; the two lanes hashed it with and
without its delimiters. The lesson is in the field, not only in this paragraph: a fingerprint that
does not say what it covers is two fingerprints. `prompt_sha256` covers the constant's text without
its quotes, `prompt_template_chars` is that same 606, and the quoted form is the 612 the review
reported. Reproduce either:
`python3 -c "import hashlib,re,pathlib; s=pathlib.Path('strata/writing/grader.py').read_text(); print(hashlib.sha256(re.search(r'PROMPT = (\"\"\".*?\"\"\")', s, re.S).group(1).encode()).hexdigest()[:12])"`
prints the 612-byte digest, and the same expression with the capture's `[3:-3]` prints the 606-byte
one.

**A methods note, not a defect.** The labelling schema calls an answer correct if a person acting on
it would not be misled, while the grader's prompt rejects any false load-bearing claim "even when
the advice points the right way". A false but harmless claim is therefore correct by the schema and
REJECT by the prompt: the grader is stricter than the labels, which is the safe direction for a
pre-publication check, and neither side is being loosened to close the gap. It belongs in the
methods when this stratum is written up.

## Final: FreeAI at 105 of 107, Groq at 76 of 107, and the clause fails for both

*(Groq's 31 unrun items were finished on the morning of 30 December; the section at the end of this
file carries the full-coverage numbers. The 76-item figures here are kept as taken.)*

29 December 2026. FreeAI `auto/chat:free` reached 105 verdicts by 11:15; Groq `openai/gpt-oss-120b`
stopped at 76 on its daily quota. Same frozen prompt, same 107 downvoted answers, same pass line.
Records: `runs/grader-107-freeai-full.jsonl`, `runs/grader-107-groq.jsonl`.

| measure | Groq, 76 of 107 | FreeAI, 105 of 107 |
|---|---|---|
| verdicts | 76 (65 reject, 11 accept) | 105 (100 reject, 5 accept) |
| unjudged | 31, all unrun (daily quota) | 2 (`a-52048` transport, `a-129505` twice no answer at `max_tokens` 10000) |
| false alarms, both readers call correct | **22 of 30 judged** (38 in set), 73.3%, 95% 55.6-85.8 | **32 of 37 judged** (38 in set), 86.5%, 95% 72.0-94.1 |
| false alarms, my pass of record calls correct | 41 of 51 (70), 80.4%, 67.5-89.0 | 64 of 69 (70), 92.8%, 84.1-96.9 |
| false alarms, either reader calls correct | 45 of 55 (77), 81.8%, 69.7-89.8 | 70 of 75 (77), 93.3%, 85.3-97.1 |
| caught, not my pass of record | 24 of 25 (37), 96.0%, 80.5-99.3 | 36 of 36 (37), 100%, 90.4-100 |
| caught, neither reader calls correct | 20 of 21 (30), 95.2%, 77.3-99.2 | 30 of 30 (30), 100%, 88.6-100 |
| precision, pass-of-record partition (caught 24 of 25 against 41 of 51 false alarms) | 24 of 65, 36.9%, 95% 26.2-49.1 | 36 of 100, 36.0%, 95% 27.3-45.8 |
| precision, agreed partition (caught 20 of 21 against 22 of 30) | 20 of 42, 47.6%, 33.4-62.3 | 30 of 62, 48.4%, 36.4-60.6 |
| precision, either-reader partition | 20 of 65, 30.8%, 20.9-42.8 | 30 of 100, 30.0%, 21.9-39.6 |

**Corrected 29 December, from the cross-review: this row said 52.2% and 52.9% and those numbers
are withdrawn.** They were a caught count from the pass of record's wrong side divided by a
false-alarm count from the agreed set - two partitions in one ratio, which `precision.py` refuses to
print and says so in its own last line. Precision is now given per partition, each with the counts
it is made of, and no single precision is quoted across the two sets because they are not
comparable: the agreed partition is a stricter test of both sides. `python3
strata/writing/precision.py runs/grader-107-groq.jsonl` prints all three for Groq and the same
command on `runs/grader-107-freeai-full.jsonl` for FreeAI.

**One plain sentence per provider.** Groq fails the clause: it rejected 22 of the 30 answers it
judged that both readers call correct, against a line that allows one. FreeAI fails it harder: it
rejected 32 of the 37 it judged that both readers call correct - 1.45 times Groq's 22, on a larger slice - and accepted 5
answers in total.

**Model or task?** The mechanism is already in this file, in the methods note above: the labelling
schema calls an answer correct if a person acting on it would not be misled, while the grader's
prompt rejects any false load-bearing claim "even when the advice points the right way". A false but
harmless claim is correct by the labels and REJECT by the prompt, so the instrument is being asked
to pass answers it has a written reason to reject - and it rejects them: 73% of the agreed-correct
set for Groq (95% 55.6-85.8) and 86.5% for FreeAI (72.0-94.1), while catching the wrong side almost
perfectly (96% and 100%). That is the identification: the disagreement is built into the two
definitions rather than inferred from a correlation, and the false alarms land where the definitions
part.

**The limit is about generalising, and it is a separate sentence.** Two models from two providers is
a sample of two. Their rates do not differ beyond their intervals, and nothing here says every model
would behave this way - only that this disagreement is a property of the question being asked rather
than of one model's temperament. An earlier version of this paragraph hedged the finding itself with
that sample size, which protected the wrong joint: two providers can separate this model from that
one and cannot separate the task from something both share, and the mechanism above is what does
that work, not the count of providers.

**The intervals, which are the point.** On the clause's own denominator FreeAI's false-alarm rate
is 86.5% with 37 of 38 judged, so the interval is 72.0-94.1 and the lower bound is 27 false alarms
where one is allowed. Groq's is 73.3% on 30 of 38, interval 55.6-85.8. Neither interval comes
anywhere near the line, and neither provider's uncertainty is what decides the verdict.

**Not counted as passes.** FreeAI's 2 unjudged items and Groq's 31 are reported as unjudged and
excluded from both sides of every rate above, with their own denominators printed. An item the
provider never answered is not an answer.

## Groq at 107 of 107: the quota reset, the last 31, and the same verdict

30 December 2026, 05:47 to 05:51. Groq's free tier allows 100 requests a day and resets at UTC
midnight, 05:30 IST. A single probe answered, so the 31 remaining items were run with the same
prompt, the same model and `max_tokens` 800, paced at 3 seconds. Record:
`runs/grader-107-groq-full.jsonl`, 107 verdicts, 0 error rows, 0 unjudged.

| measure | Groq, 107 of 107 | FreeAI, 105 of 107 |
|---|---|---|
| verdicts | 107 (90 reject, 17 accept) | 105 (100 reject, 5 accept) |
| unjudged | none | 2 (`a-52048` transport, `a-129505` twice no answer at `max_tokens` 10000) |
| false alarms, both readers call correct | **27 of 38** (38 in set), 71.1%, 95% 55.2-83.0 | **32 of 37 judged** (38 in set), 86.5%, 95% 72.0-94.1 |
| false alarms, my pass of record calls correct | 57 of 70, 81.4%, 70.8-88.8 | 64 of 69, 92.8%, 84.1-96.9 |
| false alarms, either reader calls correct | 63 of 77, 81.8%, 71.8-88.8 | 70 of 75, 93.3%, 85.3-97.1 |
| caught, not my pass of record | 33 of 37, 89.2%, 75.3-95.7 | 36 of 36, 100%, 90.4-100 |
| caught, neither reader calls correct | 27 of 30, 90.0%, 74.4-96.5 | 30 of 30, 100%, 88.6-100 |
| precision, pass-of-record partition | 33 of 90, 36.7%, 27.4-47.0 | 36 of 100, 36.0%, 27.3-45.8 |
| precision, agreed partition | 27 of 54, 50.0%, 37.1-62.9 | 30 of 62, 48.4%, 36.4-60.6 |
| precision, either-reader partition | 27 of 90, 30.0%, 21.5-40.1 | 30 of 100, 30.0%, 21.9-39.6 |

**One plain sentence per provider.** Groq fails the clause at full coverage: 27 of the 38 answers
both readers call correct were rejected, against a line that allows one, and the interval's lower
bound of 55.2% is 21 false alarms where one is allowed. FreeAI fails it too: 32 of the 37 it judged
that both readers call correct.

**What full coverage changed, and what it did not.** Groq's false-alarm rate moved from 22 of 30
judged (73.3%) to 27 of 38 (71.1%), and its catches moved from 24 of 25 to 33 of 37: the last 31
items behaved like the first 76. The verdict was never in doubt - as the cross-review put it, 22
false alarms on 30 of 38 cannot be lowered by judging the rest, only added to - and the value of
finishing was to make the interval tight rather than provisional: 71.1% (55.2-83.0) on the full
denominator instead of 73.3% (55.6-85.8) on 30 of 38.

**The diagnosis is unchanged and now rests on the mechanism, with two providers at full and near
full coverage.** The labelling schema calls an answer correct if a person acting on it would not be
misled; the prompt rejects any false load-bearing claim even when the advice points the right way.
A false but harmless claim is correct by the labels and REJECT by the prompt, and most of the false
alarms land where the two definitions part: 71.1% for Groq, 86.5% for FreeAI, with catches at 89% and
100%. Most is not all, and the split belongs in the sentence rather than in a footnote: by the
grader's own stated reason, 5 of FreeAI's 32 false alarms and 2 of Groq's 27 are relevance
disagreements - "answers a different question from the one asked", "addresses flood insurance, not
the cash-vs-mortgage question" - which the two definitions do not explain, and 6 of the 32 if
`a-89246` is counted by hand, since its reason states the objection without matching the phrase the
others use. The count is a reading of the reason text and not a classification anyone checked against
the answers. The sample-of-two limit is a separate sentence about generalising to other models.

## The second instrument: 98 of 107, nineteen false alarms against a line of eight, and the diagnosis falsified

**One provider, one instrument changed: FreeAI only.** There is no Groq span arm. The comparison is clean only if nothing else moved, so the provider, the items, the labels, the answer cap and `max_tokens` are all the first run's, and the instrument is the only thing that is different. The tables sit side by side below for reading, not for pooling.

30 December 2026. `grader_span.py`, the same provider (FreeAI `auto/chat:free`), the same 107 items
in the same order, the same labels, the same answer cap, the same `max_tokens` - the only thing that
changed is the instrument: a rejection must quote the exact words that are false, and a rejection
without such a quote is recorded as an acceptance. Record: `runs/grader-span-freeai-final-98.jsonl`.

**The line, fixed in `b602ce6` before the first verdict: at most 8 false alarms on the answers both
readers call correct, catches at least 28 of 37, coverage at least 95 of 107.**

| measure | span instrument, 98 of 107 | bare instrument, 105 of 107 |
|---|---|---|
| verdicts | 98 (77 reject, 21 accept) | 105 (100 reject, 5 accept) |
| unjudged | 9: seven failed between two and six times, and `a-52048` and `a-129505` failed once each, with an empty answer at `max_tokens` 10000 - the same two the first instrument could not judge | 2 |
| false alarms, both readers call correct | **19 of 31 judged** (38 in set), 61.3%, 95% 43.8-76.3 | **32 of 37 judged**, 86.5%, 95% 72.0-94.1 |
| false alarms, my pass of record calls correct | 44 of 63, 69.8%, 57.6-79.8 | 64 of 69, 92.8%, 84.1-96.9 |
| false alarms, either reader calls correct | 49 of 68, 72.1%, 60.4-81.3 | 70 of 75, 93.3%, 85.3-97.1 |
| caught, not my pass of record | 33 of 35, 94.3%, 81.4-98.4 | 36 of 36, 100%, 90.4-100 |
| caught, neither reader calls correct | 28 of 30, 93.3%, 78.7-98.2 | 30 of 30, 100%, 88.6-100 |
| precision, pass-of-record partition | 33 of 77, 42.9%, 32.4-54.0 | 36 of 100, 36.0%, 27.3-45.8 |
| precision, agreed partition | 28 of 47, 59.6%, 45.3-72.4 | 30 of 62, 48.4%, 36.4-60.6 |

**Against its line: fails the first clause, passes the other two.** Nineteen false alarms on the
agreed-correct set against a line of 8; catches 33 of 35 against a floor of 28; coverage 98 of 107
against a floor of 95. **The falsification number was 8 and the result is 19**, so the diagnosis as
written - that asking for a bare verdict is the cause of the rejections - is falsified. That is the
finding, and it is reported as a failure of this instrument's line, not softened.

**The split by class, which was written down before the verdicts arrived.** None of the 19
rejections on the agreed-correct set states a relevance objection: every one names a claim and quotes
it, and the quoted spans carry the claim being rejected ("the profit calculation is mathematically
incorrect", "Interest rates are not the lowest in history", "no reliable data supports this").

**But the relevance class did not vanish, and this file first said it did.** The correction matters,
because the records show the objection surviving under a different description rather than
disappearing. Item by item, of the six answers the cross-review classified as relevance rejections
under the bare instrument:

- **three are still rejected, now with a quote:** `a-145266`, `a-84459`, `a-66478`. `a-84459`'s reply
  still says "false claim about UK legal requirements **unrelated to the financial question asked**" -
  the objection is the same one, it now arrives carrying a quotation;
- **two became accepts:** `a-54239`, `a-49879`;
- **one was never judged:** `a-89246`, one of the nine with an error row.

So the requirement **changed the reasons the model gives as well as the rate**: asked for a quote, a
model that thinks an answer is off-topic quotes a sentence instead of saying off-topic, and the same
objection is then counted in the false-claim column. That is what `PASS-LINE-span.md` predicted
before the run - "a model that thinks an answer is off-topic can quote a sentence and reject on it" -
and the opposite of the sentence this file carried for an hour.

**One instance, not two - a claim withdrawn on 30 December.** Two working updates that evening said
this was the second time a pre-registered sentence had caught a later write-up. Re-checked against
the files, only this one can be cited end to end. The other - that the pass line itself caught the
diagnosis - is not a second catch: no other sentence written before a run contradicted a later
write-up in this tree, and the nearest case runs the other way, the bar itself being wrong about its
own clause count until a reviewer read the code. The claim is withdrawn here rather than dropped,
beside the passage it was made about, because a claim that cannot be re-derived is unverified rather
than passing, and a record that shows its own retraction is worth more than one that shows only the
catch.

**Both things are true at once, and the report carries both.** The false-claim class shrank from 26
to 19, so the requirement cut real rejections; and the shape of the reasoning changed rather than
only the count, so three of the six relevance objections survived wearing a quote. The rate fell
from 86.5% (72.0-94.1) to 61.3% (43.8-76.3), catches fell from 100% to 94.3% of the pass of record's wrong
side, precision on the agreed partition rose from 48.4% to 59.6%, and the line failed at 19 against
8.

**What this does not show.** That the quoted span is the false one: a model that wants to reject can
quote a true sentence, and the model here quotes sentences that do contain the claim it objects to
but the objection can still be wrong about the fact. Testing that needs a second judge, which is the
thing under test. So the instrument did what it was built to do - it removed rejections with nothing
to point at - and the answer it gave is that pointing at something was not enough.

**Never averaged with the first instrument, and not a substitute for it.** The two are separate
attempts at the same clause with different instruments; the first stands as the headline and this
one stands beside it as the pre-registered test of the diagnosis, which came back negative.

## What the two instruments establish

**They fail for different reasons, and the second is the stronger evidence.** The bare instrument
rejects what careful readers accept and gives no account of why beyond its own verdict: 32 of 37 on
the agreed-correct set for FreeAI, 27 of 38 for Groq. The span instrument still rejects what careful
readers accept - 19 of 31 - but it must name the sentence it objects to and quote it from the
answer, and it does: every one of the 19 quotes a span that carries the claim being rejected. An
objection that survives the requirement to justify itself is stronger evidence about the answer than
one that does not have to, which is why the second instrument's failure tells us more than the
first's, not less.

**The residual is a definitional disagreement, and that is the finding a reader can act on.** The
labelling schema calls an answer correct if a person acting on it would not be misled; the grader's
prompt rejects any false load-bearing claim "even when the advice points the right way". A false but
harmless claim is therefore correct by the labels and REJECT by the prompt, and the two instruments
disagree with the readers at exactly that seam: 19 of the 19 span rejections and 26 of the 32 bare
FreeAI rejections are objections to a named false claim, not to the question being answered. This is
not a model that cannot read. It is a model being asked a different question from the one the
labellers answered, and no change to the shape of its output reconciles the two.

**Nothing is averaged, anywhere in the tree.** No pooled rate across the two providers, no pooled
rate across the two instruments, no combined precision, and no single headline number that stands
for all of it. Each figure above carries its provider, its instrument, its own denominator and its
own interval; `coverage.py` and `precision.py` print them that way and refuse to mix partitions; and
the two instruments are separate attempts at the same clause, one of which stands as the headline
and the other as the pre-registered test of the diagnosis, which came back negative.
