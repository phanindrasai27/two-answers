**1. What is actually strong, and what is strong only because nobody has tested it.**

The headline is not supported: of 101 met cells, 37 sit behind a command and 64 behind a sentence, and nothing records that any of the 37 has ever gone red.

Strong, each having produced a number that hurts: `undone`'s `results/matrix.md` shows four scorers catching 0, 1, 1 and 0 of 68 known-bad changes with 0 to 1 false alarms of 54; `basis`'s `docs/control.md` carries six readings, each pinned to a corpus hash and a checker commit, from 0 of 7 to 6 of 17.

Strong only because untested: the 64 quote cells; the 12 `unittest` cells whose only asserted text is "OK"; and Control's 33 of 33, which the README leads with and `docs/control.md` calls an upper bound because the same person wrote the predicates and plants. The 7-of-18 reading I was given is in no table: that file stops at v5, 6 of 17.

**2. The three biggest loopholes.**

L1. A sentence counts as a measurement. `jq '[.rows[].cells[]|select(.status=="met" and .quote and (.command|not))]|length' docs/principles.json` returns 64. The predicate is `basis/principles.py:69`: it can fail only if the sentence is deleted, never because it is false. Sixty-three percent of the headline is a spell-check on prose.

L2. No cell is pinned to a commit. `jq '.rows[].cells[]|keys'` lists every field and no ref. `.github/workflows/ci.yml` clones six siblings `--depth 1` at HEAD, so the grid is green against whatever main was that minute: a cell can flip with no commit to `basis`, and "101 of 104 on 29 December" cannot be re-derived.

L3. The Control cells are met by a verdict, not a rate. `control/P3` runs `control check ... --labels labels-hand.json` and expects exit 1 with "confirmed violation(s)". Exit 1 says the checker found something, not that it found the right things. The rung's recall, 6 of 17, is in no cell, so the rung whose honest number is a third is green.

**3. Novelty.**

`undone` is not new. Revert-derived labels as a defect proxy are prior art: Wayfair's ESEC/FSE 2020 paper on predicting reverted commits uses the same `This reverts commit` label as weak supervision and reports 46 of 50 reverts bug-related. What is new in `undone` is the filter rate, 744 candidates to 29.2% usable, and `make coverage`, built so it cannot print a number the paper does not use. The README cites none of that work.

`basis` is the new thing: a per-claim record with coverage, a named blind spot, a falsifier and a third exit code for incomplete. No standard I know carries all four, and one adopter. `trueline` and `github-talker` are competent reimplementations, `trueline`'s new part being that cost is countable but does not discriminate. `two-answers`' discipline is kappa beside every score, not the corpus.

**4. Authenticity.**

Sixty-four cells reporting a claim while measuring a sentence is this week's defect, one level up.

`.github/workflows/ci.yml` admits that one step failed on every commit "from the day it was written" and its message "never printed once". P8 is met by a job that failed loudly and nobody read.

`basis`'s README leads with Control at 33 of 33; the independent 6 of 17 is three hundred lines into `docs/control.md`. Leading with the number the author planted the corpus for is the performance.

The writing stratum's pass line is catch all 8 with at most one false alarm; both blind readers caught 5 of 8, so the grader's failure was fixed before the first call. The false-alarm verdict then rests on items each model chose to judge, on runs that stopped at 76 of 107 and 49 of 107: a rate over a self-selected denominator.

Correction: the readers agree on 32 of 50, kappa 0.36 (`AGREEMENT.md`); 38 counts items either reader called correct.

**5. The one thing I would cut.**

The number "101 of 104". Retire it until a met cell requires a check seen to go red; keep the grid.

**6. The one thing I would build next, and what would make it fail.**

A falsifier per cell: a committed patch that makes that cell's check red, the assertion named, run nightly, the commit where it last went red stored in the cell. It fails if whoever wrote the checks writes the patches: they pick what the check already catches, the 33-of-33 trap. It fails if a red is a crash rather than the property, the "test named for timing failing on a validation assertion" defect: the patch must assert which assertion fired. And it fails if the nightly run goes unread: its output belongs in the README's first line, not a job.

**7. What better research means concretely.**

Tomorrow: take the 37 command cells, make each red on purpose in a branch, record the commit in the cell, and demote the 64 quote cells to "documented". Re-score Control on the independent corpus and print the interval and n beside every number, because 6 of 17 and 33 of 33 are not two readings of one thing: one is a rate, one is a bound its author set. Before any grader runs, publish the pass line and its denominator; if it sits above what two careful humans reached, say in advance that the experiment cannot separate a bad grader from a hard task. That is the discipline: a number, its denominator, the case that would falsify it, and a corpus author who is not its reader.
