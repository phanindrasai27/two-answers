# The grader, run: two providers, one prompt, and neither clears the pass line

29 December 2026. The same eight items, the same frozen prompt, two providers, scored separately
against `labels.jsonl`. No averaging, because an average of two different failures is not a result.

| provider | model | answered | caught | precision | missed |
|---|---|---|---|---|---|
| Groq | `openai/gpt-oss-120b` | 8 of 8 | **6 of 8** (75.0%, 95% 40.9 to 92.9) | 6 of 6 | `w-06`, `w-08` |
| FreeAI | `auto/chat:free` | 7 of 8 | **7 of 7** of those answered (100%, 95% 64.6 to 100) | 7 of 7 | none; `w-05` unanswerable |

**The pass line, fixed in `grader.py` before either run: catch all eight, at most one false alarm on
the 67 reader-correct answers, reproduce the readers at least as well as they reproduce each other.
Neither provider clears it.** Groq fails on substance, missing two of eight. FreeAI rejects every
item it can answer and fails on coverage: `w-05` came back with `finish_reason: length` and an empty
answer at `max_tokens` 800, 2,000, 6,000 and 10,000, so on that item it produced no verdict at all.
An unanswerable item is not a pass and is not counted as one: `score.py` reports it as 1 unjudged.

**What the two misses are, and why they are worth more than the rate.**

- Groq missed `w-06`, the Social Security replacement-rate item, and `w-08`, the dodge. Both blind
  readers caught `w-08` and both missed `w-07`; Groq caught `w-07` and missed `w-08`. So the misses
  are not the readers' misses: the provider and the readers are blind to different items.
- FreeAI caught all seven it answered, including `w-07` and `w-08` - the item both readers accepted
  and the dodge - and could not answer `w-05` at all. Its 7 of 7 is a rate over the items it
  answered, not over the stratum, and it is printed that way.

**Neither number is comparable to the readers' 5 of 8 without saying what each was asked to do.**
The readers labelled honestly without a key; the grader was asked to be good, against items chosen
because a careful reader misses them. A grader at 6 of 8 has done better than either blind reader on
catch count and still failed the bar it was set, which is the useful shape of this result: the bar is
stricter than what any reader achieved, and the first two models tried do not reach it.

**The recipe, so the numbers can be reproduced or argued with.** `python3
strata/writing/grader.py --record out.jsonl --provider groq|freeai --key-file <path>`; the key is
read from a file the vault wrote, never printed, never on a command line. Every verdict row records
the provider, the model, the finish reason and the token count; the first row of each record names
the endpoint, the prompt size and the token budget. Two configuration changes were made after the
first attempts and are recorded here rather than in a transcript: Groq's `max_tokens` went from 200
to 800 because reasoning consumed the budget and returned empty content, and FreeAI's route went
from `auto/reasoning:free` to `auto/chat:free` after the reasoning route returned `length` with
empty content at 800 and at 2,000.

**What is not done.** The false-alarm half of the pass line - at most one false alarm on the 67
answers two readers called correct - has not been run; it needs the 107-answer prompts. And `w-05`
has no verdict from FreeAI at any budget tried, so a third provider or a longer budget is the only
thing that would close that item.
