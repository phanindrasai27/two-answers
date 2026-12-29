# Team Four: The Reach - round one

**1. What is actually strong, and what is strong only because nobody has tested it.**

Strong, and I checked by running it: in a fresh clone of undone, `python3 corpus/verify.py --lint` prints "122 fixtures linted, 0 problems" on bare Python 3.10 in seconds, no install. `python3 adopt-decide/decide.py` with no sheet refuses and names what it needs instead of inventing a default. `python3 corpus/score.py` with no clones refuses to produce a matrix at all ("a matrix computed now would be wrong rather than empty"). `six-questions.md` states in its third paragraph that two of six rungs are answered by instruments and four are not. A tool that will not answer without its input is the strongest thing here, and a stranger can test it in under a minute.

Strong only because untested: every claim about who it is for. All eleven repositories were created between 18 and 27 December. Nine have zero stars and zero watchers (`curl api.github.com/repos/phanindrasai27/undone` returns stargazers_count 0, subscribers_count 0); trueline and github-talker have one star each. Use has never been tested in the only way that counts: no outsider's checker appears in undone's `results/`, and none of the 31 outside-authored issues I listed asks about the ladder rather than a bug.

**2. The three biggest loopholes.**

(a) The first ask has a supply of twelve. undone #7 restricts a fixture to eleven pinned Python repositories (`corpus/clones.json`). `sampling/candidates.jsonl` has 744 rows, but only 26 fall in those eleven, all 26 are `pytest-dev/pytest`, and 12 of them are not already fixtures. "Twenty minutes, your name in the corpus" can therefore be taken by at most twelve people, all in one repository.

(b) The one stranger who walked through it was turned away by scope. undone #29 (devoleve, 23 Dec) offers a prometheus Go revert; #7 says do not add a non-Python row; the answer was #41, a corpus-v2 placeholder. The funnel's first real test ended in "not this corpus". Check it with `tools github list-issues --repo undone --state open --include body`.

(c) Discovery is the package index, and there is one package. trueline-gate is the only published artifact (four releases on 21 Dec; 310 downloads in the last seven days, pypistats), and trueline holds 15 of the 29 merged outside pull requests. I reproduced the 29 with `is:pr is:merged -author:phanindrasai27` per repo (undone 4, basis 1, trueline 15, github-talker 1, cadence 4, swarmtest 2, vault-bookmarks 2). I resolved 18 distinct logins, not 19; the closed-PR listing I paged caps at 100 per repo and cadence is at that cap. The other eight repositories have no index, no stars and 14 outside contacts between them.

**3. Novelty.**

ReDef (arXiv 2509.09192, `github.com/waroad/ReDef`) already anchors defect labels to developer revert commits, filters them and ships a pipeline for building your own dataset. MSR 2026 has "When AI Code Doesn't Stick" on reverted AI-authored changes, and arXiv 2610.25308 turns software history into executable regression tasks for evaluating agents. undone is a competent instance of that line, not a new one. swarmtest's mutation filter is Meta's mutation-guided test generation (arXiv 2501.12862). The grader finding - two providers rejecting most of what careful readers accept - sits in an existing literature: 2503.05061, 2607.12885, 2609.28478. trueline is retrieval regression in CI, which promptfoo, Ragas and DeepEval already occupy; I could not check their current behaviour from here, so that is my read, not a measurement. Not a reimplementation: reporting catch and false alarms as two numbers with the false-alarm floor called a floor (`undone/docs/guide.md`), and a ladder page that answers two of six.

**4. Authenticity.**

Performed: the front door's own counts. `evidence/README.md` opens "Eight repositories" above a menu that `contributing.md` lists as nine rows including forward-deployed-engineer, and #7 carries `size: evening` while its body and the front door say twenty minutes. That is the same defect the review function found a dozen times this week: an instrument reporting confidently about something adjacent. Also performed: downloads read as reach (mirrors and CI), 29 merged pull requests read as traction (a contribution surface), and contributing.md's corpus "being built" whose rules are not committed, which describes a product before it exists. Done rather than performed: every refusal above.

**5. The one thing I would cut.**

The front door as a menu. Cut `contributing.md` to one row - undone #7 - and let each repository's own README carry its asks. A stranger arrives with one problem, not a need to choose among nine.

**6. The one thing I would build next, and what would make it fail.**

`undone score`, installable, no clones: ship the 122 diffs as data in the wheel, one adapter contract (`undone score --checker ./mylint.sh`) that prints catch, false-alarm and precision on the same fixtures everyone used, and write `results/<checker>.json`. It fails at the adapter: every checker needs a shell shim, so the eleven-clone wall becomes an adapter wall, and if the first three people cannot write the shim in ten minutes nothing else matters. It fails again at twelve: a benchmark nobody can add to stops being one.

**7. What better research means concretely.**

Break the sampling-file bottleneck instead of curating it: run `python3 corpus/build.py --repo <each pinned repo> --clone` across the ten pinned repositories that contribute no candidates today, and publish the resulting set as a versioned dataset with a fixed schema, a DOI and the tier table. Make the unit of reach a `results/<checker>.json` written by someone who is not us, with one worked example in place so the first outsider has somewhere to land. Tomorrow that means three things: mine the ten repos, post the new candidate list on #7 as its supply, and add the results slot. If no outsider's file appears within a month of that, the honest conclusion is that the corpus is a paper, not a tool, and it should be submitted as one.
