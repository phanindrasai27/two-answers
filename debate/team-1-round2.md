**1. Against team two**

Team two's weakest claim is (c): "the headline moved between passes: 42% 'not wrong' earlier", and its §4 sequel that the pass line was "fixed before the run". The 42% is 45 of 107, the independent read, so the number is current and only the word "earlier" fails: `git log --all --name-only -- data/` lists two files ever and `data/labels-wrongside.jsonl` holds no `correct` label. `git log --oneline -- strata/writing/grader.py` orders the run (8243833) and the false-alarm failure (ce22afc) before the correction (b6d7108, "The pass line said 67 and nothing supports 67"). The 67 was fixed after the data, in the stricter direction, 1 of 67 to 1 of 38, so the verdict survives and strengthens; the pre-registration claim does not. (a) is the round's best hit; its sequence is wrong.

**Against team three**

(b) computes a Wilson interval, 20.3 to 61.4, for 7 of 18, a number in no file: `basis/docs/control.md`'s newest column is v5, `7a76aa446ee7`, 6 of 17 (0.17-0.59). Its headline interval rests on the relay's number, the defect it convicts in (a). (a) is right: 65.4% is the file's number and 42% is nobody's.

**Against team four**

"a tool that will not answer without its input is the strongest thing here" is a claim about preconditions, not verdicts. The evidence is `corpus/verify.py --lint` printing "122 fixtures linted, 0 problems", offered as "strong, and I checked by running it". Running is not testing: with no induced failure they cannot say it catches a broken fixture. That is the criterion they apply to everyone else and exempt themselves from. Their supply count and the #29 turn-away are the round's best evidence.

**2. What I concede**

Team four's prior art beats mine: ReDef (arXiv 2509.09192) anchors defective cases to revert commits and filters ambiguous ones, so filtering is prior art and my novelty narrows to the filter rate. Team two's (a) beats my hit: I said the pass line sat above human performance and never checked its denominator. The 67 moves my ranking, not my diagnosis: an unsupported number outranks a quote cell, because a quote exists.

**3. What all four of us are wrong about together**

All four positions audit documents and none re-runs the number it attacks. The only number computed fresh this round is a six-line join over two JSONL files: it settled the 38 and overturned team two's sequence. The framing assumes a repository is evidence. It is a claim; the evidence is the command's output. Every one of us, me included, wrote a position out of READMEs and `docs/` and called it measurement. The review function named that defect a dozen times this week; four teams found it in each other's prose and committed it in their own evidence.

**4. The two conflicts nobody has settled**

First, the 38: both sides are right about different sets. On the fifty blind items r1 calls 36 correct, r2 26, union 38, intersection 24, and `AGREEMENT.md`'s row (38 either used it, 24 agree, 12 only r1, 2 only r2) is the union. On the 107, r1 calls 70 correct, r2 45, intersection 38, union 77. Team two's arithmetic is exact for the wrong side; mine and team three's for the blind sample. `coverage.py` prints all three, and three teams argued past it. Command: join `data/labels-wrongside-5.jsonl` to `blind/labels-r2-wrongside.jsonl` through `blind/wrongside-manifest.json`.

Second, the two questions: it invalidates the comparison, not the behaviour. A false alarm is a false alarm only against labels produced by the same question; the readers judged publishability, the pass of record judges substance, so "22 of 30 rejected" is a disagreement between two questions and cannot be published as a false-alarm rate. What survives is a fact about output: on items both sources call correct, both providers reject most. The settling run: the same 107, the readers' question in the prompt, both models, scored against 70 and 45, pass line fixed before it. If rejections fall, the strictness was the prompt; if not, it is the model.

**5. The one thing I would now build instead**

My round-one answer survives, generalised: every headline number carries the command that produces it, the denominator it is out of, and the commit where it last went red.
