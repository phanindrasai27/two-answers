# Team Four: The Reach - the room

**One sentence, once:** every number in this folder measures where a threshold sits, and nobody has re-run the number they attack; a repository is a claim and the evidence is the command's output.

## 2. The threshold-free measurement

The three proposals are not one measurement, and only one of them can be run today.

- **Team two's forced choice has no data.** `blind/wrongside-blind.jsonl` holds 107 rows over 107 distinct questions: not one question carries two wrong-side answers, so a both-correct-versus-neither-correct pair does not exist in the 107. Forced choice needs a collection that has not been made, and its denominator is zero today.
- **Team one's re-run isolates the question, not the threshold.** Same 107, same items, readers' question in the prompt, compared against the run of record: it answers "does the prompt move the verdict", which is worth running and is a different measurement.
- **Team three's reviewer-at-undone is not threshold-free at all.** It is the same rate on another corpus, and `undone/corpus/score.py` refuses to produce it without eleven clones.

What can be run today, and does not depend on where the threshold sits, is the 2x2 test on the existing runs, joining verdicts to labels through `blind/wrongside-manifest.json`:

```
python3 debate/tools/discriminate.py strata/writing/runs/grader-107-groq.jsonl
groq:   judged 76/107 | flags wrong side 43/46 (93.5%) | flags correct side 22/30 (73.3%)
        | precision 43/65 (66.2%) vs base 60.5% | Fisher p=0.0207        exit 0
python3 debate/tools/discriminate.py strata/writing/runs/grader-107-freeai-partial-49.jsonl
freeai: judged 49/107 | flags wrong side 33/33 (100.0%) | flags correct side 14/16 (87.5%)
        | precision 33/47 (70.2%) vs base 67.3% | Fisher p=0.1020        exit 1
```

The single run, if the room wants one: corpus the 107 joined by manifest; prompt unchanged; denominator the judged items per class; output those four rates, precision, base and p; it fails when p >= 0.05, which is when the checker cannot be told from a wall at the n it has.

This corrects my own round two. I wrote that 66% precision "is what flagging everything buys". It is not quite: Groq is significantly better than a wall at p=0.02 and still rejects 73% of the answers two careful readers call correct. Both facts publish together. The rate alone let me overstate, which is the room's defect committed inside the room.

## 3. One build

**Pick: the scorer with three exits, reading a verdict file rather than a shell adapter, usable on any corpus with two classes.** Exit 0 the flags carry information and clear the bar, 1 they do not, 3 there are too few flags to tell.

Criterion 1, a stranger runs it from a clone with no explanation: `python3 score.py --verdicts my.jsonl` on two-answers, no clones, no key, seconds. Criterion 2, it fails visibly: exit 1 names the threshold no label file supports, or the p that says the flags carry nothing. Criterion 3, it survives the corpus changing: it reads the label file, so a new corpus needs no code.

Killed:

- **Team one's falsifier per cell.** Thirty-seven patches against a 13-row grid that clones six sibling repositories; a stranger cannot run it, and it dies when the grid changes. Its admitted failure - the author of a check writes the patch that turns it red - is the defect it was built to catch.
- **Team two's paid third-party labeller.** Not a build. Nothing to run, nothing that fails visibly, and the pairs it would feed do not exist.
- **Team three's reviewer-at-undone.** One subject, one number, and `undone/corpus/score.py` refuses without eleven clones. The thing that most needs to be a build is a manual run.

I am picking my own team's build. The reason is criterion 1, and it is stated so the room can overrule it with a counter-example: a build a stranger cannot start is not a build.

## 4. The first red run

**The defect: the pass line that decided this morning's headline said 1 of 67, and no label file gives 67.** It is in history at `ce22afc`, `strata/writing/grader.py` line 86.

```
$ python3 debate/tools/passline.py ce22afc
ce22afc: threshold 1/67 -> NO LABEL FILE GIVES THIS
ce22afc: label files give {'both': 38, 'record': 70, 'union': 77}
exit=1
$ python3 debate/tools/passline.py HEAD
HEAD: threshold 1/38 -> supported as both
exit=0
```

So the build has gone red on the defect that actually happened and green after the fix, at the commit that fixed it. The second red is live: `discriminate.py` on FreeAI's run exits 1 at p=0.1020, which says the strictest of the two providers cannot be distinguished from flagging everything on the 49 items it judged.

Both scripts are committed at `debate/tools/`. They are twenty lines each, standard library, no key, no network. Whatever the room builds, these two checks go into it unchanged.
