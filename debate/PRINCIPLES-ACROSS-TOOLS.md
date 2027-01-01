# The eight principles across the family: what is measured, what is prose

30 December 2026. Written for the 31 December report, at main's ask: one row per principle, one line
per tool, and the uncomfortable answer rather than the tidy one. The principles are `basis`'s own,
`basis/docs/principles.md`, generated from `docs/principles.json`.

- **P1** a claim states its limits
- **P2** read the failures before you measure
- **P3** exact things get exact checks, and meaning needs a model which then needs checking
- **P4** test the grader before you trust it
- **P5** compare case by case and name what flipped
- **P6** a score without its recipe cannot be compared
- **P7** what you did not check gets named
- **P8** the first check is free, one command, failing loudly

## How a cell was classified

**M** applied and measured: the repository holds a command whose outcome changes with the property -
a test that can fail, a falsifier run, an exit code that flips. **q** applied but not measured: the
grid's `met` cell names a quote or a sentence, and nothing runs that can contradict it. **c** claimed:
the grid's own word, a sentence asserts the property and nothing demonstrates it - kept separate from
q because a grid built to tell what a tool enforces from what it merely says should not print the two
as one letter. There are three c cells: two-answers P3, and github-talker P2 and P3. **-** not
applied: nothing in the repository addresses it.

For the seven tools the grid covers, the cell is taken from `basis/docs/principles.json`, cell by
cell, and **M** means the cell names a `command`. A `met` cell that names only a quote is **q**,
because a quote can fail only if the sentence is deleted - the defect team 1 measured at 64 of the 101
met cells. Counts in a cell are cells of that kind out of the grid units the tool owns. The four
tools the grid does not cover - swarmtest, cadence, vault-bookmarks, forward-deployed-engineer - are
classified by hand from their own files: `README.md`'s limits section, `protocols/tests/mutations.py`,
`docs/eval/README.md` and its falsifier records, and `tests/test_engine.py` with the `verify` command.
64 of the grid's 101 met cells name a quote and no command, which is the count team 1 measured.

## The table

| principle | basis | precedent | trueline | undone | two-answers | github-talker | evidence | swarmtest | cadence | vault-bookmarks | fwd-deployed-eng |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 limits stated | q 2/2 | q 2/2 | q 3/3 | q 2/2 | q | q | q 2/2 | q | q | q | q |
| P2 failures read first | M 1/2 | q 2/2 | M 1/3 | q 2/2 | q | c | M 1/2 | - | M | M | M |
| P3 exact checks, model checked | M 1/2 | M 1/2 | q 3/3 | q 2/2 | c | c | q 2/2 | q | M | M | M |
| P4 the grader is tested | M 2/2 | M 1/2 | M 3/3 | M 2/2 | M | M | M 2/2 | M | M | M | M |
| P5 case by case, what flipped | M 1/2 | M 1/2 | M 1/3 | q 2/2 | M | M | q 2/2 | - | - | M | M |
| P6 score carries its recipe | M 1/2 | M 2/2 | M 2/3 | M 2/2 | M | M | q 2/2 | - | q | M | M |
| P7 unmeasured things named | q 2/2 | q 2/2 | q 3/3 | q 2/2 | q | q | q 2/2 | q | q | q | q |
| P8 one command, fails loudly | M 1/2 | M 1/2 | M 1/3 | q 2/2 | q | M | M 2/2 | M | M | M | M |

**Regenerated, not hand-edited, 30 December, after issue #16.** The seven grid columns are printed by
`python3 debate/principles_table.py /path/to/basis` against `basis` at `64d4d8c`, so a reader can
re-derive every one of them. Two errors were in the first version and both are corrected here rather
than quietly: precedent's P4 read `M 2/2` when its second cell is a quote from `docs/research.md` and
only `python3 -m unittest tests.test_regressions` names a command, so it is `M 1/2`; and the summary
below said P8 was enforced in eight of eleven tools while this file's own P8 row has nine. **The P4
headline survives the cell error** - every one of the eleven tools still has at least one command
cell for P4 - so "P4 is enforced in all eleven tools" stands as written.

## What the table says, in one paragraph

**P4 is genuinely enforced across the family and P1 and P7 are prose everywhere.** Every one of the
eleven tools has a test suite or a mutation harness that can fail, which is the principle that
matters most for a family whose product is measurement. P1, a claim states its limits, has no
measured cell in any of the eleven: each tool has a limits section and none has a check that fires
when a limit is left out. P7, what you did not check gets named, is measured nowhere: every tool has
a paragraph naming its limits and no tool has a check that fires when something unmeasured goes
unnamed. In between, P2, P3, P5, P6
and P8 are measured in some tools and asserted in others, and the split is not by tool quality: it is
by whether the tool has a number whose recipe or failure set someone could automate.

## What measuring the unmeasured ones would take

- **P1, in every tool.** A limits file with a test that fails when a documented limit is dropped from
  the output: for `two-answers`, `score.py` printing the kappa beside every rate and a test that
  fails if a rate is printed without it; for `basis`, a test that fails when a record's `coverage`
  field is absent; for the four apps, a test that fails when the "what it does not do" section's
  claims are contradicted by the code. That is a day of work per tool and none of it is done.
- **P2, in the tools marked q.** A planted failure set run before the clean one, exiting 3 when the
  failure set is not read - the shape `basis`'s control already uses.
- **P3, where meaning is involved.** `two-answers` is the only tool with a model in the loop and its
  P3 cell is the one the grid marks `claimed`: what measuring it takes is the two instruments
  already run there, each scored against the pass line, which is exactly what
  `strata/writing/RESULTS-model-107.md` now records - both failed.
- **P5, in the apps.** A comparison table over the cases the tool judged, naming the ones that
  flipped between arms; `vault-bookmarks`' blind-judge is the model for it.
- **P7, everywhere, including `vault-bookmarks`.** A printed "not measured" list beside every rate, and a
  test that fails when a rate appears without one.
- **P8, in `undone` and `two-answers`.** Both have the command; neither's grid cell names it. That is
  a one-line fix to the cell, not to the tool.

## The corpus, said plainly

The text is not ours. 706 items over 300 questions from money.stackexchange, 599 correct and 107
wrong by the site's own votes, collected rather than written (`README.md`). The labels the pass line
turns on are ours: the false-alarm clause is scored against the 38 answers **two of our own blind
readers** both call correct, and those two readers agree at 32 of 50, **kappa 0.36 (95% 0.15 to
0.55)** (`AGREEMENT.md`). The hardest class, the writing stratum's 8 items, are written by us, and its
own README says a catch rate there "is an author's floor, not a measurement of the world".

So: **external text and external community votes, our selection, our labels on the decisive clause,
and our prose on the hardest class.** The corpus requirement is met in substance and not in his
sense, and the report should say that in one sentence rather than let a reader assume the labels are
third-party.

## What lands before 31 December, and what is named not done

**Lands, each with a command behind it.** `basis`'s grid at 101 met, 3 claimed, 0 missing of 104,
with its suite; `control` over 200 traces plus a planted corpus; `precedent`; `trueline` and its cost
record; `undone`'s blind replay; `github-talker`'s 9 answers with 4 of 4 wrong citations rejected and
0 of 5 false alarms; the `two-answers` corpus at 706 items; the eight principles grid; the two
instruments scored against a pass line fixed before their first verdict, both failing it; the model
arm's real side, which carries no accuracy claim: 7 of 32 pairs taking the community-accepted side against the length rule's 62.5%, and 25 of 32 taking the pass-of-record side; and this table.

**Named not done, not stretched to fill the day.** The model arm's null side at 16 of 62 calls, for
the provider's daily cap, with the next attempt at 05:35 on 31 December and no promise it lands. A
third reader on the 50-item sample, which is what would move the labels' kappa above 0.36. Any
instrument that clears the pass line: none does, and that is the finding rather than a gap. P1 and P7
measured anywhere. `swarmtest`, `cadence`, `vault-bookmarks` and `forward-deployed-engineer` outside
the grid's coverage, classified here by hand. The corpus's labelling, which is ours.

## The pre-registered sentence: one instance, cited, and a second claim withdrawn

**The instance that holds.** `strata/writing/PASS-LINE-span.md` was written and committed before the
span instrument asked a model anything, and it predicted the exact failure in advance: a model that
thinks an answer is off-topic can quote a sentence and reject on it, so the relevance class would not
vanish, it would come back wearing a quote. The later write-up said the instrument "eliminated the
relevance class entirely". The pre-registered sentence is what made that checkable, and it is why the
correction at `81ea978` could be item-level - `a-145266`, `a-84459` and `a-66478` rejected again with
quotes, `a-54239` and `a-49879` turned into accepts, `a-89246` never judged - rather than a retraction
in general terms.

**The second instance was claimed in this lane's working updates at 08:23 and 08:25 on 30 December,
and it is withdrawn.** Both updates said a pre-registered sentence had caught a later write-up twice.
Re-checked against the tree, one instance can be cited end to end and the second cannot: the claim
that the pass line itself caught the diagnosis does not survive contact with the files, and no other
sentence written before a run contradicted a later write-up here. The nearest case runs the other
way - the bar itself was wrong about its own clause count until a reviewer read the code. The
withdrawal is recorded in `strata/writing/RESULTS-model-107.md` beside the passage it was made about,
not only here, so a later reader who finds "twice" in an old update finds the correction next to the
claim. A claim that cannot be re-derived is unverified rather than passing, and a record that shows
its own retraction is worth more than one that shows only the catch.

## The three sentences the 31 December report should carry, in these words

1. **The corpus requirement is met in substance and not in his sense:** the text is nobody's of ours,
   the labelling is ours, and the false-alarm clause that caught the grader rests on 38 answers two
   of our own blind readers both call correct, agreeing at 32 of 50 with kappa 0.36 and a 95 percent
   interval from 0.15 to 0.55. A reader who assumed third-party labels would read the strongest
   number in the work as stronger than it is.
2. **Four principles are genuinely enforced and four are partly prose.** P4 in all eleven tools, P8 in
   nine of eleven, P2, P3, P5 and P6 in some and asserted in others. P1 and P7 enforced nowhere:
   every tool has a limits section and a not-this paragraph, and not one has a check that fires when
   a limit is left out or an unmeasured thing goes unnamed.
3. **No instrument clears the pass line.** Both were scored against a line fixed before their first
   verdict, and both fail it. That is not the ecosystem failing, that is the ecosystem working - an
   instrument that passes its own pre-registered bar on the first try has usually been given a bar it
   could clear.
