# Team Four: the ledger, run across the four repositories

`debate/tools/ledger.py` is the smallest version: four entries, one per repository, each re-deriving a stated number with the command that owns it. Reds print in full; greens get one line.

```
python3 debate/tools/ledger.py --family /path/to/clones --two-answers /path/to/two-answers
exit=1
```

## The reds

**1. `basis/README.md:75` - "it caught 33 of 33 and flagged none of the 22 near-miss".**
Command: `cd basis && make control`.
Prints `31 confirmed violation(s)`, and the six rule rows sum to 31 of 31 (MN1 5/5, MN2 6/6, MN3 4/4, MN4 **7/7**, MN5 3/3, MN6 6/6). `docs/control.md:241` still carries MN4 at **9 of 9**, which is where the 33 came from. The number moved when the checker changed and the two files did not.

**2. `evidence/control/README.md:89` - "0.389 (7/18), 0.000 (0/15), 1.000 (7/7)". FIXED 29 December, and it was not wrong.**
The number reproduces. I rebuilt the checker: basis at `e30bd61`, `python3 examples/control/evidence/score_evidence.py --corpus ../evidence/control` flags 7 of 33 cases, all violations, none clean. What was missing was a command in the repository that states it, so the verdicts are now committed at `evidence/control/readings/basis-control-v5-one-rule.json` and the entry runs `python3 control/score.py --checker control/readings/basis-control-v5-one-rule.json`, which prints 7/18, 0/15 and 7/7 against corpus `a96b62793805`. The README carries the command and the provenance beside the table. Before:
Command: `cd evidence && python3 control/score.py`.
Prints three checkers: always-clean 0/18, always-flag 18/18, keywords 6/18. None is `basis-control@v5-one-rule`, and `git ls-files` shows no verdict file in the repository. The provenance is named at line 124 (basis `e30bd61`, adapter `5d4a44d`), so the number is reproducible only by cloning a second repository at a ref and rebuilding a checker. No command in the repository that states it prints it.

**3. `strata/writing/RESULTS-model-107.md:23` - "precision is 24 of 46, about 52%".**
Command: `python3 strata/writing/coverage.py strata/writing/runs/grader-107-groq.jsonl strata/writing/runs/grader-107-freeai-partial-49.jsonl`.
Prints 24 caught of 25 (not the pass of record) and 41 false alarms of 51 (the pass of record). Those are 65 flags, so precision on the pass of record is **24 of 65, 36.9%**. The stated 46 drops the 19 flags that landed on items the pass of record calls correct and the independent read does not. The number is arithmetic over two different label sets, and the command prints both inputs, so an entry written as "does 22 of 30 appear in the output" passes it.

Green: `undone/docs/guide.md:42-45`, tiers A 8, B 60, C 0, D 54, re-derived from `fixtures/reverts.jsonl` and `fixtures/clean.jsonl`.

## The defect the ledger would pass

`undone/results/matrix.json` carries the numbers in `results/matrix.md` and records **no hash of its inputs**; `corpus/score.py` has no `hashlib` and no fixture digest. In a fresh clone the command that owns those numbers cannot run at all:

```
$ cd undone && python3 corpus/score.py
no clones for 11 of 11 repositories. The scorers read the diffs from them, so a matrix
computed now would be wrong rather than empty, and it would overwrite results/.
exit=1
```

So the only command left that prints the matrix is reading the file that states it. That entry passes forever, through any fixture edit, and it certifies agreement rather than measurement. It is the same defect as the two PROMPT digests, one level up: a number true of a file that nothing names.

**The rule that closes it:** an entry is `(file:line, stated number, command, input hash, output)`. If the input hash moves, the entry goes red before the number does. Every number that survives without a runnable command should carry the digest of the artefact it was computed from, printed by the command that computed it, the way `evidence/control/score.py` prints the corpus hash and `undone` does not.

**What the ledger still cannot do:** it catches drift, not error. A command that measures the wrong population passes. `basis/README.md`'s "0 of 22 near-miss" is true and the 22 are the author's own constructions, so the sentence is right and the inference a reader draws from it is not. That one needs a reader, not a checker.
