**1. What is actually strong, and what is strong only because nobody has tested it.**

Strong, and checkable: the honesty inside the repositories, not the numbers on top. `undone/README.md` refuses its own number: "Eight cases is a pilot, not a rate, and no confidence interval belongs on it." `two-answers/AGREEMENT.md` prints a 64% human ceiling beside every rate.

Strong only because untested: the review function. No catch rate, no false-alarm rate, no corpus the standing peer review was ever scored on. Twelve instances of one defect is a sample of what the reviewer found, not of what it can find. And the grid has no artifact: `evidence/README.md` says every count lives in the repository that measured it, yet 101 of 104 has no file behind it I could find.

**2. The three biggest loopholes, each named specifically enough that someone could go and check it.**

(a) The relay has no second lane, and this morning it was wrong twice. My brief says two readers agree on 38 and that 42% of the wrong side is not wrong. `AGREEMENT.md` gives 32 of 50; 38 is the count of items either reader called correct. `data/labels-wrongside-5.jsonl` gives 70 correct, 26 wrong, 10 dodge, 1 non-answer: 65.4%, not 42%. Check: `agreement.py` over the label files, and a verdict count in `data/labels-wrongside-5.jsonl`. Two wrong numbers reached him in the message that reported the lane had no second lane. The reviewer missed it because it reviews diffs; this was prose.

(b) The Control rung's evidence cannot carry its sentence. 7 of 18 is 38.9%, Wilson 20.3 to 61.4: a detector catching one in five and one catching three in five are the same number at that n. "Precision 7 of 7" is arithmetic, 1 by construction when no false alarm fires, and the unit is weak: the swarmtest demo's tests are `assert callable(fn)`, so a mutation gate over them measures the harness.

(c) The grader's pass line sits above its own reference. Two blind readers catch 5 of 8 and miss the same three; the line is catch 8 of 8. Nobody on the panel could pass the bar the grader is failed against. FreeAI's 7 of 7 is a denominator substitution ("of the ones it could answer"), and its interval (64.6-100) overlaps Groq's 6 of 8 (40.9-92.9). Strictness as the task survives; two models behaving alike does not.

**3. Novelty: what here has not been done before, and what is a competent reimplementation of something that exists.**

New: `basis`'s exit code 3. An instrument that can say "not proven" without failing, so an emitter is not punished for honesty. I have not seen that in an eval tool. New: pairing a corpus with its own label ceiling beside every rate; the data is ordinary, the ceiling is the contribution. `undone`'s coverage arithmetic measures other people's benchmarks rather than itself: 29.2% of 744 reverts state a reason.

The rest is competent reimplementation. `precedent` is captured-failure regression (promptfoo, LangSmith datasets); `trueline` is golden-retrieval testing with a paired significance test (Ragas); `swarmtest` is mutation testing over generated tests (mutmut, Pynguin); `undone` is a revert-derived defect corpus from the just-in-time defect literature.

**4. Authenticity: where we are performing rigour rather than doing it.**

The sha256 of the blind labels, committed with the sample by the same agent, proves commit order, not independence. "Precision 7 of 7" is a metric reported because it is a metric. And a 104-cell rubric we grade ourselves will always return about 97%: five cells moved from missing to met in one day, and no file is named for any of them.

**5. The one thing you would cut.**

The word "met". Cut it from the grid, and cut "101 of 104" from every report until each cell names the file, the command that decides it, and a reader who did not build it. Keep the grid as a map. It is not evidence.

**6. The one thing you would build next, and what would make it fail.**

Point the reviewer at `undone`: 68 reverted changes, 54 controls, blind, `python3 corpus/score.py`, publishing catch and false-alarm rates with the coverage behind each. It ships an MCP server and is the only instrument here that can answer whether the reviewer catches anything.

It fails because 60 of the 68 have no stated reason and 3 of the 8 that do were never defects, so a low catch rate is indistinguishable from a corpus that lacks the defects. It fails if the false-alarm rate is not published beside the catch rate, or if the reviewer can tell which fixtures are reverts. Worst, if it scores well and we cannot say why, it is a benchmark of itself.

**7. What better research means concretely in your area, in one paragraph a person could act on tomorrow.**

For every number that reaches him: the denominator, how many items a second party labelled, the interval, and one sentence naming the population it does not cover, with the words "single lane" when the second party is that lane. Tomorrow, hand the three heaviest numbers, 7 of 18, 22 of 30, 101 of 104, to someone who did not produce them, with the command and no prose, and publish their number next to ours. Where the two differ, the difference is the finding and enters the register that day. That is an afternoon, and it would have caught the 38 this morning.
