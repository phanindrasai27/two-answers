# Contributing

The limit on what this repository can measure is supply, not method. The protocol was fixed before
the corpus was built, every number on the README is printed by a command that runs from a clone in
seconds, and nothing here needs a key, a package or a network. What is missing is items, readers,
and one run against a model.

The arithmetic, which is the whole argument for this page:

| what | how much exists | what it caps |
| --- | --- | --- |
| answers a second person has labelled | 50 of 706 | the label ceiling, kappa 0.36 (95% 0.15 to 0.55), that every rate here is read against |
| answers on the downvoted side, read twice | 107, and the two readers agree on 65 (60.7%) | what the wrong side can carry |
| pairs for the comparison | 32 real, 31 null | the bar, which is the length rule at 62.5% measured on those 32 |
| written wrong answers | 8, a pilot | whether a checker catches the answer a careful reader would miss |
| the comparison run against a model | never | 126 calls, and no provider in this repository |

None of those is a coding problem. Each one is a person's evening, and each one moves a number that
is on the front page. A corpus of one person's reading is a corpus of one person's reading, and the
measurements built on it cannot grow past it.

## The five asks, and what each one needs

| ask | time | needs |
| --- | --- | --- |
| 1. A third reader on the blind sample | 90 minutes | nothing: no key, no network, no install |
| 2. A checker for the comparison | an evening | nothing if it counts words; a provider key if it calls a model, because the harness runs the checker 126 times |
| 3. The model arm, run once | an evening | a provider key and a model name: `GROQ_KEY_FILE` and `GROQ_MODEL`, 126 calls, about three seconds each |
| 4. A published number, re-derived | 20 minutes | nothing |
| 5. Items for the writing stratum or a second site | a day | nothing beyond a text editor |

Two of the five need a provider. If you do not have one, asks 1, 4 and 5 are what you can do today,
and none of them needs a key or a network connection. Asking 2 and 3 to run without one fails at the
first call with a rate limit, which is a bad way to spend an evening you offered to the project.

## 1. Be the third reader on the 50-item sample

About 90 minutes. It produces the number this corpus most needs: whether 64% agreement is two
readers or one taxonomy.

- Read `blind/blind-sample.jsonl`, which is 50 items with no verdict of any kind.
- Use the format and the rules in `blind/labels.schema.json`. The rubric is `PROTOCOL.md`, under
  "The labels": correct, partial, wrong, and why the middle one is not a category two readers share.
- Do not open `blind/labels-r1.jsonl`, `blind/labels-r2.jsonl` or `AGREEMENT.md` until your own
  file is committed. The sample's only value is that nobody read the other file first.
- Write `blind/labels-r3.jsonl`, one line per item, `by` set to `r3`, and `blind/labels-r3.sha256`
  in the same commit, the way `labels-r1.sha256` sits beside `labels-r1.jsonl`.
- Then run `python3 agreement.py --a blind/labels-r1.jsonl --b blind/labels-r3.jsonl`.

Done when the file and its hash are committed and that command prints raw agreement and kappa with
the count each is out of. Run it both ways, three-way and `--binary`: the collapse is where the
corpus's honest statement about its own labels lives.

One thing to write down before you start: your own rule for the boundary between correct and
partial. `AGREEMENT.md` records that the second reader was briefed to find rescues, wrote its own
rule instead, and put it in the file. A reader looking for something will find it.

## 2. Add a checker to the comparison

An evening, and it is the most interesting thing in the tree to work on.

The comparison asks about two answers to the same question: one both readers call correct, one
neither does. A checker is a Python file that reads one JSON object from stdin, with `question`,
`A`, `B`, `pair` and `order`, and prints `A` or `B`. `debate/attack/compare/bin/longer.py` is five
lines and is the bar.

- Run it: `python3 debate/attack/compare/paired.py --checker debate/attack/compare/bin/your.py`.
- Exit 0 means it cleared all five clauses: accuracy above the length rule measured in the same run
  (62.5% on these pairs), a 95% lower bound above 50, the null arm's interval containing 50, the
  same verdict across the swap at least 80% of the time, and the real and null arms more than ten
  points apart. Anything else exits 1 and names the clause that failed.
- `python3 debate/attack/compare/mutations.py` then shows which clauses fire on it. It runs 36
  paired passes and prints nothing until it finishes, about two minutes. A script that looks hung on
  your first evening is worth waiting out here rather than killing.

If your checker calls a model, it needs the same `GROQ_KEY_FILE` as ask 3, and the harness runs it
126 times.

Two rules. A checker must not read the answer key: the pair file it is given carries no label, and
looking one up in `corpus/` by `pair` is not a checker. And a checker that scores well because it
counts characters is a length rule with extra steps, which is what `bin/composite.py` is: 71.9% on
the real arm, 48.4% on the null, with weights fitted on these same 32 pairs. `MUTATIONS.md` says so
in the file rather than leaving it for a reader to notice.

What is worth having is a checker that clears the bar for a reason that is not length, and the
mutant that breaks it. Commit both, and commit the output of both commands even when the number is
bad. A negative result here is a real one, because the null arm exists to catch it.

## 3. Run the model arm, once

The comparison has never been run against a model. Both Groq models hit a daily request cap on the
day it was built, and this repository has no other provider. This is the one ask that cannot be
done without a key of your own.

`bin/model.py` requires `GROQ_KEY_FILE`, pointing at a file that holds the key, and exits 1 with
that requirement if it is unset. It takes `GROQ_MODEL` too, and any OpenAI-compatible chat endpoint
works if you write the twenty lines for it.

```console
$ GROQ_KEY_FILE=/path/to/key GROQ_MODEL=<model> python3 debate/attack/compare/pairs_run.py --arm real --log /tmp/pairs-real.jsonl
$ GROQ_KEY_FILE=/path/to/key GROQ_MODEL=<model> python3 debate/attack/compare/pairs_run.py --arm null --log /tmp/pairs-null.jsonl
$ python3 debate/attack/compare/score_log.py /tmp/pairs-real.jsonl real
$ python3 debate/attack/compare/score_log.py /tmp/pairs-null.jsonl null
```

126 calls, 64 on the real arm and 62 on the null. It resumes: a pair and order already in the log
is skipped, so a run that hits a rate limit can be picked up the next day.

Done when both logs are committed under `debate/attack/compare/runs/`, named for the model, and
`score_log.py` has been run over them. Report accuracy on the real arm beside accuracy on the null
arm, because a model that scores the same on both has read nothing.

Any provider works. `bin/model.py` is one `urllib` call in twenty lines, and a checker for a
provider it does not cover is a contribution in itself, as long as it prints `A` or `B` and nothing
else.

## 4. Break a published number

Twenty minutes. Every number on the README and in `AGREEMENT.md` is printed by a command, and none
of them has been re-derived by anyone who did not write it.

- Pick a number. Run the command that prints it. Compare with the file.
- If they disagree, open an issue with both numbers, the command and your output. Do not fix the
  file first: a number that moved is the finding, and which of the file or the code is wrong is the
  next question, not this one.
- If they agree, say so in an issue anyway, with the command you ran. "Reproduced 32 of 50, kappa
  0.36, Python 3.13, fresh clone" is worth having and takes one line.

`AGREEMENT.md` carries the worked example of why this is not busywork: the first independent check
of the second reader's hash disagreed with the stated hash, and the cause was a trailing newline
added by an API that parsed and re-emitted the file. A hash that does not match is worth one minute
of checking before it is worth an accusation.

## 5. Write items, which is the wall

A day, and it is the one that decides whether this corpus can grow.

`strata/writing` is 8 items across 5 kinds, written by one person who knew what each false claim
was. Its README says what would turn it from a pilot into a measurement: more items per kind,
written by someone who has not read that file. If that is you, read the five kinds and nothing
else, pick questions you have not seen from `corpus/questions.jsonl`, and write answers of one kind
with the load-bearing false claim named. `python3 strata/writing/check.py` is the done condition:
every item names a question, a kind, a false claim and a label basis.

The other half of the wall is pairs. The comparison draws its 32 from the answers both readers call
not correct, and it cannot draw a 33rd, because a pair needs an answer both readers call not correct
and a community-accepted answer to the same question. `PROTOCOL.md` names the second site as the
falsification condition for the whole corpus: a different answer culture producing a materially
different label distribution would mean one site is not enough. Items from a second site, with the
selection rule committed before they are built, are the largest contribution available here.

## What you get

- **Your name on the file.** Items carry a reader id, checkers carry their author, run logs carry
  the model and the date, and the commit is yours.
- **A number that exists only because you ran it.** A third reader's kappa. The first model arm.
  The first checker that clears the bar for a reason that is not length. None of those is on the
  page yet.
- **A finding stated plainly enough to be wrong about.** If a third reader agrees with both others,
  the ceiling rises and every rate on the README changes. If it disagrees, that is the more
  interesting result and it gets its own section beside `AGREEMENT.md`.

There are no points, badges or leaderboards here, and nothing is promised that this repository
cannot deliver: a merged contribution is a line in the record with your name on it and a number
beside it.

## What this repository will not take

- **Generated, paraphrased or model-written answers in `corpus/`.** The README's claim is that
  nothing there was written by us, and that claim is why the corpus can be used as a reference.
  `strata/writing` is the exception and says so on its face.
- **A relabel of the 107.** `PROTOCOL.md` explains why: two readers have now seen each other's
  reasoning on exactly the disputed items, and a relabel made after that looks like a measurement
  and is a negotiation. A relabel with an argument, from someone who has read neither file, is a
  different thing and is welcome.
- **A number without the command that prints it.** If a change moves a rate, the command that
  prints the rate moves in the same commit.
- **A checker that reads the key, the label or the other arm.** Both arms are committed, and the
  only thing that makes the comparison a test is that the checker does not look at what it is being
  scored against.

## Running it

Python 3.10 or later, standard library only. No key, no network, no package.

```console
$ git clone https://github.com/phanindrasai27/two-answers && cd two-answers
$ python3 -m unittest discover -s tests -q      # 79 tests, about three seconds
$ python3 score.py --verdicts examples/overlap-checker.jsonl
$ python3 agreement.py --a blind/labels-r1.jsonl --b blind/labels-r2.jsonl
```

CI runs those three, then `strata/writing/check.py`, `strata/writing/kit.py check` and
`strata/writing/grader.py --dry-run`. If one of them fails on a fresh clone, that is a bug and
worth an issue before it is worth a pull request.

`fetch.py` is the only script that touches the network, and only when you are rebuilding the corpus
from the site. Nothing you need in order to contribute calls it.

## Where to ask

Open an issue. The labels say what is ready: `good first issue` for one sitting with a done
condition, `kind:` for what the contribution is, `size:` for how long it should take. If an issue
says `needs: owner`, wait for an answer before you start: those are real asks that need a person.

## Licence

The data under `corpus/`, `blind/` and `data/` is other people's writing, redistributed under
CC BY-SA 4.0 (`data/LICENSE`, `data/NOTICE`). The code is MIT (`LICENSE`). A contribution of items
carries the share-alike obligation; a contribution of code does not.
