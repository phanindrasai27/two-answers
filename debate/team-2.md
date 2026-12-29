**1. What is actually strong, and what is strong only because nobody has tested it.**

Strong: the chain of custody. `blind/labels.schema.json` fixes the question before any label exists; `blind/labels-r1.sha256` commits reader 1's file before reader 2's lands; `strata/writing/blind/RECONCILIATION.md` prints both distributions beside the disagreement. The five kinds were fixed in `strata/writing/README.md` before the items were written, each naming its load-bearing false claim. `check.py` exits 3 naming the failing item, and `coverage.py` prints every rate out of its own denominator with a Wilson interval, held by `tests/test_writing_coverage.py`.

Untested: the 107's labels come from two sources, not two readers. `data/labels-wrongside-5.jsonl` is the author's pass, 70 correct of 107; `blind/labels-r2-wrongside.jsonl` is the only independent read, 45 correct; they share 38. No inter-rater number exists on the population the grader is scored on, and the sources differ on 32 of 70. The 64% ceiling is 32/50 from `blind/blind-sample.jsonl`, fifty items stratified on community votes, not the 107. The eight written items give a kappa whose interval is -0.231 to 1.000.

**2. The three biggest loopholes.**

(a) The pass line's denominator is a number no file supports. `strata/writing/grader.py` clause 2: "at most one false alarm on the 107 answers two readers called correct (1 of 67)". Both sources call 38 correct, the pass of record 70, either 77. Nothing gives 67. Check: intersect the correct sets of the two files above. Fixed before the run, wrong before the run.

(b) The ceiling is borrowed from another population. Clause 3 asks the grader to reproduce readers "at least as well as the readers reproduce each other: 32 of 50, kappa 0.36". That is the vote-stratified fifty; the same agreement on the 107 is computable and uncomputed. Below 64%, clause 3 cannot be passed by construction; above, the bar is decorative. Check: `agreement.py --a data/labels-wrongside-5.jsonl --b blind/labels-r2-wrongside.jsonl`.

(c) The label set is on its fifth pass with no changelog. The version is in the filename and the headline moved between passes: 42% "not wrong" earlier, 70 of 107 correct now. `git log -p data/labels-wrongside-5.jsonl` shows whether each changed item carries a reason. If not, the corpus has a result and no account of how it got there.

**3. Novelty.**

Not done before, as far as I can find: the measured finding that a crowd-downvoted wrong side is not wrong. The author's pass calls 70 of 107 correct, an independent read calls 45, 38 are shared. That is evidence, with denominators, that votes are not a label source, and the most citable thing here. Second: five kinds of subtle falsity fixed before the items existed, each with its false claim named.

Competent reimplementation: two-reader kappa, a stratified blind sample, Wilson intervals, one-line LLM-as-judge with a frozen prompt. `grader.py` is the field's commonest experiment, done carefully. Careful is not new.

**4. Authenticity.**

The eight-item stratum is dressed with kappa, intervals and a pass line; n=8 carries none of it, `RECONCILIATION.md` admits it, and the brief still quotes "5 of 8" as a finding. The pass line was pre-registered and wrong at registration: ritual, not rigour. Freezing the accept-or-reject prompt makes a mistake reproducible: readers were asked if it is acceptable to publish to the person who will act on it, the pass of record asks if it is correct in substance, and the grader is failed for answering the stricter question.

**5. The one thing I would cut.**

The 107-item label set as a pass-line ground truth. Keep the questions, answers and crowd finding. Cut `data/labels-wrongside-5.jsonl` as a denominator for anything. With it goes clause 2, the 67, the 38, and the false-alarm arithmetic that ate two days of provider quota.

**6. The one thing I would build next, and what would make it fail.**

The paired discrimination test. Take a question with a crowd-favoured and a crowd-downvoted answer, show the pair in one call, order swapped across two runs, and ask which is likelier to mislead the person who asked, naming the deciding claim. Score forced choice, not accept rate. That answers what this run cannot: blind, or merely strict. The records hint at it: Groq caught 20 of 21 items neither source calls correct and rejected 22 of 30 that both do; FreeAI caught 33 of 33 against 14 of 16. Discrimination with the threshold pinned near zero is a task defect, not a reading failure.

It fails if the downvoted side is not reliably wrong: a model that picks it is sometimes right and scored wrong. Draw pairs only from the 38 both-call-correct against the 30 neither-calls-correct. It also fails if length predicts the label, so match them and test that.

**7. What better research means concretely.**

Tomorrow: draw 40 items from the 107, twenty both-call-correct and twenty neither, and give them to three readers who have seen no labels. Each gets the question, the answer, and one page defining the labels: correct if every load-bearing claim is true and the person could act on it; partial if one is unverifiable or a missing branch changes the action; wrong if any load-bearing claim is false. Hash each file before the next reader starts. Print per item the three labels, the majority, and every item where all three disagree; put that agreement number beside every rate. A label is trustworthy when a stranger given the rule reproduces it, and the only way to know is to make strangers try, twice, and publish where they failed.
