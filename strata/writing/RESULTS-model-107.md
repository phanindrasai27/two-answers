# The false-alarm half: 22 false alarms in 30 items, and the pass line fails

29 December 2026. Groq `openai/gpt-oss-120b`, the same frozen prompt, run over the 107 downvoted
answers that make up the wrong side of this corpus. This is the second clause of the pass line: at
most one false alarm on the answers two readers call correct.

**It fails, and not narrowly.** Of the 30 items judged so far that both readers call correct, Groq
rejected **22**. On the 51 judged items my own pass of record calls correct, it rejected **41**. On
the 25 judged items that pass calls wrong, a dodge or a non-answer, it caught **24**.

| measure | count |
|---|---|
| coverage | **76 of 107** verdicts (31 items not yet run) |
| false alarms, both readers call correct | **22 of 30 judged** (38 in the set) |
| false alarms, my pass of record calls correct | 41 of 51 judged (70 in the set) |
| caught, wrong/dodge/non-answer | 24 of 25 judged (37 in the set) |
| tokens | 107-call run, ~650 per call |

**The verdict does not depend on the 31 items not yet run.** The clause allows one false alarm; 22
have already been recorded. Finishing the run cannot bring it back under the line.

**The shape of the failure is a strict grader, not a blind one.** It catches 24 of 25 wrong answers
and rejects 22 of 30 answers two readers call correct: on this stratum precision is 24 of 46, about
52%. On the eight written items the same model missed two and raised no false alarm. The two
measurements together say something the eight could not: the model errs toward rejection when the
answer is long, fluent and mostly right, which is exactly the population this corpus's wrong side
turns out to be - 70 of the 107 downvoted answers are correct in substance on my pass of record.

**A defect in the pass line as written, reported rather than corrected.** `grader.py` says "at most
one false alarm on the 67 answers two readers called correct". No label file supports 67: the two
readers both call **38** answers correct, my pass of record calls **70**, and the union is **77**.
The threshold has been applied unchanged; the denominator is reported here as all three, and the
clause needs restating in the file with the number the labels actually give. I have not changed it,
because a pass line edited after seeing the result is not a pass line.

**Recipe.** `python3 strata/writing/grader.py --record out.jsonl --provider groq --items wrongside
--pace 3 --budget 107 --key-file <vault path>`; answers capped at 3,000 characters with 4 of 107
capped, recorded in the run row; `max_tokens` 800; temperature 0; the prompt unchanged from the
eight-item run. The record is append-only and resumes by id, so the remaining 31 are a continuation
and not a rerun.

**Not done:** the 31 remaining items; the same run on FreeAI, which at ~40 to 60 seconds a call
would take roughly an hour and a half; and any third provider, which is out of scope by instruction.
